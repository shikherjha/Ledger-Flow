import uvicorn
from fastapi import FastAPI
from ledger_system.core.database import init_db
from ledger_system.ledger.routes import router as ledger_router

app = FastAPI(title="Referral Ledger System")

@app.on_event("startup")
async def on_startup():
    await init_db()

app.include_router(ledger_router, prefix="/api/v1/ledger", tags=["ledger"])

@app.get("/")
def read_root():
    return {"message": "Referral Ledger System is Running"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
