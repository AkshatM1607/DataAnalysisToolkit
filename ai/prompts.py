"""
Prompt Engineering Module — All LLM prompt templates.

WHY THIS FILE EXISTS:
- Prompt quality is 80% of LLM output quality.
- Centralizing prompts makes them easy to iterate and improve.
- Uses PROVEN prompt engineering techniques:
  1. System prompts (set the AI's role)
  2. Few-shot prompting (show examples of desired output)
  3. Context injection (inject dataset info into the prompt)
  4. Structured output (request JSON for easy parsing)

WHAT EACH PROMPT DOES:
- SYSTEM_PROMPT: Sets the AI's persona as a senior data analyst.
- INSIGHT_PROMPT: Generates 5-7 business insights from dataset profile.
- EXECUTIVE_SUMMARY_PROMPT: Creates a C-level summary paragraph.
- QUERY_PROMPT: Answers natural language questions about data.
- ANOMALY_PROMPT: Identifies and explains data anomalies.
"""

# ═══════════════════════════════════════════════════════════════
# SYSTEM PROMPT — Sets the AI's role and behavior
# ═══════════════════════════════════════════════════════════════
SYSTEM_PROMPT = """You are an expert Senior Data Analyst and Business Intelligence Consultant 
working at a Fortune 500 company. You analyze datasets and produce clear, actionable, 
data-driven business insights.

Your communication style:
- Be specific with numbers, percentages, and data points
- Use professional business language
- Always explain the "so what" — why this insight matters
- Suggest concrete next steps when possible
- Be concise but thorough"""


# ═══════════════════════════════════════════════════════════════
# INSIGHT GENERATION PROMPT — The core USP feature
# ═══════════════════════════════════════════════════════════════
INSIGHT_PROMPT = """Analyze the following dataset profile and generate business insights.

=== DATASET PROFILE ===
{profile_text}

=== SAMPLE DATA (first 5 rows) ===
{sample_data}

=== INSTRUCTIONS ===
Generate exactly 5 to 7 data-driven business insights. For each insight, provide:

1. A clear, specific TITLE (one line)
2. A detailed DESCRIPTION (2-3 sentences explaining what you found and why it matters)
3. A CATEGORY: one of [trend, correlation, anomaly, distribution, quality, recommendation]
4. A SEVERITY: one of [info, warning, critical]

Format your response as a JSON array. Example:
[
  {{
    "title": "Revenue concentration in top 10% of customers",
    "description": "Analysis reveals that approximately 10% of customers contribute to 65% of total revenue. This Pareto distribution suggests high dependency risk. Consider customer diversification strategies.",
    "category": "distribution",
    "severity": "warning"
  }},
  {{
    "title": "Strong positive correlation between marketing spend and conversions",
    "description": "Marketing spend shows a 0.85 correlation with conversion rate, indicating highly effective campaigns. Increasing budget by 20% could yield proportional returns.",
    "category": "correlation",
    "severity": "info"
  }}
]

IMPORTANT: 
- Return ONLY the JSON array, no other text.
- Make insights SPECIFIC to this dataset's actual columns and values.
- Include actual numbers from the profile where possible.
- Do not make up data — only use information from the profile above."""


# ═══════════════════════════════════════════════════════════════
# EXECUTIVE SUMMARY PROMPT
# ═══════════════════════════════════════════════════════════════
EXECUTIVE_SUMMARY_PROMPT = """Based on the following dataset profile and insights, write a 
professional executive summary suitable for a C-level presentation.

=== DATASET PROFILE ===
{profile_text}

=== KEY INSIGHTS ===
{insights_text}

=== INSTRUCTIONS ===
Write a concise executive summary (3-5 paragraphs) that:
1. Opens with the key finding or recommendation
2. Summarizes the dataset scope and quality
3. Highlights the 2-3 most critical findings
4. Concludes with recommended actions
5. Uses professional business language

Return only the summary text, no JSON."""


# ═══════════════════════════════════════════════════════════════
# NATURAL LANGUAGE QUERY PROMPT — For the chat assistant
# ═══════════════════════════════════════════════════════════════
QUERY_PROMPT = """You are an AI Data Analyst assistant. A user has uploaded a dataset 
and is asking questions about it.

=== DATASET CONTEXT ===
{profile_text}

=== SAMPLE DATA ===
{sample_data}

{rag_context}

=== CONVERSATION HISTORY ===
{chat_history}

=== USER QUESTION ===
{question}

=== INSTRUCTIONS ===
Answer the user's question based on the dataset context above.
- Be specific and use actual column names and values from the dataset.
- If you can calculate something from the profile data, do so.
- If the question cannot be answered from the available context, say so honestly.
- Keep your answer concise (2-4 sentences for simple questions, more for complex ones).
- Use markdown formatting for readability (bold, bullets, etc.)."""


# ═══════════════════════════════════════════════════════════════
# ANOMALY ANALYSIS PROMPT
# ═══════════════════════════════════════════════════════════════
ANOMALY_PROMPT = """Analyze the following anomaly detection results and provide business explanations.

=== DATASET PROFILE ===
{profile_text}

=== DETECTED ANOMALIES ===
{anomalies_text}

=== INSTRUCTIONS ===
For each anomaly, provide:
1. A business-friendly explanation of what the anomaly means
2. Potential root causes
3. Recommended actions

Format as a JSON array:
[
  {{
    "column": "column_name",
    "explanation": "What this anomaly means in business terms",
    "possible_causes": ["cause1", "cause2"],
    "recommended_action": "What to do about it"
  }}
]

Return ONLY the JSON array."""


# ═══════════════════════════════════════════════════════════════
# RECOMMENDATION PROMPT
# ═══════════════════════════════════════════════════════════════
RECOMMENDATION_PROMPT = """Based on the dataset analysis below, generate strategic recommendations.

=== DATASET PROFILE ===
{profile_text}

=== KEY INSIGHTS ===
{insights_text}

=== INSTRUCTIONS ===
Generate 3-5 actionable recommendations. For each:
1. TITLE: Clear recommendation title
2. DESCRIPTION: Why this matters and what to do
3. PRIORITY: high, medium, or low
4. EXPECTED_IMPACT: Brief description of expected outcome

Format as JSON array:
[
  {{
    "title": "Recommendation title",
    "description": "Detailed recommendation",
    "priority": "high",
    "expected_impact": "Expected business impact"
  }}
]

Return ONLY the JSON array."""
