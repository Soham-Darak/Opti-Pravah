from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.router import router

app = FastAPI(title="OPTI_PRAVAH Railway Control API")

# Seamless integration hooks to allow any standard front-end consumption across ports securely
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.get("/")
def health_endpoint():
    """Root active ping outputing strict compliance text."""
    return {"status": "OPTI_PRAVAH running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
