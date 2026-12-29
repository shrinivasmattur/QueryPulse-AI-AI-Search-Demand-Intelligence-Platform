# AI Query Intelligence — India's AI Search Demand Estimator
**Two-Page Executive Proposal & Assignment Submission for Wakefit**  
**Live Interactive Dashboard:** https://querypulse-ai-ai-search-demand-intelligence-platformgit-rhekh8.streamlit.app/  
**GitHub Repository:** https://github.com/shrinivasmattur/QueryPulse-AI-AI-Search-Demand-Intelligence-Platform

> *Note on Data Honesty:* ChatGPT, Google Gemini, and Perplexity do not release internal per-query prompt logs. All estimated query counts below are **illustrative model outputs** demonstrating the estimation engine—explicitly separated from public platform milestones and proxy signals.

---

<!-- PAGE 1 -->
## 1. Executive Summary & Problem Framing
Wakefit wants to estimate how many consumers in India ask AI platforms (ChatGPT, Gemini, Perplexity) four core purchase questions every month—and scale that capability to **any** future set of questions.

**The Core Insight:** Counting exact-match prompts is impossible and misleading. Users ask conversational, multi-turn questions in English and Hinglish (*"best orthopedic mattress for lower back pain under 20k"*). We therefore estimate **Deduplicated Monthly AI Query-Intent Demand (India)**: unique monthly user question-intent sessions mapped to semantic clusters.

