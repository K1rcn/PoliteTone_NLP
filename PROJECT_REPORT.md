# Project Report: Prompt Engineering Strategies for Polite Tone Alteration in Low-Resource Social Media Text

**Project Name:** `PoliteToneNLP`  
**Supported Languages:** English, Urdu (اردو), and Roman Urdu  
**Application Type:** Modular NLP Web Application & Comparative Prompt-Engineering Study  

---

## 1. Abstract

Social media platforms frequently contain harsh, dismissive, or impolite comments across both high-resource languages (English) and low-resource or code-mixed varieties (Urdu script and Roman Urdu). Rewriting impolite text into polite, respectful language without losing the speaker's original intent is challenging—particularly when labeled parallel datasets for Urdu and Roman Urdu are scarce.

In this project, we designed and implemented **PoliteToneNLP**, a full-stack NLP application with strictly separated frontend and backend modules. The system cleans social media noise, automatically detects English, Urdu, or Roman Urdu, applies four distinct prompt engineering strategies (**Zero-shot**, **Few-shot**, **Role-based**, and **Structured prompting**), and runs inference across three pretrained model candidates (**Gemini 3.5 Flash-Lite**, **FLAN-T5-base**, and **Qwen2.5-7B-Instruct**) using a hardware-aware lazy model loader. Outputs are evaluated automatically across **Politeness**, **Meaning Preservation**, **Fluency**, and an **Overall Score**, while documenting the limitations of surface-level heuristics.

---

## 2. Problem Statement & Objectives

### Problem Statement
Users on social media often express valid disagreements or criticism in rude or aggressive phrasing. Standard rule-based word filters either delete the message or alter its stance (e.g., turning disagreement into agreement), while pretrained seq2seq models trained mainly on English often fail completely on Urdu script or Roman Urdu.

### Key Objectives
1. **Multilingual Tone Alteration:** Convert impolite social media text into respectful language while preserving core meaning and disagreement stance across **English**, **Urdu**, and **Roman Urdu**.
2. **Clean Architecture:** Separate the **Streamlit frontend** (`frontend/`) from the **NLP backend** (`backend/`), communicating exclusively through an adapter module without exposing API keys or embedding inference logic in the UI.
3. **Prompt Strategy Comparison:** Implement and compare four prompt engineering strategies under fair conditions (same model and dataset).
4. **Hardware-Aware Model Benchmarking:** Support independent loading of local Hugging Face models and API-based LLMs, verify hardware compatibility honestly, and empirically test language support before making claims.

---

## 3. Tools, Libraries & Hardware Environment

### Software Stack
| Category | Tool / Library | Version (Verified) | Role in Project |
| :--- | :--- | :--- | :--- |
| **Language & Runtime** | Python | `3.12.2` | Core application runtime inside `venv/` |
| **Frontend UI** | Streamlit | `1.68.0` | Interactive web interface and state management |
| **Cloud LLM API** | `google-genai` | `3.7.0` | Client for `gemini-3.5-flash-lite` |
| **Local Deep Learning** | PyTorch (`torch`) | `2.15.0+cpu` | CPU tensor execution for local models |
| **Model Hub & Inference** | `transformers`, `accelerate`, `sentencepiece` | `5.27.0`, `1.16.0`, `0.2.3` | Loading and running `google/flan-t5-base` |
| **Language Detection** | `langdetect` | `1.0.9` | Statistical fallback language identification |
| **Data & Experiments** | `pandas`, `numpy`, `scikit-learn`, `nltk` | `3.1.2`, `2.5.5`, `1.9.1`, `3.10.4` | Dataset handling and experiment analysis |
| **Visualization & Notebooks** | `matplotlib`, `seaborn`, `jupyter`, `nbformat` | `3.11.2`, `0.13.2`, `1.1.1`, `5.11.1` | Experiment plots and `prompt_comparison.ipynb` |
| **Configuration** | `python-dotenv` | `1.2.4` | Securely loads `GEMINI_API_KEY` from `.env` |

### Test Machine Hardware Specifications
Detected directly by `backend/model_loader.py` (`get_hardware_info()`):
- **Operating System:** Windows 11 (`Windows-11-10.0.22631-SP0`)
- **CPU:** 6 logical cores
- **System RAM:** `15.4 GB` physical RAM
- **GPU:** None (`cuda_available: false`, `nvidia-smi` not present)

---

## 4. System Architecture & Project Structure

