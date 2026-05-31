"""
Insight Generator Module — The CORE USP of the platform.

WHY THIS FILE EXISTS:
- This is the main pipeline that takes raw data and produces AI insights.
- It connects the data profiler → prompt templates → LLM → parsed results.
- This is what makes the project "AI-powered" and resume-worthy.

HOW THE PIPELINE WORKS:
1. Data Profiler creates a profile dict (stats, correlations, anomalies).
2. Profile is converted to readable text.
3. Text is injected into a prompt template.
4. Prompt is sent to the LLM (Gemini or Ollama).
5. LLM returns a JSON array of insights.
6. We parse and validate the JSON.
7. Return structured Insight objects for the UI to display.
"""

import json
import logging
from dataclasses import dataclass, field
from typing import List, Optional

import pandas as pd

from ai.llm_provider import get_llm_provider, LLMProvider
from ai.prompts import (
    SYSTEM_PROMPT,
    INSIGHT_PROMPT,
    EXECUTIVE_SUMMARY_PROMPT,
    ANOMALY_PROMPT,
    RECOMMENDATION_PROMPT,
)
from core.data_profiler import generate_profile, get_profile_summary_text, detect_anomalies
from utils.helpers import truncate_df_for_prompt

logger = logging.getLogger(__name__)


@dataclass
class Insight:
    """Represents a single AI-generated insight."""
    title: str
    description: str
    category: str = "info"       # trend, correlation, anomaly, distribution, quality, recommendation
    severity: str = "info"       # info, warning, critical


@dataclass
class InsightReport:
    """Complete insight report for a dataset."""
    insights: List[Insight] = field(default_factory=list)
    executive_summary: str = ""
    recommendations: list = field(default_factory=list)
    quality_score: float = 0.0
    anomalies: list = field(default_factory=list)


def generate_insights(
    df: pd.DataFrame,
    profile: dict = None,
    llm: LLMProvider = None,
) -> List[Insight]:
    """
    Generate AI-powered business insights from a dataset.

    This is the MAIN FUNCTION that produces the USP feature.

    Args:
        df: The uploaded DataFrame.
        profile: Pre-computed profile dict (optional, will compute if None).
        llm: LLM provider instance (optional, will create if None).

    Returns:
        List of Insight objects with title, description, category, severity.
    """
    # Step 1: Generate profile if not provided
    if profile is None:
        profile = generate_profile(df)

    # Step 2: Convert profile to text for the LLM
    profile_text = get_profile_summary_text(profile)
    sample_data = truncate_df_for_prompt(df, max_rows=5)

    # Step 3: Build the prompt
    prompt = INSIGHT_PROMPT.format(
        profile_text=profile_text,
        sample_data=sample_data,
    )

    # Step 4: Call the LLM
    if llm is None:
        llm = get_llm_provider()

    raw_response = llm.generate(prompt, system_prompt=SYSTEM_PROMPT)

    # Step 5: Parse the JSON response
    insights = _parse_insights_json(raw_response)

    return insights


def generate_executive_summary(
    df: pd.DataFrame,
    insights: List[Insight],
    profile: dict = None,
    llm: LLMProvider = None,
) -> str:
    """Generate a C-level executive summary from insights."""
    if profile is None:
        profile = generate_profile(df)

    profile_text = get_profile_summary_text(profile)
    insights_text = "\n".join(
        f"- [{i.category.upper()}] {i.title}: {i.description}"
        for i in insights
    )

    prompt = EXECUTIVE_SUMMARY_PROMPT.format(
        profile_text=profile_text,
        insights_text=insights_text,
    )

    if llm is None:
        llm = get_llm_provider()

    return llm.generate(prompt, system_prompt=SYSTEM_PROMPT)


def generate_anomaly_explanations(
    df: pd.DataFrame,
    profile: dict = None,
    llm: LLMProvider = None,
) -> list:
    """Generate business explanations for detected anomalies."""
    anomalies = detect_anomalies(df)
    if not anomalies:
        return []

    if profile is None:
        profile = generate_profile(df)

    profile_text = get_profile_summary_text(profile)
    anomalies_text = json.dumps(anomalies, indent=2)

    prompt = ANOMALY_PROMPT.format(
        profile_text=profile_text,
        anomalies_text=anomalies_text,
    )

    if llm is None:
        llm = get_llm_provider()

    raw_response = llm.generate(prompt, system_prompt=SYSTEM_PROMPT)
    return _parse_json_response(raw_response)


def generate_recommendations(
    df: pd.DataFrame,
    insights: List[Insight],
    profile: dict = None,
    llm: LLMProvider = None,
) -> list:
    """Generate strategic recommendations based on insights."""
    if profile is None:
        profile = generate_profile(df)

    profile_text = get_profile_summary_text(profile)
    insights_text = "\n".join(f"- {i.title}: {i.description}" for i in insights)

    prompt = RECOMMENDATION_PROMPT.format(
        profile_text=profile_text,
        insights_text=insights_text,
    )

    if llm is None:
        llm = get_llm_provider()

    raw_response = llm.generate(prompt, system_prompt=SYSTEM_PROMPT)
    return _parse_json_response(raw_response)


def generate_full_report(
    df: pd.DataFrame,
    llm: LLMProvider = None,
) -> InsightReport:
    """Generate a complete insight report with all analyses."""
    profile = generate_profile(df)

    if llm is None:
        llm = get_llm_provider()

    report = InsightReport()
    report.quality_score = profile["quality_score"]
    report.anomalies = detect_anomalies(df)

    # Generate insights
    report.insights = generate_insights(df, profile=profile, llm=llm)

    # Generate executive summary
    if report.insights:
        report.executive_summary = generate_executive_summary(
            df, report.insights, profile=profile, llm=llm
        )

    return report


# ═══════════════════════════════════════════════════════════════
# Helper: Parse LLM JSON responses
# ═══════════════════════════════════════════════════════════════

def _parse_insights_json(raw: str) -> List[Insight]:
    """
    Parse LLM response into Insight objects.

    WHY IS THIS COMPLEX?
    - LLMs sometimes return JSON wrapped in markdown (```json ... ```).
    - Sometimes they add extra text before/after the JSON.
    - We need to handle all these cases gracefully.
    """
    parsed = _parse_json_response(raw)

    insights = []
    for item in parsed:
        if isinstance(item, dict) and "title" in item:
            insights.append(Insight(
                title=item.get("title", "Untitled Insight"),
                description=item.get("description", ""),
                category=item.get("category", "info"),
                severity=item.get("severity", "info"),
            ))

    # Fallback: if parsing failed, create a single insight from raw text
    if not insights and raw.strip():
        insights.append(Insight(
            title="AI Analysis Summary",
            description=raw.strip()[:500],
            category="info",
            severity="info",
        ))

    return insights


def _parse_json_response(raw: str) -> list:
    """Extract and parse JSON from an LLM response string."""
    # Remove markdown code fences if present
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first and last lines (```json and ```)
        lines = [l for l in lines if not l.strip().startswith("```")]
        text = "\n".join(lines)

    # Try to find JSON array in the text
    start = text.find("[")
    end = text.rfind("]")

    if start != -1 and end != -1 and end > start:
        json_str = text[start:end + 1]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass

    # Try parsing the whole text as JSON
    try:
        result = json.loads(text)
        return result if isinstance(result, list) else [result]
    except json.JSONDecodeError:
        logger.warning("Could not parse LLM response as JSON")
        return []
