import sys
from datetime import date
from typing import List

import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

from analyzer import SupplierAnalysis, analyze_search_results, calculate_risk_score, parse_event_date
from search_tools import SearchAgent, SearchResult


load_dotenv()
st.set_page_config(page_title="Ethical AI Risk Scorecard", layout="wide")


def _risk_color(score: float) -> str:
    if score <= 20:
        return "#2ecc71"
    if score <= 50:
        return "#f1c40f"
    return "#e74c3c"


def _gauge(score: float) -> go.Figure:
    color = _risk_color(score)
    return go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": " / 100"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 20], "color": "#d5f5e3"},
                    {"range": [20, 50], "color": "#fcf3cf"},
                    {"range": [50, 100], "color": "#f9d6d5"},
                ],
                "threshold": {
                    "line": {"color": color, "width": 4},
                    "thickness": 0.75,
                    "value": score,
                },
            },
        )
    )


def _sort_events(events) -> List:
    return sorted(
        events,
        key=lambda e: parse_event_date(e.date) or date.min,
        reverse=True,
    )


def _render_results(analysis: SupplierAnalysis, search_results: List[SearchResult]) -> None:
    left, right = st.columns([2, 3])
    with left:
        st.markdown("### Total Risk Score")
        st.plotly_chart(_gauge(analysis.total_risk_score), use_container_width=True)
        st.markdown(f"**Executive summary:** {analysis.executive_summary}")
        st.caption(f"Events analyzed: {len(analysis.risk_events)} | Search results used: {len(search_results)}")

    with right:
        st.markdown("### Risk Events")
        if not analysis.risk_events:
            st.info("No risk events identified from the current search results.")
            return

        for event in _sort_events(analysis.risk_events):
            header = f"{event.date or 'Unknown date'} • {event.category} • Severity {event.severity_level}"
            with st.expander(header, expanded=False):
                st.write(event.summary)
                st.write(f"Rationale: {event.rationale}")
                st.markdown(f"[Source]({event.source_url})")


def main() -> None:
    st.title("Ethical AI Risk Scorecard")
    st.write(
        "Investigate environmental, labor, and governance risks using public data. "
    )

    company_name = st.text_input("Company Name", placeholder="e.g., Patagonia")
    run_audit = st.button("Run Ethical Audit")

    if run_audit:
        if not company_name.strip():
            st.warning("Please enter a company name.")
            return

        agent = SearchAgent()
        try:
            with st.spinner("Searching for recent risk signals..."):
                results = agent.search(company_name)
        except Exception as exc:  # pragma: no cover - UI feedback
            st.error(f"Search failed: {exc}")
            return

        if not results:
            st.info("No search results found. Try a different query or check API keys.")
            analysis = SupplierAnalysis(company_name=company_name, risk_events=[])
            analysis = calculate_risk_score(analysis)
            _render_results(analysis, results)
            return

        with st.spinner("Analyzing findings..."):
            try:
                analysis = analyze_search_results(results, company_name)
                analysis = calculate_risk_score(analysis)
            except Exception as exc:  # pragma: no cover - UI feedback
                st.error(f"Analysis failed: {exc}")
                return

        _render_results(analysis, results)


if __name__ == "__main__":
    sys.exit(main())
