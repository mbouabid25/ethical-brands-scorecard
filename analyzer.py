"""
LLM-powered analysis and deterministic scoring for supplier risk.

This module enforces structured outputs via Pydantic and keeps all math in Python.
"""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime
from typing import List, Literal, Optional

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from search_tools import SearchResult


load_dotenv()


class RiskEvent(BaseModel):
    summary: str = Field(..., description="One sentence summary of the specific incident.")
    date: str = Field(..., description="Date of the incident (YYYY-MM-DD) or 'Unknown'.")
    category: Literal["Labor", "Environment", "Governance"]
    severity_level: int = Field(..., ge=1, le=5, description="1=Negligible, 5=Critical")
    source_url: str
    rationale: str = Field(..., description="Why was this severity level chosen?")


class SupplierAnalysis(BaseModel):
    company_name: str
    risk_events: List[RiskEvent]
    total_risk_score: float = 0.0
    executive_summary: str = ""


def _get_llm() -> ChatOpenAI:
    return ChatOpenAI(model="gpt-4o", temperature=0)


def _format_snippets(results: List[SearchResult]) -> str:
    blocks = []
    for idx, result in enumerate(results, start=1):
        snippet = result.snippet.strip().replace("\n", " ")
        blocks.append(f"{idx}. URL: {result.url}\nSnippet: {snippet}")
    return "\n\n".join(blocks)


SYSTEM_MESSAGE = """You are an assistant that extracts ESG and labor risk events for a company.
Follow the exact schema for SupplierAnalysis and RiskEvent.

Severity scale (must use these integers):
5 (Critical): Forced labor, child labor, loss of life, massive irreversible environmental damage, criminal sanctions.
4 (High): Systemic union busting, toxic dumping, repeated safety violations, bribery charges.
3 (Medium): Wage theft disputes, excessive overtime violations, regulatory fines (>$100k), moderate pollution.
2 (Low): Minor safety infractions, administrative non-compliance, lack of transparency.
1 (Negligible): Customer complaints unrelated to ethics, minor operational delays.

Rules:
- Use only the provided search snippets. Do not guess or fabricate events.
- If no clear risk events are present, return an empty list.
- Dates must be YYYY-MM-DD when available, otherwise use 'Unknown'.
- Do not calculate totals; Python will handle scoring.
- Keep rationales concise but specific.
"""


def analyze_search_results(
    results: List[SearchResult], company_name: str, llm: Optional[ChatOpenAI] = None
) -> SupplierAnalysis:
    """Send search snippets to the LLM and receive structured risk events."""
    if not results:
        return SupplierAnalysis(
            company_name=company_name,
            risk_events=[],
            total_risk_score=0.0,
            executive_summary="No risk events identified from the provided search results.",
        )

    model = (llm or _get_llm()).with_structured_output(SupplierAnalysis)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_MESSAGE),
            (
                "human",
                "Company: {company_name}\n\nSearch snippets:\n{snippets}\n\nExtract valid risk events.",
            ),
        ]
    )

    messages = prompt.format_messages(
        company_name=company_name,
        snippets=_format_snippets(results),
    )
    analysis: SupplierAnalysis = model.invoke(messages)
    # Ensure defaults are set even if the model omits them.
    analysis.total_risk_score = analysis.total_risk_score or 0.0
    analysis.executive_summary = analysis.executive_summary or ""
    return analysis


def parse_event_date(date_str: str) -> Optional[date]:
    """Parse a YYYY-MM-DD date string, returning None for unknown or invalid values."""
    if not date_str or date_str.lower() == "unknown":
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return None


def _recency_multiplier(event_date: Optional[date], today: date) -> float:
    if event_date is None:
        return 0.5  # Unknown dates carry moderate weight.

    delta_days = (today - event_date).days
    if delta_days <= 0:
        return 1.0
    if delta_days <= 183:
        return 1.0
    if delta_days <= 365:
        return 0.8
    if delta_days <= 730:
        return 0.5
    return 0.2


def _build_summary(events: List[RiskEvent], total_score: float) -> str:
    if not events:
        return "No risk events identified."

    counts = Counter(event.severity_level for event in events)
    highest = max(events, key=lambda e: e.severity_level)
    pieces = [
        f"Total score {total_score:.1f} driven by {len(events)} event(s).",
        f"Highest severity: {highest.severity_level} ({highest.category}) — {highest.summary}",
    ]

    # Mention distribution when useful.
    breakdown = ", ".join(f"S{sev}: {counts[sev]}" for sev in sorted(counts.keys(), reverse=True))
    if breakdown:
        pieces.append(f"Severity mix: {breakdown}.")
    return " ".join(pieces)


def calculate_risk_score(analysis: SupplierAnalysis) -> SupplierAnalysis:
    """Apply recency decay and normalization to compute the total risk score."""
    today = date.today()
    total_impact = 0.0

    for event in analysis.risk_events:
        multiplier = _recency_multiplier(parse_event_date(event.date), today)
        total_impact += event.severity_level * multiplier

    normalized_score = min(100.0, (total_impact / 15.0) * 100.0)
    score = round(normalized_score, 2)
    analysis.total_risk_score = score
    analysis.executive_summary = _build_summary(analysis.risk_events, score)
    return analysis
