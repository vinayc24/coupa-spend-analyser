from fastapi import FastAPI
from app.agent import run_agent

app = FastAPI(title="Agentic Spend Intelligence API")

@app.post("/ask")
def ask_agent(payload: dict):
    question = payload.get("question")
    if not question:
        return {"error": "Question is required"}

    response = run_agent(question)
    return response