The project separates UI presentation, backend NLP logic, datasets, model cache, and experiment notebooks:

```text
PoliteToneNLP/
├── .streamlit/
│   └── config.toml                # Forces high-contrast light blue-and-white theme
├── frontend/
│   ├── app.py                     # Streamlit entry point (UI orchestration only)
│   └── components/
│       ├── backend_client.py      # Adapter bridging frontend and backend modules
│       ├── styles.py              # Custom CSS for high-contrast cards, RTL Urdu, buttons
│       └── ui_sections.py         # Modular UI sections (header, controls, input, results)
├── backend/
│   ├── preprocessing.py           # Noise removal + English/Urdu/Roman Urdu detection
│   ├── prompts.py                 # 4 prompt strategies with language-specific guidance
│   ├── model_loader.py            # Hardware detection, compatibility checks, lazy loader
│   ├── model.py                   # Unified inference pipeline & output cleanup
│   └── evaluation.py              # Politeness, meaning preservation, fluency, overall metrics
├── models/
│   └── hf_cache/                  # Local cache for Hugging Face weights (e.g., FLAN-T5-base)
├── dataset/
│   └── polite_dataset.csv         # 18 balanced test sentences (6 per language)
├── experiments/
│   ├── prompt_comparison.ipynb    # Executed comparative experiment notebook
│   ├── prompt_comparison_results.csv
│   ├── model_comparison_results.csv
│   └── prompt_comparison_chart.png
├── .env                           # Stores GEMINI_API_KEY (never exposed to frontend)
├── requirements.txt
└── README.md
```

---

## 5. End-to-End NLP Pipeline

When a user enters a sentence in the Streamlit interface and clicks **Generate Polite Text**, the request flows through a clean seven-stage pipeline:

```text
[1. User Input (Streamlit UI)]
        │  (text, language_choice, model_name, prompt_strategy)
        ▼
[2. Frontend Adapter: frontend/components/backend_client.py]
        │  Validates non-empty input and valid selections
        ▼
[3. Preprocessing: backend/preprocessing.py]
        │  clean_text() removes URLs, @mentions, '#' symbol (keeps hashtag word)
        │  detect_language() identifies English, Urdu, or Roman Urdu (if Automatic)
        ▼
[4. Prompt Engineering: backend/prompts.py]
        │  build_prompt() formats Zero-shot / Few-shot / Role-based / Structured prompt
        │  Injects target language & script preservation rules
        ▼
[5. Hardware Check & Lazy Model Loading: backend/model_loader.py]
        │  check_model_compatibility() verifies API key or RAM/VRAM requirements
        │  load_model() caches and returns only the requested model
        ▼
[6. Generation & Cleanup: backend/model.py]
        │  generate_response() runs Gemini API or Hugging Face model.generate()
        │  _clean_generated_text() strips prompt echoes and wrapping quotes
        ▼
[7. Automated Evaluation & Display: backend/evaluation.py + ui_sections.py]
           Computes Politeness, Meaning Preservation, Fluency, and Overall Score
           Displays Original vs. Rewritten text side by side (RTL-aware for Urdu)
```

---

## 6. Methodology & Implementation Details

### 6.1 Text Preprocessing & Language Detection (`backend/preprocessing.py`)
Social media text contains noise that can confuse language detectors and tone models:
- **Cleaning (`clean_text`):** Removes HTTP/HTTPS/www URLs and `@username` mentions, strips `#` while keeping the hashtag's word (so meaning is preserved), and collapses extra whitespace.
- **Multilingual Detection (`detect_language`):**
  1. **Urdu Script Check:** Searches for Arabic/Urdu Unicode characters (`[\u0600-\u06FF]`). Any match returns `"Urdu"`.
  2. **Roman Urdu Heuristic:** Uses two curated token sets—`STRONG_ROMAN_URDU_WORDS` (e.g., `tum`, `tumhein`, `aap`, `nahi`, `hai`, `bakwas`, `ghalat`, `fazool`, `samajh`) and `WEAK_ROMAN_URDU_WORDS` (e.g., `ho`, `ka`, `ki`, `ke`, `main`, `par`, `na`). It classifies text as `"Roman Urdu"` if at least **1 strong cue** or **2 weak cues** appear. Separating strong and weak cues prevents false positives on English sentences containing words like `"main"` (e.g., *"Stop wasting my main time"*).
  3. **Statistical Fallback:** Calls `langdetect.detect()` and maps `"en"` to `"English"` and `"ur"` to `"Urdu"`.
