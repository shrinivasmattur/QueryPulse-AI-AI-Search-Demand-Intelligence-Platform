"""AI Query Intelligence — India's AI Search Demand Estimator (Streamlit MVP).

Runs out-of-the-box with streamlit + pandas + numpy + scikit-learn.
Automatically upgrades visuals if plotly is installed, and embeddings if
sentence-transformers is installed.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from estimator import (
    CROSS_INDUSTRY_PRESET,
    HAS_ST,
    WAKEFIT_PRESET,
    run_estimation,
)

try:
    import plotly.express as px
    import plotly.graph_objects as go

    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

try:
    import altair as alt

    HAS_ALTAIR = True
except ImportError:
    HAS_ALTAIR = False


st.set_page_config(
    page_title="AI Query Intelligence — India",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Header & Epistemic Notice
# ---------------------------------------------------------------------------
st.title("AI Query Intelligence — India's AI Search Demand Estimator")
st.caption(
    "Product Architecture MVP built for **Wakefit** · Estimates deduplicated monthly "
    "AI query-intent demand across ChatGPT, Google Gemini & Perplexity."
)

st.info(
    "**Epistemic Transparency Notice:** No public API provides internal query logs from "
    "ChatGPT, Gemini, or Perplexity. Built-in presets use **illustrative proxy inputs** "
    "to demonstrate the 6-factor model, semantic clustering, and propagated 1σ confidence bands. "
    "Upload a Google Keyword Planner CSV to plug in live India search demand anchors."
)

# ---------------------------------------------------------------------------
# Sidebar Controls (Scenario Sliders & Data Mode)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("1. Question Input Mode")
    mode = st.radio(
        "Choose dataset",
        [
            "Wakefit Preset (4 questions)",
            "Cross-Industry Demo (5 questions)",
            "Custom Questions (Paste text)",
            "Upload CSV (Keyword Planner / Custom)",
        ],
    )

    st.divider()
    st.header("2. Macro Assumptions (Live Sliders)")
    st.caption("Test conservative vs. aggressive AI adoption scenarios live.")
    a_ai = st.slider(
        "AI Adoption / Substitution Ratio (A_ai)",
        min_value=0.05,
        max_value=0.60,
        value=0.22,
        step=0.01,
        help="Global macro ratio cancels out in Relative Demand Score & % Share.",
    )
    c_dedup = st.slider(
        "Cross-Platform Dedup Factor (C_dedup)",
        min_value=0.50,
        max_value=1.00,
        value=0.85,
        step=0.01,
        help="Converts raw multi-platform / multi-turn prompts into unique user-intent sessions.",
    )
    r_geo = st.slider(
        "India Geographic Relevance (R_geo)",
        min_value=0.10,
        max_value=1.00,
        value=1.00,
        step=0.05,
        help="Keep 1.00 when Google Ads volumes are already filtered to India.",
    )

    st.divider()
    st.header("3. Platform Split Weights")
    w_cg = st.slider("ChatGPT share (%)", 0, 100, 50)
    w_gm = st.slider("Google Gemini share (%)", 0, 100, 35)
    w_px = st.slider("Perplexity share (%)", 0, 100, 15)

    st.divider()
    st.header("4. Clustering Settings")
    sim_thresh = st.slider("Semantic Cluster Threshold", 0.35, 0.90, 0.62, 0.01)
    use_st = st.checkbox(
        "Use Multilingual BAAI/bge-m3 Embeddings",
        value=False,
        disabled=not HAS_ST,
        help="Install sentence-transformers to enable transformer embeddings; otherwise uses TF-IDF cosine clustering.",
    )
    if not HAS_ST:
        st.caption("`sentence-transformers` not installed — using zero-crash TF-IDF Word+Char Cosine clustering.")

# ---------------------------------------------------------------------------
# Load Input Rows
# ---------------------------------------------------------------------------
rows: list[dict] = []
if mode == "Wakefit Preset (4 questions)":
    rows = WAKEFIT_PRESET
elif mode == "Cross-Industry Demo (5 questions)":
    rows = CROSS_INDUSTRY_PRESET
elif mode == "Custom Questions (Paste text)":
    st.subheader("Enter Any Questions (One per Line)")
    default_text = (
        "Which is the best mattress in India?\n"
        "Best mattress for lower back pain?\n"
        "Wakefit vs Duroflex which is better?\n"
        "Best water purifier under 15k in India\n"
        "Which term insurance policy should I buy?"
    )
    raw_text = st.text_area("Questions", value=default_text, height=140)
    for line in raw_text.splitlines():
        q = line.strip()
        if q:
            rows.append({"question": q, "data_tag": "Custom Input + Heuristic Prior"})
else:
    st.subheader("Upload CSV")
    st.caption(
        "Required column: `question`. Optional: `v_trad`, `m_exp`, `p_intent`, `momentum`, `variations`."
    )
    uploaded = st.file_uploader("Upload questions CSV", type=["csv"])
    if uploaded is not None:
        up_df = pd.read_csv(uploaded)
        if "question" not in up_df.columns:
            st.error("CSV must contain a `question` column.")
        else:
            for _, r in up_df.iterrows():
                item = {"question": str(r["question"]), "data_tag": "Uploaded CSV"}
                for col in ["v_trad", "m_exp", "p_intent", "momentum", "variations"]:
                    if col in up_df.columns and pd.notna(r[col]):
                        item[col] = r[col]
                rows.append(item)
    else:
        st.warning("Upload a CSV file above (or try `sample_questions.csv` from the project folder).")

if not rows:
    st.stop()

# ---------------------------------------------------------------------------
# Run Estimation Engine
# ---------------------------------------------------------------------------
df, backend = run_estimation(
    rows,
    r_geo=r_geo,
    a_ai=a_ai,
    c_dedup=c_dedup,
    w_chatgpt=w_cg / 100.0,
    w_gemini=w_gm / 100.0,
    w_perplexity=w_px / 100.0,
    cluster_sim_threshold=sim_thresh,
    use_sentence_transformers=use_st,
)

# ---------------------------------------------------------------------------
# Executive KPI Strip
# ---------------------------------------------------------------------------
total_est = int(df["est_monthly_demand"].sum())
total_low = int(df["low_1sigma"].sum())
total_high = int(df["high_1sigma"].sum())
n_clusters = df["cluster_id"].nunique()
top_row = df.iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Total Est. Monthly AI Demand",
    f"{total_est:,}",
    delta=f"Range: {total_low:,} – {total_high:,}",
    delta_color="off",
)
c2.metric("Detected Query Clusters", f"{n_clusters} / {len(df)}", delta=f"Backend: {backend.split(' ')[0]}", delta_color="off")
c3.metric("Top Question Demand", f"{int(top_row['est_monthly_demand']):,}", delta="RDS 100.0", delta_color="off")
c4.metric(
    "Highest Intent Propensity",
    f"{df['p_intent'].max():.2f}x",
    delta=df.loc[df["p_intent"].idxmax(), "intent_class"].replace("_", " ").title(),
    delta_color="off",
)

# ---------------------------------------------------------------------------
# Charts Row
# ---------------------------------------------------------------------------
st.subheader("Demand Ranking with Propagated Uncertainty & Platform Split")
col_left, col_right = st.columns(2)

# Build crisp short labels for readable chart axes
def _short_label(q: str, max_len: int = 19) -> str:
    clean = (
        q.replace("Which is the ", "")
        .replace("Which mattress is ", "")
        .replace("Which mattress should I ", "")
        .replace("Is ", "")
        .replace("?", "")
    )
    return clean if len(clean) <= max_len else clean[: max_len - 1].rstrip() + "…"

df["short_label"] = df["question"].apply(_short_label)

with col_left:
    st.markdown("**Estimated Monthly AI Demand (1σ Uncertainty Band)**")
    if HAS_PLOTLY:
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                x=df["short_label"],
                y=df["est_monthly_demand"],
                error_y=dict(
                    type="data",
                    symmetric=False,
                    array=df["high_1sigma"] - df["est_monthly_demand"],
                    arrayminus=df["est_monthly_demand"] - df["low_1sigma"],
                ),
                marker_color="#1d6f72",
                text=[f"{v:,} ({s:.1f}%)" for v, s in zip(df["est_monthly_demand"], df["pct_share"])],
                textposition="outside",
            )
        )
        fig.update_layout(
            height=380,
            margin=dict(l=10, r=10, t=20, b=90),
            xaxis_tickangle=-20,
            yaxis_title="Est. Monthly Queries (India)",
        )
        st.plotly_chart(fig, use_container_width=True)
    elif HAS_ALTAIR:
        base = alt.Chart(df).encode(
            x=alt.X(
                "short_label:N",
                sort="-y",
                title=None,
                axis=alt.Axis(labelAngle=-22, labelLimit=140, labelOverlap=False),
            )
        )
        bars = base.mark_bar(color="#1d6f72", cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            y=alt.Y("est_monthly_demand:Q", title="Est. Monthly Queries (India)"),
            tooltip=[
                alt.Tooltip("question:N", title="Question"),
                alt.Tooltip("est_monthly_demand:Q", title="Est. Demand/mo", format=","),
                alt.Tooltip("low_1sigma:Q", title="Low (1σ)", format=","),
                alt.Tooltip("high_1sigma:Q", title="High (1σ)", format=","),
                alt.Tooltip("pct_share:Q", title="% Share", format=".1f"),
                alt.Tooltip("confidence:N", title="Confidence"),
            ],
        )
        error_bars = base.mark_rule(color="#2b2d42", strokeWidth=2).encode(
            y="low_1sigma:Q",
            y2="high_1sigma:Q",
        )
        caps = base.mark_tick(color="#2b2d42", thickness=2, size=10).encode(y="high_1sigma:Q") + base.mark_tick(
            color="#2b2d42", thickness=2, size=10
        ).encode(y="low_1sigma:Q")
        st.altair_chart((bars + error_bars + caps).properties(height=340), use_container_width=True)
    else:
        chart_df = df.set_index("short_label")[["est_monthly_demand"]]
        st.bar_chart(chart_df, height=340)

with col_right:
    st.markdown("**Illustrative Platform Split (ChatGPT · Gemini · Perplexity)**")
    plat_long = df.melt(
        id_vars=["question", "short_label", "est_monthly_demand"],
        value_vars=["chatgpt_est", "gemini_est", "perplexity_est"],
        var_name="Platform",
        value_name="Estimated Queries",
    )
    plat_long["Platform"] = plat_long["Platform"].map(
        {
            "chatgpt_est": "ChatGPT",
            "gemini_est": "Google Gemini",
            "perplexity_est": "Perplexity",
        }
    )
    if HAS_PLOTLY:
        fig2 = px.bar(
            plat_long,
            x="short_label",
            y="Estimated Queries",
            color="Platform",
            barmode="stack",
            color_discrete_map={
                "ChatGPT": "#2b2d42",
                "Google Gemini": "#1d6f72",
                "Perplexity": "#e76f51",
            },
        )
        fig2.update_layout(height=380, margin=dict(l=10, r=10, t=20, b=90), xaxis_tickangle=-20)
        st.plotly_chart(fig2, use_container_width=True)
    elif HAS_ALTAIR:
        order_list = df["short_label"].tolist()
        plat_chart = (
            alt.Chart(plat_long)
            .mark_bar(cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
            .encode(
                x=alt.X(
                    "short_label:N",
                    sort=order_list,
                    title=None,
                    axis=alt.Axis(labelAngle=-22, labelLimit=140, labelOverlap=False),
                ),
                y=alt.Y("Estimated Queries:Q", title="Est. Monthly Queries (India)"),
                color=alt.Color(
                    "Platform:N",
                    scale=alt.Scale(
                        domain=["ChatGPT", "Google Gemini", "Perplexity"],
                        range=["#2b2d42", "#1d6f72", "#e76f51"],
                    ),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
                tooltip=[
                    alt.Tooltip("question:N", title="Question"),
                    alt.Tooltip("Platform:N", title="Platform"),
                    alt.Tooltip("Estimated Queries:Q", title="Est. Queries", format=","),
                ],
            )
            .properties(height=340)
        )
        st.altair_chart(plat_chart, use_container_width=True)
    else:
        plat_df = df.set_index("short_label")[["chatgpt_est", "gemini_est", "perplexity_est"]].rename(
            columns={"chatgpt_est": "ChatGPT", "gemini_est": "Gemini", "perplexity_est": "Perplexity"}
        )
        st.bar_chart(plat_df, height=340)

# ---------------------------------------------------------------------------
# Detailed Output Table & CSV Export
# ---------------------------------------------------------------------------
st.subheader("Detailed Cluster Estimates & Confidence Table")
display_cols = {
    "cluster_id": "Cluster",
    "question": "Original Question",
    "intent_label": "Detected Intent",
    "v_trad": "V_trad (Anchor)",
    "m_exp": "M_exp",
    "p_intent": "P_intent",
    "est_monthly_demand": "Est. Demand/mo",
    "low_1sigma": "Low (1σ)",
    "high_1sigma": "High (1σ)",
    "relative_score": "Rel. Score",
    "pct_share": "% Share",
    "aisdi_index": "AISDI (0–100)",
    "confidence": "Confidence",
    "sigma_pct": "±σ (%)",
}
st.dataframe(
    df[list(display_cols.keys())].rename(columns=display_cols),
    use_container_width=True,
    hide_index=True,
)

with st.expander("View Query Variations & Formula Audit per Cluster"):
    for _, r in df.iterrows():
        st.markdown(
            f"**{r['cluster_id']} · {r['question']}**  \n"
            f"- *Formula:* `{r['v_trad']:,} × {r['m_exp']} × {r_geo:.2f} × {a_ai:.2f} × {r['p_intent']} × {c_dedup:.2f}` "
            f"= **{r['est_monthly_demand']:,}** (`{r['low_1sigma']:,}–{r['high_1sigma']:,}`, {r['confidence']})  \n"
            f"- *Variations:* {r['variations']}  \n"
            f"- *Data Tag:* `{r['data_tag']}`"
        )

csv_bytes = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Results as CSV",
    data=csv_bytes,
    file_name="ai_query_intelligence_estimates.csv",
    mime="text/csv",
)

st.caption(
    f"Clustering backend active: `{backend}` · Notice how shifting `A_ai` or `C_dedup` scales "
    "absolute monthly totals while keeping `Rel. Score` and `% Share` invariant."
)
