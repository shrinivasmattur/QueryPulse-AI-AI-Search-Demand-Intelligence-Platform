"""Core NLP Clustering, Intent Classification & 6-Factor Demand Estimator.

AI Query Intelligence — India's AI Search Demand Estimator (MVP Engine).

IMPORTANT: Built-in presets use clearly labeled ILLUSTRATIVE inputs to demonstrate
the mathematical pipeline before live Google Ads API / Trends API credentials and
India panel survey calibration are connected. They are NOT private query logs
from ChatGPT, Google Gemini, or Perplexity.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, asdict
from typing import Optional

import numpy as np
import pandas as pd

try:
    from sklearn.cluster import AgglomerativeClustering
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

try:
    from sentence_transformers import SentenceTransformer

    HAS_ST = True
except ImportError:
    HAS_ST = False


# ---------------------------------------------------------------------------
# Intent taxonomy & transparent priors (calibrated via India survey in prod)
# ---------------------------------------------------------------------------
INTENT_PRIORS: dict[str, dict] = {
    "broad_discovery": {
        "label": "Broad Commercial Discovery",
        "funnel": "TOFU/MOFU",
        "m_exp": 1.85,
        "p_intent": 1.25,
        "sigma_v": 0.10,
        "sigma_m": 0.12,
        "sigma_p": 0.15,
    },
    "problem_solution": {
        "label": "Problem-Solution / Health / Persona",
        "funnel": "MOFU",
        "m_exp": 2.05,
        "p_intent": 1.42,
        "sigma_v": 0.12,
        "sigma_m": 0.14,
        "sigma_p": 0.16,
    },
    "brand_comparison": {
        "label": "Direct Brand Comparison",
        "funnel": "BOFU",
        "m_exp": 1.45,
        "p_intent": 1.55,
        "sigma_v": 0.18,
        "sigma_m": 0.15,
        "sigma_p": 0.18,
    },
    "budget_constrained": {
        "label": "Budget-Constrained Purchase",
        "funnel": "MOFU/BOFU",
        "m_exp": 1.75,
        "p_intent": 1.35,
        "sigma_v": 0.10,
        "sigma_m": 0.12,
        "sigma_p": 0.15,
    },
    "advisory_regulated": {
        "label": "Advisory / High-Stakes Choice",
        "funnel": "TOFU/MOFU",
        "m_exp": 2.28,
        "p_intent": 1.62,
        "sigma_v": 0.18,
        "sigma_m": 0.17,
        "sigma_p": 0.19,
    },
}


# ---------------------------------------------------------------------------
# Built-in Illustrative Presets (exact match with Wakefit report math)
# ---------------------------------------------------------------------------
WAKEFIT_PRESET: list[dict] = [
    {
        "question": "Which is the best mattress in India?",
        "intent_class": "broad_discovery",
        "intent_label": "Broad Commercial Discovery (TOFU/MOFU)",
        "v_trad": 135000,
        "m_exp": 1.85,
        "p_intent": 1.25,
        "sigma_v": 0.10,
        "sigma_m": 0.12,
        "sigma_p": 0.15,
        "variations": "top mattress brands in India 2026; best orthopedic vs memory foam mattress; Wakefit vs Emma vs Sleepyhead; best mattress for Indian summer",
        "momentum": 1.05,
        "data_tag": "Illustrative",
    },
    {
        "question": "Which mattress is good for back pain?",
        "intent_class": "problem_solution",
        "intent_label": "Problem-Solution / Health Advisory (MOFU)",
        "v_trad": 90000,
        "m_exp": 2.10,
        "p_intent": 1.40,
        "sigma_v": 0.12,
        "sigma_m": 0.14,
        "sigma_p": 0.16,
        "variations": "best orthopedic mattress for lower back pain India; mattress for slip disc / spondylitis; firm vs medium firm for backache; doctor recommended mattress",
        "momentum": 1.12,
        "data_tag": "Illustrative",
    },
    {
        "question": "Is Wakefit better than Sleepwell?",
        "intent_class": "brand_comparison",
        "intent_label": "Direct Brand Comparison (BOFU)",
        "v_trad": 22000,
        "m_exp": 1.45,
        "p_intent": 1.55,
        "sigma_v": 0.18,
        "sigma_m": 0.15,
        "sigma_p": 0.18,
        "variations": "Wakefit vs Sleepwell which is better; Wakefit Orthopedic vs Sleepwell Pro FitRest; durability comparison Wakefit Sleepwell; Wakefit vs Sleepwell warranty",
        "momentum": 1.18,
        "data_tag": "Illustrative",
    },
    {
        "question": "Which mattress should I buy under ₹20,000?",
        "intent_class": "budget_constrained",
        "intent_label": "Budget-Constrained Purchase (MOFU/BOFU)",
        "v_trad": 40500,
        "m_exp": 1.70,
        "p_intent": 1.35,
        "sigma_v": 0.10,
        "sigma_m": 0.12,
        "sigma_p": 0.15,
        "variations": "best queen mattress under 20000 India; best king size mattress under 20k; Wakefit mattress price under 20000; value for money mattress India",
        "momentum": 1.08,
        "data_tag": "Illustrative",
    },
]

CROSS_INDUSTRY_PRESET: list[dict] = [
    {
        "question": "Best smartphone under ₹30,000",
        "intent_class": "budget_constrained",
        "intent_label": "Consumer Electronics · Budget Comparison",
        "v_trad": 450000,
        "m_exp": 1.90,
        "p_intent": 1.35,
        "sigma_v": 0.10,
        "sigma_m": 0.12,
        "sigma_p": 0.15,
        "variations": "best 5G phone under 30000 India; camera phone under 30k; gaming smartphone under 30000",
        "momentum": 1.10,
        "data_tag": "Illustrative",
    },
    {
        "question": "Best laptop for students",
        "intent_class": "problem_solution",
        "intent_label": "Consumer Electronics · Persona Discovery",
        "v_trad": 246000,
        "m_exp": 2.00,
        "p_intent": 1.45,
        "sigma_v": 0.12,
        "sigma_m": 0.14,
        "sigma_p": 0.16,
        "variations": "best laptop for college coding India; lightweight student laptop under 50k; laptop for engineering students",
        "momentum": 1.06,
        "data_tag": "Illustrative",
    },
    {
        "question": "Which mutual fund is good for beginners?",
        "intent_class": "advisory_regulated",
        "intent_label": "BFSI / Investing · Advisory",
        "v_trad": 110000,
        "m_exp": 2.25,
        "p_intent": 1.60,
        "sigma_v": 0.16,
        "sigma_m": 0.16,
        "sigma_p": 0.18,
        "variations": "best SIP for beginners India; index fund vs large cap mutual fund; how to start investing in mutual funds",
        "momentum": 1.16,
        "data_tag": "Illustrative",
    },
    {
        "question": "Best electric scooter in India",
        "intent_class": "broad_discovery",
        "intent_label": "Mobility / EV · Broad Discovery",
        "v_trad": 201000,
        "m_exp": 1.75,
        "p_intent": 1.25,
        "sigma_v": 0.10,
        "sigma_m": 0.12,
        "sigma_p": 0.15,
        "variations": "top EV scooter India range comparison; Ola vs Ather vs TVS iQube; best electric scooter for daily commute",
        "momentum": 1.14,
        "data_tag": "Illustrative",
    },
    {
        "question": "Which insurance policy should I buy?",
        "intent_class": "advisory_regulated",
        "intent_label": "BFSI / Insurance · Personalized Advisory",
        "v_trad": 74000,
        "m_exp": 2.30,
        "p_intent": 1.65,
        "sigma_v": 0.20,
        "sigma_m": 0.18,
        "sigma_p": 0.20,
        "variations": "best term insurance plan India; health insurance comparison family floater; how to choose insurance policy",
        "momentum": 1.09,
        "data_tag": "Illustrative",
    },
]


# ---------------------------------------------------------------------------
# Normalization & Zero-Shot Heuristic Intent Classifier (no manual domain dict)
# ---------------------------------------------------------------------------
def normalize_question(q: str) -> str:
    """Normalize whitespace and Indian rupee shorthand (e.g., 20k -> ₹20,000)."""
    text = re.sub(r"\s+", " ", q.strip())

    def _expand_k(match: re.Match) -> str:
        val = int(match.group(1)) * 1000
        return f"₹{val:,}"

    text = re.sub(r"(?:rs\.?|inr|₹)?\s*(\d{1,3})k\b", _expand_k, text, flags=re.I)
    return text


def classify_intent_heuristic(question: str) -> dict:
    """Domain-agnostic zero-shot intent classifier using structural cues.

    In production, swap or augment with an LLM JSON classifier (temperature=0).
    """
    q = question.lower()

    # Detect price constraint (₹ / rs / under / below / budget)
    has_price = bool(re.search(r"(under|below|within|budget|₹|rs\.?|inr|\d+k\b|\d{2},?\d{3})", q))
    # Detect direct brand/entity comparison
    has_compare = bool(re.search(r"(\bvs\.?\b|\bversus\b|\bbetter than\b|\bcompare\b|\bdifference between\b|\bor\b)", q))
    # Detect advisory / regulated / high-stakes decisions
    has_advisory = bool(
        re.search(
            r"(mutual fund|insurance|invest|policy|loan|tax|credit card|sip|should i buy|which .* should i)",
            q,
        )
    )
    # Detect problem / symptom / persona fit
    has_problem = bool(
        re.search(
            r"(back pain|pain|spondylitis|disc|acne|hair fall|allergy|for students|for beginners|for seniors|for kids|good for|relief|side sleeper)",
            q,
        )
    )

    if has_compare and not has_price:
        key = "brand_comparison"
    elif has_advisory and not has_price:
        key = "advisory_regulated"
    elif has_price:
        key = "budget_constrained"
    elif has_problem:
        key = "problem_solution"
    else:
        key = "broad_discovery"

    prior = INTENT_PRIORS[key].copy()
    prior["intent_class"] = key
    prior["intent_label"] = f"{prior['label']} ({prior['funnel']})"
    return prior


def estimate_default_v_trad(intent_class: str) -> int:
    """Fallback placeholder when user uploads questions without V_trad column."""
    defaults = {
        "broad_discovery": 100000,
        "problem_solution": 65000,
        "brand_comparison": 20000,
        "budget_constrained": 45000,
        "advisory_regulated": 55000,
    }
    return defaults.get(intent_class, 50000)


# ---------------------------------------------------------------------------
# Semantic Clustering & Deduplication
# ---------------------------------------------------------------------------
def cluster_questions(
    questions: list[str],
    similarity_threshold: float = 0.55,
    use_sentence_transformers: bool = False,
    st_model_name: str = "BAAI/bge-m3",
) -> tuple[list[int], str]:
    """Cluster semantically similar questions.

    Uses Sentence-Transformers (`BAAI/bge-m3`) when requested and installed;
    otherwise falls back cleanly to TF-IDF word + char n-gram cosine clustering.
    Returns (cluster_labels, backend_name).
    """
    n = len(questions)
    if n <= 1:
        return [0] * n, "single-item"

    norm_qs = [normalize_question(q).lower() for q in questions]

    if use_sentence_transformers and HAS_ST:
        try:
            model = SentenceTransformer(st_model_name)
            embs = model.encode(norm_qs, normalize_embeddings=True)
            sim = np.clip(embs @ embs.T, -1.0, 1.0)
            dist = np.clip(1.0 - sim, 0.0, 2.0)
            clustering = AgglomerativeClustering(
                n_clusters=None,
                metric="precomputed",
                linkage="average",
                distance_threshold=1.0 - max(0.65, similarity_threshold),
            ).fit(dist)
            return clustering.labels_.tolist(), f"Sentence-Transformers ({st_model_name})"
        except Exception:
            pass  # Gracefully fall back if offline / model not cached

    if HAS_SKLEARN:
        vec_word = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        vec_char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        x_w = vec_word.fit_transform(norm_qs)
        x_c = vec_char.fit_transform(norm_qs)
        sim_w = cosine_similarity(x_w)
        sim_c = cosine_similarity(x_c)
        sim = 0.65 * sim_w + 0.35 * sim_c
        dist = np.clip(1.0 - sim, 0.0, 1.0)
        clustering = AgglomerativeClustering(
            n_clusters=None,
            metric="precomputed",
            linkage="average",
            distance_threshold=1.0 - similarity_threshold,
        ).fit(dist)
        return clustering.labels_.tolist(), "TF-IDF Word+Char Cosine Fallback"

    # Minimal pure-Python Jaccard fallback if sklearn missing
    labels = list(range(n))
    token_sets = [set(re.findall(r"[a-z0-9]+", q)) for q in norm_qs]
    next_cluster = 0
    assigned = [-1] * n
    for i in range(n):
        if assigned[i] != -1:
            continue
        assigned[i] = next_cluster
        for j in range(i + 1, n):
            if assigned[j] == -1:
                union = len(token_sets[i] | token_sets[j]) or 1
                if len(token_sets[i] & token_sets[j]) / union >= similarity_threshold:
                    assigned[j] = next_cluster
        next_cluster += 1
    return assigned, "Jaccard Token Fallback"


# ---------------------------------------------------------------------------
# 6-Factor Multiplicative Estimation Engine + Analytical Error Propagation
# ---------------------------------------------------------------------------
def confidence_tier(sigma_pct: float) -> str:
    if sigma_pct <= 31.0:
        return "High"
    if sigma_pct <= 34.0:
        return "Medium-High"
    if sigma_pct <= 38.0:
        return "Medium"
    return "Low"


def run_estimation(
    rows: list[dict],
    r_geo: float = 1.00,
    a_ai: float = 0.22,
    c_dedup: float = 0.85,
    sigma_a: float = 0.20,
    sigma_c: float = 0.08,
    w_chatgpt: float = 0.50,
    w_gemini: float = 0.35,
    w_perplexity: float = 0.15,
    cluster_sim_threshold: float = 0.62,
    use_sentence_transformers: bool = False,
) -> tuple[pd.DataFrame, str]:
    """Run full clustering + 6-factor estimation pipeline on input records."""
    if not rows:
        return pd.DataFrame(), "none"

    questions = [normalize_question(str(r["question"])) for r in rows]
    labels, backend = cluster_questions(
        questions,
        similarity_threshold=cluster_sim_threshold,
        use_sentence_transformers=use_sentence_transformers,
    )

    # Normalize platform weights to sum to 1.0
    w_sum = (w_chatgpt + w_gemini + w_perplexity) or 1.0
    wc, wg, wp = w_chatgpt / w_sum, w_gemini / w_sum, w_perplexity / w_sum

    records = []
    for idx, row in enumerate(rows):
        q_norm = questions[idx]
        if "intent_class" in row and row["intent_class"] in INTENT_PRIORS:
            ic = row["intent_class"]
            prior = INTENT_PRIORS[ic]
            intent_label = row.get("intent_label", f"{prior['label']} ({prior['funnel']})")
        else:
            inferred = classify_intent_heuristic(q_norm)
            ic = inferred["intent_class"]
            prior = INTENT_PRIORS[ic]
            intent_label = row.get("intent_label", inferred["intent_label"])

        v_trad = float(row.get("v_trad") or estimate_default_v_trad(ic))
        m_exp = float(row.get("m_exp") or prior["m_exp"])
        p_intent = float(row.get("p_intent") or prior["p_intent"])
        sv = float(row.get("sigma_v") or prior["sigma_v"])
        sm = float(row.get("sigma_m") or prior["sigma_m"])
        sp = float(row.get("sigma_p") or prior["sigma_p"])
        momentum = float(row.get("momentum") or 1.05)

        q_raw = v_trad * m_exp * r_geo * a_ai * p_intent * c_dedup
        q_hat = round(q_raw)
        sigma_total = round(math.sqrt(sv**2 + sm**2 + sigma_a**2 + sp**2 + sigma_c**2), 3)
        sigma_pct = round(sigma_total * 100.0, 1)

        low = round(q_hat * max(0.0, 1.0 - sigma_total))
        high = round(q_hat * (1.0 + sigma_total))

        chatgpt_est = round(q_hat * wc)
        gemini_est = round(q_hat * wg)
        perplexity_est = q_hat - chatgpt_est - gemini_est

        records.append(
            {
                "cluster_id": f"C{labels[idx] + 1}",
                "question": q_norm,
                "intent_class": ic,
                "intent_label": intent_label,
                "variations": row.get("variations", "Auto-generated at runtime via Autocomplete / PAA / LLM"),
                "v_trad": round(v_trad),
                "m_exp": round(m_exp, 2),
                "p_intent": round(p_intent, 2),
                "momentum": round(momentum, 2),
                "est_monthly_demand": q_hat,
                "low_1sigma": low,
                "high_1sigma": high,
                "sigma_pct": sigma_pct,
                "confidence": confidence_tier(sigma_pct),
                "chatgpt_est": chatgpt_est,
                "gemini_est": gemini_est,
                "perplexity_est": perplexity_est,
                "data_tag": row.get("data_tag", "User Input + Heuristic Prior"),
            }
        )

    df = pd.DataFrame(records)
    total_q = df["est_monthly_demand"].sum() or 1
    max_q = df["est_monthly_demand"].max() or 1

    df["relative_score"] = (df["est_monthly_demand"] / max_q * 100.0).round(1)
    df["pct_share"] = (df["est_monthly_demand"] / total_q * 100.0).round(1)

    # AI Search Demand Index (AISDI 0-100): composite of volume x propensity x momentum
    raw_aisdi = df["est_monthly_demand"] * df["p_intent"] * df["momentum"]
    max_aisdi = raw_aisdi.max() or 1
    df["aisdi_index"] = (raw_aisdi / max_aisdi * 100.0).round(1)

    return df.sort_values("est_monthly_demand", ascending=False).reset_index(drop=True), backend


def run_self_test() -> None:
    """Assert exact agreement with verified Wakefit & Cross-Industry report math."""
    wf_df, backend = run_estimation(WAKEFIT_PRESET)
    assert wf_df["est_monthly_demand"].sum() == 134486, wf_df["est_monthly_demand"].sum()
    q1 = wf_df.iloc[0]
    assert q1["est_monthly_demand"] == 58379, q1["est_monthly_demand"]
    assert q1["low_1sigma"] == 40573 and q1["high_1sigma"] == 76185, (q1["low_1sigma"], q1["high_1sigma"])
    assert q1["sigma_pct"] == 30.5, q1["sigma_pct"]

    ci_df, _ = run_estimation(CROSS_INDUSTRY_PRESET)
    assert ci_df["est_monthly_demand"].sum() == 558040, ci_df["est_monthly_demand"].sum()
    print(f"SELF-TEST PASSED! Clustering backend: {backend}")
    print(wf_df[["question", "est_monthly_demand", "low_1sigma", "high_1sigma", "relative_score", "pct_share", "confidence"]].to_string(index=False))
    print("\nCross-Industry Total:", int(ci_df["est_monthly_demand"].sum()))


if __name__ == "__main__":
    run_self_test()