- **Explicit Override (`preprocess_text`):** If the user manually selects `English`, `Urdu`, or `Roman Urdu`, that choice overrides automatic detection.

### 6.2 Prompt Engineering Strategies (`backend/prompts.py`)
All four strategies include explicit `LANGUAGE_INSTRUCTIONS` so Urdu stays in Urdu script (`اردو`), Roman Urdu stays in Latin script, and English stays in English, while forbidding the model from turning disagreement into fake agreement:

1. **Zero-shot (`zero_shot_prompt`):** Gives a direct instruction to rewrite politely, preserve meaning, follow the target language rule, and return only the rewritten sentence.
2. **Few-shot (`few_shot_prompt`):** Supplies two language-matched input-output examples (`FEW_SHOT_EXAMPLES` for English, Urdu, and Roman Urdu) showing how harsh phrasing is converted into respectful alternatives.
3. **Role-based (`role_based_prompt`):** Assigns a persona (*"professional, empathetic communication specialist who helps people express honest opinions respectfully on social media"*).
4. **Structured prompting (`structured_prompt`):** Breaks the task into five numbered steps: (1) identify harsh wording, (2) preserve intent/stance, (3) replace with respectful phrasing, (4) enforce target language/script, and (5) keep output natural and concise.

### 6.3 Pretrained Models & Hardware-Aware Loading (`backend/model_loader.py` & `backend/model.py`)
Models are registered in `MODEL_REGISTRY` and loaded **lazily one at a time** so large weights are never downloaded unnecessarily:

| Model Candidate | Backend Type | Resource Requirement | Status on Test Machine (`15.4 GB` RAM, No GPU) |
| :--- | :--- | :--- | :--- |
| **Gemini 3.5 Flash-Lite** (`gemini-3.5-flash-lite`) | Cloud API (`google-genai`) | Negligible local RAM; needs `GEMINI_API_KEY` in `.env` | **Working** for English, Urdu, and Roman Urdu (free tier: 15 requests/min). |
| **FLAN-T5-base** (`google/flan-t5-base`) | Local Seq2Seq (`~250M` params) | `~945 MB` disk, `~1.0–1.5 GB` RAM | **Runs on CPU**, cached in `models/hf_cache`. Weak English baseline; **fails** on Urdu and Roman Urdu. |
| **Qwen2.5-7B-Instruct** (`Qwen/Qwen2.5-7B-Instruct`) | Local Causal LM (`~7.6B` params) | `~15 GB` disk; `~16 GB` FP16 RAM/VRAM or CUDA GPU (`>=6 GB` VRAM + `bitsandbytes` 4-bit) | **Cleanly Blocked** with a clear hardware message to prevent out-of-memory crashes. |

**Hardware Compatibility Guard:**  
`get_hardware_info()` caches static CPU/GPU/package capabilities once per process while querying live physical RAM (`ullAvailPhys`) and Windows commit memory (`ullAvailPageFile`) on each check via `GlobalMemoryStatusEx`. This ensures `FLAN-T5-base` is not falsely blocked when Windows standby RAM briefly dips below `1.5 GB` while virtual commit memory (`20+ GB`) is plentiful.

### 6.4 Automated Evaluation Metrics & Limitations (`backend/evaluation.py`)
Each generated output is scored between `0.0` and `1.0` across four metrics:
- **Politeness (`evaluate_politeness`, weight `0.40`):** Rewards presence of language-specific `POLITE_MARKERS` and removal of `HARSH_MARKERS`. Explicitly penalizes outputs that copy the impolite input verbatim (`score = 0.1`) or fail to output Urdu script when the target language is Urdu (`score = 0.1`).
- **Meaning Preservation (`evaluate_meaning_preservation`, weight `0.35`):** Combines content-word Jaccard overlap (`0.35`) and character 3-gram cosine similarity (`0.65`). Character 3-grams handle Roman Urdu spelling variations (e.g., `maloomat` vs. `malumat`) better than exact word matching.
- **Fluency (`evaluate_fluency`, weight `0.25`):** Checks length ratio (`0.7x–3.0x`), unique token ratio (to detect repetition), ending punctuation (including Urdu `۔`), prompt leakage (`Sentence:`, `Output:`), and Urdu script matching.
- **Overall Score (`evaluate_rewrite`):** Weighted sum `0.40 * politeness + 0.35 * meaning_preservation + 0.25 * fluency`.

