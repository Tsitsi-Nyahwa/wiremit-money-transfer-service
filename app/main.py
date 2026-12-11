
from fastapi import FastAPI

app = FastAPI(
    title="Wiremit Money Transfer Service",
    description="A money transfer service API",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Wiremit Money Transfer Service",
        "status": "API is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
