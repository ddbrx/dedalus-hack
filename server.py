import asyncio
from typing import List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dedalus_labs import AsyncDedalus, DedalusRunner
from dotenv import load_dotenv
import logging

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

@app.post("/run")
async def run_query(request: QueryRequest):
    client = AsyncDedalus()
    runner = DedalusRunner(client)

    response = await runner.run(
        input=request.input,
        model=request.model,
        mcp_servers=request.mcp_servers
    )

    logging.info(f"Input: {request.input}")  
    logging.info(f"Response: {response}")  
    
    return {"result": response.final_output}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