**Important Methodological Limitations:**
1. Lexical polite-word counters cannot detect subtle sarcasm or context-specific disrespect.
2. Surface overlap metrics (Jaccard and character n-grams) reward verbatim copying (`FLAN-T5-base` copying the harsh input got `1.0` meaning preservation) and penalize good polite paraphrases that replace rude vocabulary with polite phrasing.
3. For low-resource Urdu and Roman Urdu, automated heuristics should always be paired with human evaluation for final academic conclusions.

---

## 7. Frontend Design & User Experience

Built with Streamlit (`frontend/app.py`, `frontend/components/ui_sections.py`, `frontend/components/styles.py`, and `.streamlit/config.toml`):
- **High-Contrast Blue-and-White Theme:** `.streamlit/config.toml` locks `base = "light"` with `#1d4ed8` primary blue, `#f1f6fd` canvas, `#ffffff` bordered containers, and `#0f172a` dark slate text so browser/OS dark modes never make labels invisible.
- **Controls & Feedback:** Language (`Automatic`, `English`, `Urdu`, `Roman Urdu`), Model, and Prompt Strategy dropdowns with live strategy explanations and model hardware/compatibility status boxes.
- **Quick Testing & Actions:** One-click `Sample: English`, `Sample: Urdu`, and `Sample: Roman Urdu` buttons, `Generate Polite Text` (with `st.spinner`), `Clear Input`, and a browser clipboard `Copy Rewritten Text` button plus plain-text fallback.
- **Multilingual Side-by-Side Comparison:** Displays Original vs. Rewritten text in dual cards, automatically applying right-to-left (`direction: rtl`) layout and Urdu fonts when Urdu script is detected, followed by expandable evaluation metric tiles.

---

## 8. Experiments & Observed Results

