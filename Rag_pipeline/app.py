from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from api.lookup_routes import router as lookups_router
from knowledge_base import retriever, rag_model, query_rag

app = FastAPI(title="Dyosai Assessment")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

app.include_router(lookups_router, prefix="/api/lookups")

@app.post("/knowledge_base")
async def answer_query(request: QueryRequest):
    result = query_rag(retriever, rag_model, request.query)

    if result["status"] == "AMBIGUOUS":
        return {"route": "ambiguous", "response": result["response"]}
    elif result["status"] == "UNSUPPORTED":
        return {"route": "unsupported", "response": result["response"]}
    else:
        return {"route": "knowledge_base", "response": result["response"]}

@app.get("/")
async def root():
    return {"status": "Server running successfully"}