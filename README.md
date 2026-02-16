# Agentic Spend Intelligence System (Vertex AI + Gemini)

An agentic AI system built on Google Cloud Vertex AI that analyzes enterprise spend data and produces explainable, action-oriented insights using a strict plan → execute → explain architecture.
This project demonstrates how LLMs can be safely orchestrated with deterministic analytics to support procurement and finance decision-making at scale.

# Key Capabilities

    -Agentic reasoning using Gemini 2.5 Flash

    -Intent-aware tool orchestration (trend, anomaly, breakdown)

    -Deterministic execution using BigQuery

    -Explainable recommendations (rule-based)

    -Responsible AI design (no hallucinated data)

    -Cost-efficient, serverless-friendly architecture


# Query Architecture

    User Question
        ↓
    Planner (Gemini on Vertex AI)
        ↓
    Execution Layer (Python Tools)
    ├── BigQuery Spend Queries
    ├── Trend Analysis
    ├── Anomaly Detection
    └── Recommendation Engine
        ↓
    Explanation (Gemini – read-only)
        ↓
    Structured JSON Output

# Dataset Overview
    This project uses a synthetic enterprise spend dataset designed to simulate realistic procurement and finance scenarios while remaining cost-efficient and safe for development.

    coupa_spend.transactions

    | Column   | Type    | Description                                   |
    | -------- | ------- | --------------------------------------------- |
    | date     | DATE    | Transaction date                              |
    | category | STRING  | Spend category (e.g., marketing, engineering) |
    | vendor   | STRING  | Vendor name                                   |
    | amount   | FLOAT64 | Transaction amount                            |


# Dataset Design Rationale

    The dataset is intentionally structured to demonstrate diverse spend patterns across categories.

    ## Marketing Spend

        -High vendor concentration

        -Strong upward trend

        -Designed to trigger:
            -Trend analysis
            -Vendor dominance detection
            -Risk-oriented recommendations

    ## Engineering Spend

        -More evenly distributed vendor spend

        -Moderate growth

        -Designed to demonstrate:
            -Stable trends
            -Absence of anomalies
            -Lower governance risk

    This contrast ensures the agent’s behavior is data-driven, not hard-coded.

# Core Assumptions

1. Time Granularity

    -Transactions are aggregated at category and vendor level.
    -Trend analysis currently uses simplified time windows and can be extended to monthly or quarterly aggregations.

2. Anomaly Detection

    -Z-score–based anomaly detection is used for explainability and auditability.
    -Thresholds are configurable and intentionally conservative.

3. Recommendations

    -All recommendations are rule-based, not LLM-generated.
    -The LLM is used only for explanation and summarization.

4. LLM Safety

    -The language model never executes tools or accesses raw data.
    -All numerical analysis is deterministic and auditable.


# Agent Execution Flow

The agent follows a strict ReAct-style lifecycle:

1. Plan - Gemini determines whether data is required and what type of analysis to run.

2. Execute - Python tools query BigQuery and perform analytics deterministically.

3. Explain - Gemini explains observed results and generates business recommendations.

This separation ensures safety, reliability, and explainability.