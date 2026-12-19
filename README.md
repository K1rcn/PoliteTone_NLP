# PoliteToneNLP — Prompt Engineering Strategies for Polite Tone Alteration

An NLP web application and research benchmark that converts impolite or rude social media text into polite, respectful language while preserving original meaning across **English**, **Urdu**, and **Roman Urdu**.

---

## Project Structure

```text
PoliteToneNLP/
├── frontend/
│   ├── app.py                     # Streamlit entry point (UI orchestration only)
│   └── components/
│       ├── backend_client.py      # Frontend-to-backend adapter (no inference in UI)
│       ├── styles.py              # Blue-and-white theme + RTL support for Urdu
│       └── ui_sections.py         # Modular UI panels, side-by-side cards, copy button
├── backend/
│   ├── preprocessing.py           # Text cleaning & English/Urdu/Roman Urdu detection
│   ├── prompts.py                 # Zero-shot, Few-shot, Role-based, Structured prompts
│   ├── model_loader.py            # Hardware detection & lazy model loader
│   ├── model.py                   # Unified polite-tone generation interface
│   └── evaluation.py              # Politeness, meaning preservation, fluency, overall metrics
├── models/                        # Local Hugging Face cache (`models/hf_cache`)
├── dataset/
│   └── polite_dataset.csv         # Balanced test set (English, Urdu, Roman Urdu)
├── experiments/
│   └── prompt_comparison.ipynb    # Prompt strategy & model comparison experiments
├── .env                           # Stores GEMINI_API_KEY (never exposed to frontend)
├── requirements.txt
└── README.md
```

---

## Windows PowerShell Setup & Execution

1. **Activate the virtual environment:**
   ```powershell
   cd D:\PoliteToneNLP
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies (if setting up fresh):**
   ```powershell
   pip install -r requirements.txt
   ```
   > For CPU-only machines without an NVIDIA GPU, install CPU PyTorch with:
   > `pip install torch --index-url https://download.pytorch.org/whl/cpu`

3. **Configure API Key in `.env`:**
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

4. **Run the Streamlit Application:**
   ```powershell
   .\venv\Scripts\streamlit.exe run frontend/app.py
   ```
   Or using Python directly:
   ```powershell
   .\venv\Scripts\python.exe -m streamlit run frontend/app.py
   ```

5. **Run the Prompt Comparison Notebook:**
   ```powershell
   .\venv\Scripts\python.exe -m jupyter notebook experiments/prompt_comparison.ipynb
   ```

---

## Supported Models & Hardware Notes

| Model | Backend | Hardware Requirements | Verified Language Support |
| :--- | :--- | :--- | :--- |
| **Gemini 3.5 Flash-Lite** | Google GenAI API | Negligible local RAM; requires `GEMINI_API_KEY` | English, Urdu, Roman Urdu |
| **FLAN-T5-base** | Local Hugging Face (`google/flan-t5-base`) | ~1 GB disk, ~1.5–2 GB RAM | Weak English baseline; does **not** reliably support Urdu or Roman Urdu |
| **Qwen2.5-7B-Instruct** | Local Hugging Face (`Qwen/Qwen2.5-7B-Instruct`) | ~15 GB disk; ~16 GB VRAM/RAM (FP16) or CUDA GPU (>=6 GB VRAM) with 4-bit quantization | Blocked cleanly on CPU-only <=16 GB RAM machines to prevent crashes |

---

## Evaluation Metrics & Limitations

`backend/evaluation.py` computes deterministic comparative indicators for:
- **Politeness:** Polite marker frequency + reduction in harsh/impolite terms.
- **Meaning Preservation:** Content-word Jaccard overlap + character 3-gram cosine similarity.
- **Fluency:** Length ratio balance, unique-token ratio, punctuation, and prompt-leakage detection.
- **Overall Score:** Weighted composite (`0.40 * politeness + 0.35 * meaning + 0.25 * fluency`).

**Limitations:** Automated heuristic and lexical/n-gram metrics approximate surface quality and cannot fully evaluate pragmatic tone, sarcasm, or low-resource Roman Urdu spelling variations. Human evaluation should complement automated scores.
