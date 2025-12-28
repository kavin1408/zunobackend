from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import httpx
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# CORS configuration
FRONTEND_URL = os.getenv("FRONTEND_URL", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL] if FRONTEND_URL != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# OpenRouter configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[dict]] = []

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/daily-plan")
async def get_daily_plan(request: Request):
    # Auth header verification (token is passed from frontend)
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    
    # In a real app, you'd verify the JWT with Supabase
    # For now, we'll delegate to Supabase client if needed or just return success
    # if the token is present.
    
    # This endpoint can act as a trigger for generating/fetching the plan
    # The frontend currently handles some logic via direct Supabase calls, 
    # but we can centralize AI-heavy logic here.
    return {"message": "Daily plan endpoint ready"}

@app.post("/chat")
async def chat(request: ChatRequest, req: Request):
    auth_header = req.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing Authorization header")

    if not OPENROUTER_API_KEY:
        raise HTTPException(status_code=500, detail="OPENROUTER_API_KEY not configured")

    system_prompt = (
        "You are Zuno, an elite AI student mentor and curriculum designer. "
        "Your goal is to be strict but supportive, enforcing daily study habits. "
        "You are concise, outcome-oriented, and encouraging."
    )

    messages = [{"role": "system", "content": system_prompt}]
    for h in request.history:
        messages.append(h)
    messages.append({"role": "user", "content": request.message})

    async with httpx.AsyncClient() as client:
        response = await client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "meta-llama/llama-3.1-70b-instruct",
                "messages": messages,
            },
            timeout=30.0
        )

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    result = response.json()
    return {"reply": result["choices"][0]["message"]["content"]}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