Two reproducible experiments were executed in [experiments/prompt_comparison.ipynb](file:///d:/PoliteToneNLP/experiments/prompt_comparison.ipynb) using balanced test sentences from [dataset/polite_dataset.csv](file:///d:/PoliteToneNLP/dataset/polite_dataset.csv) (18 total rows: 6 English, 6 Urdu, 6 Roman Urdu). To stay within the Gemini API free-tier limit (`15 requests/minute`), Experiment 1 evaluated 1 representative sentence per language across all 4 strategies (`3 × 4 = 12` API calls).

### 8.1 Experiment 1: Prompt Strategy Comparison (Model: `Gemini 3.5 Flash-Lite`)

| Prompt Strategy | Avg. Politeness | Avg. Meaning Preservation | Avg. Fluency | Avg. Overall Score |
| :--- | :---: | :---: | :---: | :---: |
| **Zero-shot** | `1.0000` | `0.2667` | `1.0000` | **`0.7434`** |
| **Role-based** | `1.0000` | `0.2645` | `1.0000` | `0.7426` |
| **Few-shot** | `0.8167` | `0.2817` | `1.0000` | `0.6753` |
| **Structured prompting** | `0.8167` | `0.2143` | `1.0000` | `0.6517` |

**Qualitative Observations (`prompt_comparison_results.csv`):**
- On **English** (*"You don't know anything about this topic."*), all four strategies produced polite, natural rewrites (e.g., Zero-shot: *"It appears you may not be fully familiar with this topic."*). Notice that Few-shot shifted perspective slightly (*"It appears I may have a deeper familiarity..."*), which slightly changed the speaker's intent.
- On **Urdu** (*"تمہیں اس موضوع کے بارے میں کچھ نہیں پتا۔"*), Zero-shot (*"آپ کو اس موضوع پر شاید پوری معلومات نہیں ہیں۔"*) and Role-based respectfully replaced the informal `"تمہیں"` with honorific `"آپ"` while keeping the exact meaning.
- On **Roman Urdu** (*"Tumhein is topic ke baare mein kuch nahi pata."*), Role-based scored highest (`0.7743`: *"Aap ko shayad is topic ke baare mein mukammal maloomat nahi hain."*), switching `"Tumhein"` to `"Aap"` naturally in Roman script.

### 8.2 Experiment 2: Pretrained Model Comparison (Strategy: `Structured prompting`)

| Model | Language | Rewritten Output | Politeness | Meaning Pres. | Fluency | Overall Score |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Gemini 3.5 Flash-Lite** | English | *It appears you may not be fully familiar with this topic.* | `1.000` | `0.2363` | `1.0000` | `0.7327` |
| **Gemini 3.5 Flash-Lite** | Urdu | *غالباً اس موضوع پر آپ کو مزید معلومات کی ضرورت ہے۔* | `0.725` | `0.1573` | `1.0000` | `0.5951` |
| **Gemini 3.5 Flash-Lite** | Roman Urdu | *Aap ko is topic ke baray mein mazeed maloomat hasil karne ki zaroorat hai.* | `0.725` | `0.2493` | `1.0000` | `0.6273` |
| **FLAN-T5-base** | English | *You don't know anything about this topic.* *(verbatim copy)* | `0.100` | `1.0000` | `1.0000` | `0.6400` |
| **FLAN-T5-base** | Urdu | *I'm not a snob.* *(hallucinated/off-language)* | `0.100` | `0.0000` | `0.3071` | `0.1168` |
| **FLAN-T5-base** | Roman Urdu | *Tumhein is topic ke baare mein kuch nahi pata.* *(verbatim copy)* | `0.100` | `1.0000` | `1.0000` | `0.6400` |
| **Qwen2.5-7B-Instruct** | All | *Skipped by hardware guard (`15.4 GB` RAM, no CUDA GPU)* | — | — | — | — |

**Key Finding:**  
`Gemini 3.5 Flash-Lite` averaged **`0.6517` overall** (`0.8167` politeness, `1.0000` fluency) across all three languages, whereas `FLAN-T5-base` averaged **`0.4656` overall** (`0.1000` politeness) because it copied English and Roman Urdu inputs unchanged and produced irrelevant English on Urdu script. This empirically confirms that small English-centric seq2seq models (`FLAN-T5-base`, ~250M params) are unsuitable for zero-shot multilingual polite tone alteration without task-specific fine-tuning.

---

## 9. Engineering Challenges & Solutions

1. **Hugging Face Xet CAS Download Failure:** `transformers` initially failed downloading `google/flan-t5-base` via `cas-server.xethub.hf.co`. Setting `HF_HUB_DISABLE_XET=1` and caching weights locally under `models/hf_cache/` resolved the download cleanly.
2. **Gemini API Free-Tier Quota (`429 RESOURCE_EXHAUSTED`):** Running 54+ rapid requests in a single loop exceeded the 15 requests/minute cap. We added clear rate-limit error messages in `backend/model.py` and structured `prompt_comparison.ipynb` to run a balanced 12-call subset (`MAX_PER_LANG = 1`, configurable to all 18 rows with pacing).
3. **Windows Standby RAM False Blocks:** Caching `available_ram_gb` froze a brief `1.12 GB` dip on Windows 11 and blocked `FLAN-T5-base`. Separating static vs. live RAM/commit memory checks in `backend/model_loader.py` allowed `FLAN-T5-base` to run reliably while keeping `Qwen2.5-7B-Instruct` safely guarded.
4. **Dark-Mode Text Visibility in Streamlit:** Enforcing `base = "light"` in `.streamlit/config.toml` and explicit `#0f172a` / `#1e3a8a` CSS rules in `frontend/components/styles.py` guaranteed crisp contrast across all widgets.

---

## 10. Conclusion & Future Work

**PoliteToneNLP** demonstrates that carefully engineered prompts paired with a capable multilingual LLM (`Gemini 3.5 Flash-Lite`) can successfully soften rude social media text across **English**, **Urdu**, and **Roman Urdu** while preserving core meaning and script fidelity—whereas small local baseline models (`FLAN-T5-base`) fail to alter tone or handle Urdu/Roman Urdu without fine-tuning.

### Future Work
- Run the full 18-sentence dataset (`MAX_PER_LANG = None` with request pacing) and collect human Likert-scale ratings (1–5) for politeness and meaning preservation.
- Evaluate `Qwen2.5-7B-Instruct` (or `Qwen2.5-1.5B-Instruct` / 4-bit quantized models) on a CUDA GPU environment.
- Fine-tune a lightweight multilingual model (e.g., `mT5-small` or `ByT5`) on a curated Urdu/Roman Urdu politeness parallel corpus.
- Replace surface lexical similarity with multilingual semantic embeddings (e.g., `LaBSE` or `paraphrase-multilingual-MiniLM-L12-v2`) for stronger meaning-preservation evaluation.

---

## 11. Running the Application (Windows PowerShell)

```powershell
cd D:\PoliteToneNLP
.\venv\Scripts\streamlit.exe run frontend/app.py
```
Then open **http://localhost:8501** in your browser.
