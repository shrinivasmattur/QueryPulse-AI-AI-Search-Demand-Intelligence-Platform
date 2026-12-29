# QueryPulse AI — AI Search Demand Intelligence Platform

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-1d6f72?style=for-the-badge)](https://querypulse-ai-ai-search-demand-intelligence-platformgit-rhekh8.streamlit.app/)

**Live Interactive Dashboard:** https://querypulse-ai-ai-search-demand-intelligence-platformgit-rhekh8.streamlit.app/

**AI Query Intelligence – India's AI Search Demand Estimator**  
An explainable, domain-agnostic system to estimate deduplicated monthly AI query-intent demand across **ChatGPT**, **Google Gemini**, and **Perplexity** in India—built as a product architecture & analytics solution for **Wakefit**.

> **Epistemic Transparency:** OpenAI, Google, and Perplexity do not expose private per-query prompt logs. Built-in presets use clearly labeled **illustrative proxy inputs** to demonstrate the estimation framework, propagated uncertainty intervals, and relative ranking mechanics—never claimed as direct private platform counts.

---

## Features
- **Semantic Query Clustering & Deduplication:** Uses multilingual `BAAI/bge-m3` embeddings (`sentence-transformers`) when installed, with an automatic TF-IDF Word + Character n-gram cosine fallback that works out of the box.
- **Zero-Shot Intent Classification:** Domain-agnostic detection across `broad_discovery`, `problem_solution`, `brand_comparison`, `budget_constrained`, and `advisory_regulated`—no hardcoded mattress dictionaries.
- **6-Factor Multiplicative Estimation Model:**
  $$\hat{Q}_{i,t} = (V_{\text{trad},i,t} \times M_{\text{exp},i}) \times R_{\text{geo},i} \times A_{\text{ai},t} \times P_{\text{intent},i} \times C_{\text{dedup},i}$$
- **Analytical Error Propagation:** Computes 1σ confidence ranges (`High`, `Medium-High`, `Medium`, `Low`) alongside **Relative Demand Score (0–100)**, **% Share**, and the **AI Search Demand Index (AISDI 0–100)**.
- **Interactive Streamlit Dashboard:** Wakefit & Cross-Industry presets, custom question paste, CSV upload, live sensitivity sliders (`A_ai`, `C_dedup`, `R_geo`, platform split), capped 1σ error-bar charts, formula audit expander, and CSV export.

---

## Quick Start

```bash
pip install -r requirements.txt
python estimator.py            # Runs self-test verifying exact math
python -m streamlit run app.py # Launches the dashboard at http://localhost:8501
```

### Optional Upgrades
```bash
pip install plotly                  # Interactive Plotly error bars
pip install sentence-transformers   # Multilingual EN + Hinglish + Indic (BAAI/bge-m3)
```

---

## Repository Structure
```text
├── app.py                                   # Interactive Streamlit dashboard
├── estimator.py                             # Clustering, intent classifier & 6-factor engine
├── sample_questions.csv                     # Sample multi-industry CSV for upload testing
├── requirements.txt                         # Python dependencies
├── .gitignore
└── docs/
    ├── Wakefit_AI_Query_Intelligence_Full_Report.md
    ├── Wakefit_Two_Page_Executive_Brief.md
    └── Wakefit_Two_Page_Executive_Brief.html  # Open in browser -> Print / Save as PDF
```

---

## CSV Upload Format
Provide a CSV containing a `question` column. Optional columns:
- `v_trad` — India monthly traditional search volume (e.g., from Google Keyword Planner)
- `m_exp` — Semantic expansion multiplier
- `p_intent` — AI-search propensity multiplier
- `momentum` — Recent trend velocity factor
- `variations` — Sample cluster query variations
