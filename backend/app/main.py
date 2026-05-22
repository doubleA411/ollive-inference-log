from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Ollive Inference Logger", version="0.1.0")

# Allow the React dev server to talk to us
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}


# Routers added in later phases:
# from app.chat import router as chat_router
# from app.ingestion import router as ingestion_router
# app.include_router(chat_router, prefix="/api")
# app.include_router(ingestion_router, prefix="/api")
