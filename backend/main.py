from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from rag_engine import rag_engine
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Agentic Training Hub API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str

class IngestRequest(BaseModel):
    text: str

@app.get("/")
async def root():
    return {"message": "Agentic Training Hub API is running"}

@app.post("/query")
async def query_agent(request: QueryRequest):
    try:
        answer = rag_engine.query(request.question)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest")
async def ingest_data(request: IngestRequest):
    try:
        rag_engine.ingest_text(request.text)
        return {"status": "success", "message": "Text ingested successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
