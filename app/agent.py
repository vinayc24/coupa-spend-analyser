from google.cloud import aiplatform
from vertexai.generative_models import GenerativeModel
import json

from app.tools.bigquery import query_spend_data
from app.tools.trends import summarize_spend, compute_trend
from app.tools.anomalies import detect_vendor_anomalies
from app.tools.recommendations import generate_recommendations


# -----------------------------
# Vertex AI Initialization
# -----------------------------
PROJECT_ID = "coupa-spend-ai"
LOCATION = "us-central1"

aiplatform.init(
    project=PROJECT_ID,
    location=LOCATION
)

model = GenerativeModel("gemini-2.5-flash")


# -----------------------------
# System Prompt (PLANNING)
# -----------------------------
SYSTEM_PROMPT = """
You are an enterprise spend intelligence agent.

Your job is to decide WHAT analysis is needed.
You do NOT execute tools yourself.

Rules:
- Reason step-by-step internally.
- If data is required, output a JSON plan.
- Do NOT invent tools or data.
- Do NOT fabricate numbers.

Output ONLY valid JSON in this format:

{
  "needs_data": true | false,
  "category": "...",
  "analysis_type": "trend | anomaly | breakdown",
  "time_range": "..."
}

Do not include markdown, comments, or explanations.
"""


# -----------------------------
# Explanation Prompt
# -----------------------------
EXPLANATION_PROMPT = """
You are an enterprise spend analyst.

You are given factual analysis results.
Do NOT invent or assume data.
Output ONLY valid JSON.
Do NOT include markdown or extra text.

Return EXACTLY this schema:

{
  "analysis_summary": "string (1 sentence)",
  "key_findings": ["string", "string"],
  "recommendations": ["string", "string"],
  "confidence": "high | medium | low"
}
"""


# -----------------------------
# Trace Helpers
# -----------------------------
def new_trace():
    return {"steps": []}


def trace_step(trace, step_type, name, details=None):
    trace["steps"].append({
        "type": step_type,   # PLAN | TOOL | EXPLAIN
        "name": name,
        "details": details
    })


# -----------------------------
# Utility Helpers
# -----------------------------
def normalize_category(category: str) -> str:
    return category.lower().replace(" spend", "").strip()


def safe_parse_json(text: str):
    if not text:
        return None

    text = text.strip()

    if "```" in text:
        parts = text.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("{") and part.endswith("}"):
                text = part
                break

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return None

    candidate = text[start:end + 1]

    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        return None


# -----------------------------
# Main Agent Entry Point
# -----------------------------
def run_agent(question: str):

    trace = new_trace()

    # -------- PLANNING --------
    planning_prompt = f"""
{SYSTEM_PROMPT}

User question:
{question}
"""

    planning_response = model.generate_content(planning_prompt)
    plan = safe_parse_json(planning_response.text)

    if not plan or not plan.get("needs_data"):
        return {
            "analysis_summary": "No data analysis required",
            "confidence": "low"
        }

    trace_step(trace, "PLAN", "analysis_planning", plan)

    analysis_type = plan["analysis_type"]
    category = normalize_category(plan["category"])

    # -------- EXECUTION --------
    spend_rows = query_spend_data(category)

    trace_step(
        trace,
        "TOOL",
        "BigQuery.query_spend_data",
        {"category": category, "rows_returned": len(spend_rows)}
    )

    analysis_payload = {
        "summary": summarize_spend(spend_rows)
    }

    # ---- CONDITIONAL TOOL EXECUTION ----

    if analysis_type in ["trend", "breakdown"]:
        trend_result = compute_trend([
            {"date": "start", "total_spend": analysis_payload["summary"]["total_spend"] * 0.8},
            {"date": "end", "total_spend": analysis_payload["summary"]["total_spend"]}
        ])
        analysis_payload["trend"] = trend_result

        trace_step(trace, "TOOL", "Trends.compute_trend", trend_result)

    if analysis_type in ["anomaly", "breakdown"]:
        anomalies = detect_vendor_anomalies(spend_rows)
        analysis_payload["anomalies"] = anomalies

        trace_step(trace, "TOOL", "Anomalies.detect_vendor_anomalies", anomalies)

    recommendations = generate_recommendations(
        trend=analysis_payload.get("trend", {}).get("trend"),
        anomalies=analysis_payload.get("anomalies", []),
        top_vendor=analysis_payload["summary"]["top_vendor"]
    )

    analysis_payload["recommendations"] = recommendations

    trace_step(trace, "TOOL", "Recommendations.generate", recommendations)

    # -------- EXPLANATION --------
    explanation_input = f"""
{EXPLANATION_PROMPT}

User question:
{question}

Observed analysis:
{json.dumps(analysis_payload, indent=2)}
"""

    explanation_response = model.generate_content(
        explanation_input,
        generation_config={
            "temperature": 0.0,
            "max_output_tokens": 1024
        }
    )

    raw = explanation_response.text

    if raw.count("{") > raw.count("}"):
        return {
            "analysis_summary": "Model response truncated",
            "raw_output": raw,
            "execution_trace": trace,
            "confidence": "low"
        }

    final_answer = safe_parse_json(raw)

    if final_answer:
        trace_step(
            trace,
            "EXPLAIN",
            "Gemini.explain_results",
            {"confidence": final_answer.get("confidence")}
        )
        return {
        "result": final_answer,
        "execution_trace": trace
        }


    return {
        "analysis_summary": "Explanation failed",
        "raw_output": raw,
        "execution_trace": trace,
        "confidence": "low"
    }
