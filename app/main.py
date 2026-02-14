from fastapi import FastAPI

from app.api import api_router

app = FastAPI(title="Campaign Rules Service")
app.include_router(api_router)


@app.get("/health")
def health():
    return {"status": "ok"}
