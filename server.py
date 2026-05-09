from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from agent import AssessmentAgent
import os

app = FastAPI(title="SHL Assessment Recommender API")

# Initialize the agent (using a default model, api key should ideally be in env vars or passed)
# If the grading system doesn't pass an API key, we must use an environment variable.
API_KEY = os.environ.get("GEMINI_API_KEY", "")
try:
    # Use gemini-1.5-flash as default for the API
    agent = AssessmentAgent(api_key=API_KEY if API_KEY else None, model_name="gemini-1.5-flash")
except Exception as e:
    agent = None

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    retrieved_assessments: list

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "API is up and running."}

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    if not agent:
        raise HTTPException(status_code=500, detail="Agent not initialized properly. Check API Key.")
    
    try:
        response, docs = agent.generate_response(request.message)
        return ChatResponse(response=response, retrieved_assessments=docs)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Run using: uvicorn server:app --host 0.0.0.0 --port 8000
