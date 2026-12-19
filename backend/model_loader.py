"""Independent model registry, hardware inspection, and lazy model loader."""

from __future__ import annotations

import ctypes
import functools
import importlib.util
import os
import platform
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
HF_CACHE_DIR = MODELS_DIR / "hf_cache"

# Store downloaded Hugging Face weights inside D:\PoliteToneNLP\models\hf_cache
os.environ.setdefault("HF_HOME", str(HF_CACHE_DIR))
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

MODEL_REGISTRY: dict[str, dict[str, Any]] = {
    "Gemini 3.5 Flash-Lite": {
        "backend": "gemini",
        "model_id": "gemini-3.5-flash-lite",
        "kind": "Cloud API (Google GenAI)",
        "min_ram_gb": 0.2,
        "min_vram_gb": 0.0,
        "requires_gpu": False,
        "memory_note": "Runs via Google GenAI API; negligible local RAM/disk usage. Requires GEMINI_API_KEY in .env.",
        "language_support_note": "Multilingual LLM API; supports English, Urdu, and Roman Urdu (verify via tests).",
    },
    "FLAN-T5-base": {
        "backend": "huggingface_seq2seq",
        "model_id": "google/flan-t5-base",
        "kind": "Local Hugging Face Seq2Seq (~250M params)",
        "min_ram_gb": 2.0,
        "min_vram_gb": 0.0,
        "requires_gpu": False,
        "memory_note": "Needs ~1 GB disk and ~1.5-2.0 GB RAM on CPU (or ~1.5 GB VRAM on GPU).",
        "language_support_note": (
            "Empirically tested: weak English baseline (often copies harsh input unchanged); "
            "does NOT reliably support Urdu script (outputs unrelated English) or Roman Urdu (copies input verbatim)."
        ),
    },
    "Qwen2.5-7B-Instruct": {
        "backend": "huggingface_causal",
        "model_id": "Qwen/Qwen2.5-7B-Instruct",
        "kind": "Local Hugging Face Causal LM (~7.6B params)",
        "min_ram_gb": 18.0,
        "min_vram_gb": 6.0,
        "requires_gpu": True,
        "memory_note": (
            "Needs ~15 GB disk. In-memory FP16/BF16 requires ~16 GB VRAM/RAM plus KV-cache overhead; "
            "4-bit quantization requires CUDA GPU (~5-6 GB VRAM) and bitsandbytes. "
            "Running unquantized on CPU with <=16 GB RAM risks out-of-memory crashes or extreme latency."
        ),
        "language_support_note": "Multilingual instruction model; evaluate English, Urdu, and Roman Urdu if hardware permits.",
    },
}

_LOADED_MODELS: dict[str, dict[str, Any]] = {}


def _is_package_installed(package_name: str) -> bool:
    """Check whether a Python package can be imported without importing it eagerly."""
    return importlib.util.find_spec(package_name) is not None


def _get_windows_ram_gb() -> tuple[float | None, float | None, float | None]:
    """Read total physical RAM, available physical RAM, and available commit memory in GB on Windows."""
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    try:
        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            total_gb = round(stat.ullTotalPhys / (1024**3), 2)
            avail_gb = round(stat.ullAvailPhys / (1024**3), 2)
            avail_commit_gb = round(stat.ullAvailPageFile / (1024**3), 2)
            return total_gb, avail_gb, avail_commit_gb
    except Exception:
        pass
    return None, None, None


@functools.lru_cache(maxsize=1)
def _get_static_hardware_info() -> dict[str, Any]:
    """Detect static CPU, GPU, and installed ML package info once per process."""
    torch_installed = _is_package_installed("torch")
    transformers_installed = _is_package_installed("transformers")
    bitsandbytes_installed = _is_package_installed("bitsandbytes")
    genai_installed = _is_package_installed("google.genai")

    cuda_available = False
    gpu_name = None
    gpu_vram_gb = None

    if torch_installed:
        import torch  # noqa: WPS433

        cuda_available = bool(torch.cuda.is_available())
        if cuda_available:
            gpu_name = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            gpu_vram_gb = round(props.total_memory / (1024**3), 2)

    return {
        "os": platform.platform(),
        "cpu_cores": os.cpu_count(),
        "cuda_available": cuda_available,
        "gpu_name": gpu_name,
        "gpu_vram_gb": gpu_vram_gb,
        "packages": {
            "torch": torch_installed,
            "transformers": transformers_installed,
            "bitsandbytes": bitsandbytes_installed,
            "google_genai": genai_installed,
        },
    }


