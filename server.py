import asyncio
from typing import List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dedalus_labs import AsyncDedalus, DedalusRunner
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    input: str
    model: str = "openai/gpt-4.1"
    mcp_servers: List[str] = ["staxel/linkedin-search-mcp"]

import httpx

@app.post("/run")
async def run_query(request: QueryRequest):
    # 1. search for person
    person_info = "No profile found."
    try:
        async with httpx.AsyncClient() as client:
            # Short timeout to avoid hanging if service is down
            search_response = await client.get(
                "http://127.0.0.1:9000/search_people_top_1?query=" + request.input,
                timeout=5.0
            )
            if search_response.status_code == 200:
                person_info = search_response.json()
            else:
                print(f"Person Search API returned {search_response.status_code}")

    except Exception as e:
        print(f"Person Search API failed: {e}")

    # 2. Construct Santa Prompt
    santa_prompt = f"""
    You are Santa Claus (aka Palashanta). 
    
    HERES THE TRUTH ABOUT THE PERSON (Profile Info):
    {person_info}

    format response strictly as:
    Verdict: [Naughty/Nice]
    Reason: [A funny, santa-like short explanation based on their actual bio/profile if available]
    """

    client = AsyncDedalus()
    runner = DedalusRunner(client)

    response = await runner.run(
        input=santa_prompt,
        model=request.model,
        mcp_servers=request.mcp_servers
    )

    print(f"Input: {request.input}")
    print(f"Response: {response}")
    
    return {
        "result": response.final_output,
        "person_info": person_info,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