**What Is Public vs. Private:**
- **Public macro context (Verified):** OpenAI announced **100M weekly active users** in India (its #2 market globally). Google partnered with Reliance Jio (Oct 2025) to bundle Google AI Pro for eligible 5G users (~13M driven to paid/pro tiers). Bharti Airtel bundled Perplexity Pro, lifting India into Perplexity's top 1–2 global web traffic markets (~10%–22% tracked share).
- **Unavailable private data:** Category-specific or prompt-level query counts on any of these three platforms.
- **Why this beats Google Search Volume alone:** Traditional keyword volume misses conversational long-tail queries, hides cross-platform overlap, and ignores **intent shift**—diagnostic (*back pain*) and comparison (*Wakefit vs. Sleepwell*) questions migrate to AI chatbots far faster than generic searches because shoppers want synthesized recommendations, not 10 links.

## 2. Solution & System Architecture
**AI Query Intelligence** accepts any batch of questions (1 to 10,000+), groups paraphrases automatically, fuses indirect public signals, and produces uncertainty-bounded demand rankings across industries with zero manual retuning.

```mermaid
flowchart LR
    A["Input Questions (Any Industry)"] --> B["Multilingual Embeddings (bge-m3) + Clustering"]
    B --> C["LLM Intent & Entity Tagger (Zero-Shot JSON)"]
    C --> D["Proxy Signal Fusion (Ads API, Trends, Autocomplete, Reddit)"]
    D --> E["6-Factor Demand Estimator + Uncertainty Band"]
    E --> F["Executive Dashboard (Score, Share, CI, Alerts)"]
```

**Core Stack:** Python · FastAPI · `BAAI/bge-m3` (`sentence-transformers`) · Agglomerative Clustering · Structured LLM JSON · Google Ads API (`KeywordPlanHistoricalMetricsService`) · Google Trends / SerpApi · Reddit API · PostgreSQL/`pgvector` · Streamlit MVP → React Prod.

## 3. Estimation Methodology (6-Factor Model)
For each canonical cluster $i$ in month $t$, estimated deduplicated monthly AI demand is:

$$\hat{Q}_{i,t} = \left(V_{\text{trad},i,t} \times M_{\text{exp},i}\right) \times R_{\text{geo},i} \times A_{\text{ai},t} \times P_{\text{intent},i} \times C_{\text{dedup},i}$$

| Factor | Meaning | Live Calibration Source |
| :--- | :--- | :--- |
| $V_{\text{trad}}$ | India traditional monthly search volume (seed keywords) | Google Ads API (`geo=India`) |
| $M_{\text{exp}}$ | Semantic expansion multiplier (long-tail & synonyms ÷ seed) | Autocomplete, PAA & deduped Keyword Planner variants |
| $R_{\text{geo}}$ | Geographic share attributable to India (`1.00` when pre-filtered) | Google Ads / Trends India geo filter |
| $A_{\text{ai}}$ | Macro AI-to-search substitution ratio (modeled assumption) | Quarterly India buyer survey (`n ≥ 500`) + WAU trend anchor |
| $P_{\text{intent}}$ | Relative AI-search propensity by intent class (e.g., comparison > generic) | Survey rating + query complexity features |
| $C_{\text{dedup}}$ | Deduplication factor collapsing multi-platform & multi-turn overlap | Survey overlap rate ($C \approx 1/\bar{k}_{\text{overlap}}$) |

**Key Mathematical Advantage:** Any uniform macro factor ($A_{\text{ai}}$, $R_{\text{geo}}$, constant $C_{\text{dedup}}$) **cancels out** in both **Relative Demand Score (0–100)** and **% Share**. Thus, strategic prioritization stays accurate even when absolute headcounts shift. Uncertainty is propagated analytically in quadrature ($\sigma_{\text{total}} = \sqrt{\sum \sigma_k^2}$) to output transparent 1-sigma confidence ranges.

---

<!-- PAGE 2 -->
## 4. Wakefit Four-Question Results *(Illustrative Demonstration — Not Actual Platform Counts)*
Using common illustrative priors ($R_{\text{geo}}=1.00$, $A_{\text{ai}}=0.22$, $C_{\text{dedup}}=0.85$):

| Wakefit Question | Intent Class | Est. Monthly AI Demand (1σ Range) | Relative Score | % Share | Confidence |
| :--- | :--- | ---: | ---: | ---: | :--- |
| **Q1. Best mattress in India?** | Broad Discovery | **58,379** *(40,573–76,185)* | **100.0** | **43.4%** | High ($\pm 30.5\%$) |
| **Q2. Mattress good for back pain?** | Problem / Health | **49,480** *(33,350–65,610)* | **84.8** | **36.8%** | Med-High ($\pm 32.6\%$) |
| **Q3. Wakefit better than Sleepwell?** | Brand Comparison | **9,246** *(5,862–12,630)* | **15.8** | **6.9%** | Medium ($\pm 36.6\%$) |
| **Q4. Mattress under ₹20,000?** | Budget Purchase | **17,381** *(12,080–22,682)* | **29.8** | **12.9%** | High ($\pm 30.5\%$) |
| **Total (4 Clusters)** | — | **134,486** *(91,865–177,107)* | — | **100.0%** | — |

**Example Step-by-Step (Q1):** $135,000 \times 1.85\;(M_{\text{exp}}) \times 1.00 \times 0.22 \times 1.25\;(P_{\text{intent}}) \times 0.85 = \mathbf{58,379}$.

### Strategic Takeaways for Wakefit Leadership
1. **Q2 ("Back Pain") Nearly Matches Q1:** While generic head-terms dominate Google Ads, conversational symptom expansion pushes Q2 to **84.8% of Q1**. *Action:* Build clinically grounded, citation-ready orthopedic guides for Generative Engine Optimization (GEO).
2. **Q3 ("Wakefit vs. Sleepwell") Punches Above Its Weight:** Only **6.9%** of volume, yet the **highest conversion intent** ($P_{\text{intent}}=1.55$). *Action:* Publish transparent side-by-side comparison matrices (foam density, warranty, trial, price/sq. ft.) easily parsed by LLMs.
3. **Q4 ("Under ₹20,000") Requires Machine-Readable Catalog Data:** Structured `Product` / `Offer` schema ensures Perplexity, Gemini, and ChatGPT Search cite accurate Wakefit pricing and live stock.
4. **Generalizes Immediately:** Tested unchanged across five unrelated industries (*smartphones under ₹30k, student laptops, mutual funds, EV scooters, insurance*), automatically assigning wider uncertainty bands ($\pm 39.8\%$) to ambiguous advisory queries.

## 5. Differentiating Product Features
- **Confidence-Aware Scenario Sliders:** Leadership stress-tests conservative vs. aggressive AI adoption assumptions live.
- **AI Search Demand Index (AISDI 0–100):** Tracks *Volume × AI Propensity × Momentum* month-over-month.
- **Semantic & Hinglish Expansion:** Discovers conversational variants (e.g., *"kamar dard ke liye gadda"*).
- **Competitor Share-of-Question Matrix:** Benchmarks Wakefit against Sleepwell, Emma, Sleepyhead & Duroflex.
- **Emerging Question Velocity Radar:** Catches rising Reddit/Trends topics before Keyword Planner updates.
- **Phase 2 Demand × Citation Gap Audit:** Pairs demand estimates with live LLM mention rates to measure true GEO ROI.

## 6. Key Limitations & 16-Week Implementation Roadmap
*Key limitations:* No direct platform logs (solved via relative KPIs + confidence bands); English proxy bias in Tier-2/3 India (mitigated via multilingual `bge-m3` expansion); multi-turn/AI-Overview boundary ambiguity (mitigated via `n=500` India buyer survey + GA4 AI-referral validation).

| Phase | Weeks | Core Milestone | Measurable Output |
| :--- | :--- | :--- | :--- |
| **0 · Calibration** | 1–2 | Google Ads/Trends/Reddit API setup + `n=500` India survey | Live proxy feeds + empirical priors |
| **1 · MVP Engine** | 3–6 | FastAPI pipeline, clustering, 6-factor model, Streamlit UI | 500 questions estimated in <3 min |
| **2 · Wakefit V1** | 7–10 | Competitor matrix, Emerging Radar, PDF/CSV exports | Weekly SEO/Growth team adoption |
| **3 · Scale & Audit** | 11–16 | React dashboard, Hinglish/Indic, Citation Audit, GA4 loop | Monthly *Demand × Citation Gap* KPI |

*Full technical appendix, mathematical derivations, cross-industry benchmark table, verified public references, and reproducible AI prompts are included in the companion report: [Wakefit_AI_Query_Intelligence_Full_Report.md](Wakefit_AI_Query_Intelligence_Full_Report.md).*