def _get_gemini_api_key() -> str:
    """Read GEMINI_API_KEY from .env, environment variables, or Streamlit Secrets."""
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key:
        return api_key

    try:
        import streamlit as st  # noqa: WPS433

        secret_val = st.secrets.get("GEMINI_API_KEY", "")
        if secret_val:
            return str(secret_val).strip()
    except Exception:
        pass
    return ""


def get_hardware_info() -> dict[str, Any]:
    """Return static hardware capabilities alongside live RAM and commit memory readings."""
    total_ram_gb, avail_ram_gb, avail_commit_gb = _get_windows_ram_gb()
    info = dict(_get_static_hardware_info())
    info["total_ram_gb"] = total_ram_gb
    info["available_ram_gb"] = avail_ram_gb
    info["available_commit_gb"] = avail_commit_gb
    return info


def check_model_compatibility(model_name: str) -> dict[str, Any]:
    """Check whether the requested model can run safely on the current hardware."""
    if model_name not in MODEL_REGISTRY:
        raise ValueError(f"Unknown model '{model_name}'. Available: {list(MODEL_REGISTRY)}")

    spec = MODEL_REGISTRY[model_name]
    hw = get_hardware_info()
    pkgs = hw["packages"]

    if spec["backend"] == "gemini":
        has_api_key = bool(_get_gemini_api_key())
        if not pkgs["google_genai"]:
            return {
                "compatible": False,
                "reason": "Package 'google-genai' is not installed.",
                "memory_requirement": spec["memory_note"],
                "hardware": hw,
            }
        if not has_api_key:
            return {
                "compatible": False,
                "reason": "GEMINI_API_KEY is missing in .env, environment variables, or Streamlit Secrets.",
                "memory_requirement": spec["memory_note"],
                "hardware": hw,
            }
        return {
            "compatible": True,
            "reason": "Gemini API client and GEMINI_API_KEY are configured.",
            "memory_requirement": spec["memory_note"],
            "hardware": hw,
        }

    # Local Hugging Face models
    missing_pkgs = [p for p in ("torch", "transformers") if not pkgs[p]]
    if missing_pkgs:
        return {
            "compatible": False,
            "reason": (
                f"Missing required local ML packages: {', '.join(missing_pkgs)}. "
                "Install them before loading local Hugging Face models."
            ),
            "memory_requirement": spec["memory_note"],
            "hardware": hw,
        }

    if model_name == "Qwen2.5-7B-Instruct":
        total_ram = hw["total_ram_gb"] or 0.0
        vram = hw["gpu_vram_gb"] or 0.0
        if not hw["cuda_available"] and total_ram < spec["min_ram_gb"]:
            return {
                "compatible": False,
                "reason": (
                    f"Insufficient hardware for Qwen2.5-7B-Instruct: detected no CUDA GPU and only "
                    f"{total_ram} GB system RAM (needs ~16 GB VRAM/RAM for FP16 or CUDA GPU with "
                    f">=6 GB VRAM + bitsandbytes for 4-bit quantization)."
                ),
                "memory_requirement": spec["memory_note"],
                "hardware": hw,
            }
        if hw["cuda_available"] and vram < spec["min_vram_gb"]:
            return {
                "compatible": False,
                "reason": (
                    f"GPU '{hw['gpu_name']}' has {vram} GB VRAM, below the ~6 GB VRAM needed "
                    "for 4-bit quantized Qwen2.5-7B-Instruct."
                ),
                "memory_requirement": spec["memory_note"],
                "hardware": hw,
            }

    if model_name == "FLAN-T5-base":
        if model_name in _LOADED_MODELS:
            return {
                "compatible": True,
                "reason": "FLAN-T5-base is already loaded in memory.",
                "memory_requirement": spec["memory_note"],
                "hardware": hw,
            }
        avail_ram = hw["available_ram_gb"]
        avail_commit = hw.get("available_commit_gb")
        if avail_ram is not None and avail_ram < 0.75 and (avail_commit is None or avail_commit < 1.5) and not hw["cuda_available"]:
            return {
                "compatible": False,
                "reason": f"Critically low available RAM ({avail_ram} GB); FLAN-T5-base needs ~1.0-1.5 GB.",
                "memory_requirement": spec["memory_note"],
                "hardware": hw,
            }
        if avail_ram is not None and avail_ram < 1.5 and not hw["cuda_available"]:
            return {
                "compatible": True,
                "reason": (
                    f"Available physical RAM is low ({avail_ram} GB), so Windows virtual memory may be used; "
                    "FLAN-T5-base (~1 GB) can still run."
                ),
                "memory_requirement": spec["memory_note"],
                "hardware": hw,
            }

    return {
        "compatible": True,
        "reason": "Hardware and dependencies meet the requirements for this model.",
        "memory_requirement": spec["memory_note"],
        "hardware": hw,
    }


