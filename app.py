import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from services.pdf_service import extract_pages
from services.clause_service import extract_clauses
from services.comparison_service import compare_clauses
from services.llm_service import ask_qwen
from services.export_service import export_excel
from services.recommendation_service import (
    generate_recommendations
)
from services.pdf_export_service import (
    export_pdf
)

from services.rag_service import (
    build_vector_data,
    search_clauses
)

from vector_db.faiss_store import (
    FaissStore
)
from services.intent_service import (
    detect_intent
)
# ----------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------

st.set_page_config(
    page_title="PolicPolicAnalyst AAnalyst APolicy Analyst AI",
    layout="wide"
)

# ----------------------------------------------------
# CUSTOM CSS
# ----------------------------------------------------

st.markdown("""
<style>

.metric-card {
    background-color: #1C1F26;
    padding: 20px;
    border-radius: 15px;
    text-align: center;
}

.metric-title {
    color: #A0A0A0;
    font-size: 14px;
}

.metric-value {
    color: white;
    font-size: 36px;
    font-weight: bold;
}

.summary-card {
    background-color: #1C1F26;
    padding: 20px;
    border-radius: 15px;
    margin-top: 15px;
}

.floating-chat-container {
    position: fixed;
    bottom: 20px;
    right: 20px;
    width: 400px;
    height: 600px;
    background-color: #1C1F26;
    border-radius: 15px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
    border: 1px solid #2a2a3e;
    display: flex;
    flex-direction: column;
    z-index: 999;
}

.chat-header {
    background-color: #2a5f9e;
    color: white;
    padding: 15px;
    border-radius: 15px 15px 0 0;
    font-weight: bold;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 15px;
    background-color: #1C1F26;
}

.chat-input-area {
    padding: 10px;
    background-color: #1C1F26;
    border-top: 1px solid #2a2a3e;
    border-radius: 0 0 15px 15px;
}

</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# KPI CARD
# ----------------------------------------------------

def metric_card(title, value):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ----------------------------------------------------
# HEADER
# ----------------------------------------------------

st.title("📄 Policy Analyst AI")

st.caption(
    "Policy Comparison + AI Analysis + RAG + Policy Chat"
)

# ----------------------------------------------------
# UPLOAD SECTION
# ----------------------------------------------------

c1, c2 = st.columns(2)

with c1:

    legacy_pdf = st.file_uploader(
        "Upload Legacy Policy",
        type=["pdf"],
        key="legacy"
    )

with c2:

    modern_pdf = st.file_uploader(
        "Upload Modern Policy",
        type=["pdf"],
        key="modern"
    )

# ----------------------------------------------------
# MAIN PROCESSING
# ----------------------------------------------------

if legacy_pdf and modern_pdf:

    with st.spinner("Processing policies..."):

        legacy_pages = extract_pages(
            legacy_pdf
        )

        modern_pages = extract_pages(
            modern_pdf
        )

        legacy_clauses = extract_clauses(
            legacy_pages
        )

        modern_clauses = extract_clauses(
            modern_pages
        )

        comparison = compare_clauses(
            legacy_clauses,
            modern_clauses
        )

        # --------------------------------------------
        # Build RAG Index
        # --------------------------------------------

        legacy_embeddings, legacy_meta = build_vector_data(
            legacy_clauses,
            "Legacy Policy"
        )

        modern_embeddings, modern_meta = build_vector_data(
            modern_clauses,
            "Modern Policy"
        )

        dimension = len(
            legacy_embeddings[0]
        )

        store = FaissStore(
            dimension
        )

        store.add(
            legacy_embeddings,
            legacy_meta
        )

        store.add(
            modern_embeddings,
            modern_meta
        )

    # ----------------------------------------------------
    # SUMMARY COUNTS
    # ----------------------------------------------------

    added = len(
        [x for x in comparison if x["status"] == "Added"]
    )

    removed = len(
        [x for x in comparison if x["status"] == "Removed"]
    )

    modified = len(
        [x for x in comparison if x["status"] == "Modified"]
    )

    unchanged = len(
        [x for x in comparison if x["status"] == "Unchanged"]
    )

    # ----------------------------------------------------
    # RISK
    # ----------------------------------------------------

    if modified > 10:
        risk_level = "HIGH"
    elif modified > 5:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    # ----------------------------------------------------
    # DASHBOARD
    # ----------------------------------------------------

    st.subheader("📊 Executive Dashboard")

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        metric_card("Added", added)

    with m2:
        metric_card("Modified", modified)

    with m3:
        metric_card("Removed", removed)

    with m4:
        metric_card("Risk", risk_level)
            # ----------------------------------------------------
    # CHARTS
    # ----------------------------------------------------

    chart_df = pd.DataFrame(
        {
            "Status": [
                "Added",
                "Modified",
                "Removed",
                "Unchanged"
            ],
            "Count": [
                added,
                modified,
                removed,
                unchanged
            ]
        }
    )

    left, right = st.columns(2)

    with left:

        donut = px.pie(
            chart_df,
            names="Status",
            values="Count",
            hole=0.6,
            title="Policy Change Distribution"
        )

        donut.update_layout(
            height=400
        )

        st.plotly_chart(
            donut,
            use_container_width=True
        )

    with right:

        bar = px.bar(
            chart_df,
            x="Status",
            y="Count",
            title="Policy Change Count"
        )

        bar.update_layout(
            height=400
        )

        st.plotly_chart(
            bar,
            use_container_width=True
        )

    # Categorize clauses by risk level
    risks = {
        "high": modified,
        "medium": added,
        "low": removed + unchanged
    }

    # Calculate overall risk score (0-100)
    total_clauses = risks["high"] + risks["medium"] + risks["low"]
    risk_score = (risks["high"] / total_clauses * 100) if total_clauses > 0 else 0

    risk_chart = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_score,
        title={"text": "Overall Risk Score"},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 33], 'color': "lightgreen"},
                {'range': [33, 67], 'color': "gold"},
                {'range': [67, 100], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))

    risk_chart.update_layout(
        height=400
    )

    st.plotly_chart(
        risk_chart,
        use_container_width=True
    )

    # ----------------------------------------------------
    # REPORTS & ANALYSIS SECTION
    # ----------------------------------------------------

    st.subheader("📊 Reports & Analysis")

    report_tab1, report_tab2 = st.tabs(
        [
            "📄 PDF Report",
            "🧠 AI Summary"
        ]
    )

    # PDF REPORT TAB
    with report_tab1:

        col1, col2 = st.columns([2, 1])

        with col1:

            st.markdown(
                """
                ### Generate PDF Report
                
                Create a comprehensive PDF report with:
                - Policy comparison summary
                - Risk assessment
                - Recommendations
                """
            )

        with col2:

            if st.button(
                "🎯 Generate PDF Report",
                use_container_width=True,
                key="pdf_report_btn"
            ):

                with st.spinner(
                    "Generating PDF report..."
                ):

                    recommendations = (
                        generate_recommendations(
                            comparison
                        )
                    )

                    summary = f"""
Added: {added}

Modified: {modified}

Removed: {removed}

Risk Level: {risk_level}
"""

                    pdf_file = export_pdf(
                        summary=summary,
                        recommendations=recommendations,
                        risks=risks,
                        comparison_stats={
                            "added": added,
                            "modified": modified,
                            "removed": removed,
                            "unchanged": unchanged
                        }
                    )

                    with open(
                        pdf_file,
                        "rb"
                    ) as f:

                        st.download_button(
                            "⬇️ Download PDF Report",
                            f,
                            file_name="policy_report.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )

    # AI SUMMARY TAB
    with report_tab2:

        col1, col2 = st.columns([2, 1])

        with col1:

            st.markdown(
                """
                ### AI Executive Summary
                
                Get AI-powered insights:
                - Executive overview
                - Compliance impact analysis
                - Risk assessment
                - Recommendations
                """
            )

        with col2:

            if st.button(
                "✨ Generate Summary",
                use_container_width=True,
                key="ai_summary_btn"
            ):

                summary_prompt = f"""
You are a senior compliance analyst.

Policy Comparison Summary:

Added Clauses: {added}
Modified Clauses: {modified}
Removed Clauses: {removed}
Unchanged Clauses: {unchanged}

Provide:

1. Executive Summary
2. Compliance Impact
3. Top Risks
4. Business Impact
5. Recommendations

Keep the response concise and professional.
"""

                with st.spinner(
                    "Generating AI summary..."
                ):

                    summary = ask_qwen(
                        summary_prompt
                    )

                st.markdown(
                    f"""
<div class="summary-card">
{summary}
</div>
""",
                    unsafe_allow_html=True
                )

    # ----------------------------------------------------
    # TABS
    # ----------------------------------------------------

    tab1, tab2, tab3 = st.tabs(
        [
            "Legacy Clauses",
            "Modern Clauses",
            "Comparison"
        ]
    )

    # ----------------------------------------------------
    # LEGACY CLAUSES
    # ----------------------------------------------------

    with tab1:

        st.subheader(
            "Legacy Policy Clauses"
        )

        st.dataframe(
            pd.DataFrame(
                legacy_clauses
            ),
            use_container_width=True
        )

    # ----------------------------------------------------
    # MODERN CLAUSES
    # ----------------------------------------------------

    with tab2:

        st.subheader(
            "Modern Policy Clauses"
        )

        st.dataframe(
            pd.DataFrame(
                modern_clauses
            ),
            use_container_width=True
        )

    # ----------------------------------------------------
    # COMPARISON TAB
    # ----------------------------------------------------

    with tab3:

        st.subheader(
            "Policy Comparison"
        )

        comparison_df = pd.DataFrame(
            comparison
        )

        def highlight_status(val):
            """Color rows based on status"""
            if val == "Added":
                return "background-color: #1e5631"
            elif val == "Modified":
                return "background-color: #ff8c00"
            elif val == "Removed":
                return "background-color: #8b0000"
            elif val == "Unchanged":
                return "background-color: #2a2a3e"
            return ""

        styled_df = comparison_df.style.map(
            highlight_status,
            subset=["status"]
        )

        st.dataframe(
            styled_df,
            use_container_width=True
        )
            # FLOATING CHAT BOX
    # ============================================

    if "policy_messages" not in st.session_state:
        st.session_state.policy_messages = [
            {
                "role": "assistant",
                "content": "👋 Welcome to Policy AI Assistant\n\nI use Retrieval-Augmented Generation (RAG).\n\nTry asking:\n• What changed in password policy?\n• Summarize security-related changes\n• What compliance risks exist?"
            }
        ]

    # Create floating chat in sidebar for better compatibility
    with st.sidebar:
        st.markdown("### 🤖 Policy AI Assistant")
        
        # Chat messages display
        messages_placeholder = st.container()
        
        with messages_placeholder:
            for message in st.session_state.policy_messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
        
        # Chat input
        user_question = st.chat_input(
            "Ask about policies...",
            key="floating_chat_input"
        )

        if user_question:
            st.session_state.policy_messages.append(
                {
                    "role": "user",
                    "content": user_question
                }
            )

            with st.chat_message("user"):
                st.markdown(user_question)

            intent = detect_intent(
                user_question
            )

            if intent in [
                "greeting",
                "general"
            ]:

                answer = ask_qwen(
                    user_question
                )

                with st.chat_message("assistant"):
                    st.markdown(answer)

                st.session_state.policy_messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

            else:

                results = search_clauses(
                    store,
                    user_question
                )

                context = ""
                for item in results:
                    context += f"""
Policy: {item['policy']}
Page: {item['page']}

Clause:
{item['text']}

---
"""

                qwen_prompt = f"""
You are an expert regulatory analyst.

Answer ONLY using the supplied policy context.

Policy Context:

{context}

User Question:

{user_question}

Instructions:

1. Answer clearly.
2. Explain business impact.
3. Explain compliance impact.
4. Provide recommendations if relevant.
5. Do not invent information.
"""

                with st.chat_message("assistant"):
                    with st.spinner("Searching policies..."):
                        answer = ask_qwen(
                            qwen_prompt
                        )
                        st.markdown(answer)

                st.session_state.policy_messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

                source_text = "📚 Sources\n\n"
                already_added = set()

                for item in results:
                    key = (
                        item["policy"],
                        item["page"]
                    )

                    if key not in already_added:
                        already_added.add(key)
                        source_text += (
                            f"- {item['policy']} "
                            f"(Page {item['page']})\n"
                        )

                st.session_state.policy_messages.append(
                    {
                        "role": "assistant",
                        "content": source_text
                    }
                )

            st.rerun()

        if st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat_btn"):
            st.session_state.policy_messages = []
            st.rerun()

else:

    st.info(
        """
Upload both Legacy and Modern
Policy PDFs to begin analysis.

Features:

✅ Policy Comparison

✅ Executive Dashboard

✅ AI Executive Summary

✅ RAG Search

✅ Policy Chat

✅ Page Citations
"""
    )