def load_model(model_name: str, force_reload: bool = False) -> dict[str, Any]:
    """Load and cache a single selected model independently."""
    if model_name not in MODEL_REGISTRY:
        raise ValueError(f"Unknown model '{model_name}'. Available: {list(MODEL_REGISTRY)}")

    if not force_reload and model_name in _LOADED_MODELS:
        return _LOADED_MODELS[model_name]

    compatibility = check_model_compatibility(model_name)
    if not compatibility["compatible"]:
        raise RuntimeError(compatibility["reason"])

    spec = MODEL_REGISTRY[model_name]
    backend = spec["backend"]

    if backend == "gemini":
        from google import genai  # noqa: WPS433

        api_key = _get_gemini_api_key()
        client = genai.Client(api_key=api_key)
        bundle = {
            "model_name": model_name,
            "backend": backend,
            "model_id": spec["model_id"],
            "client": client,
        }
        _LOADED_MODELS[model_name] = bundle
        return bundle

    # Ensure local cache folder exists under D:\PoliteToneNLP\models\hf_cache
    HF_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    import torch  # noqa: WPS433
    from transformers import AutoModelForCausalLM, AutoModelForSeq2SeqLM, AutoTokenizer  # noqa: WPS433

    if backend == "huggingface_seq2seq":
        tokenizer = AutoTokenizer.from_pretrained(spec["model_id"], cache_dir=str(HF_CACHE_DIR))
        model = AutoModelForSeq2SeqLM.from_pretrained(spec["model_id"], cache_dir=str(HF_CACHE_DIR))
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = model.to(device)
        model.eval()
        bundle = {
            "model_name": model_name,
            "backend": backend,
            "model_id": spec["model_id"],
            "tokenizer": tokenizer,
            "model": model,
            "device": device,
        }
        _LOADED_MODELS[model_name] = bundle
        return bundle

    if backend == "huggingface_causal":
        tokenizer = AutoTokenizer.from_pretrained(spec["model_id"], cache_dir=str(HF_CACHE_DIR))
        load_kwargs: dict[str, Any] = {
            "cache_dir": str(HF_CACHE_DIR),
            "device_map": "auto",
        }
        if torch.cuda.is_available() and _is_package_installed("bitsandbytes"):
            from transformers import BitsAndBytesConfig  # noqa: WPS433

            load_kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
        else:
            load_kwargs["torch_dtype"] = torch.float16 if torch.cuda.is_available() else torch.float32

        model = AutoModelForCausalLM.from_pretrained(spec["model_id"], **load_kwargs)
        model.eval()
        bundle = {
            "model_name": model_name,
            "backend": backend,
            "model_id": spec["model_id"],
            "tokenizer": tokenizer,
            "model": model,
            "device": str(next(model.parameters()).device),
        }
        _LOADED_MODELS[model_name] = bundle
        return bundle

    raise ValueError(f"Unsupported backend type '{backend}'.")


def unload_model(model_name: str) -> None:
    """Remove a cached model from memory."""
    _LOADED_MODELS.pop(model_name, None)


def list_available_models() -> list[str]:
    """Return display names of all configured model candidates."""
    return list(MODEL_REGISTRY.keys())
