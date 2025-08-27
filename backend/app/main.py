from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import market_data, strategies, portfolio, auth, predictions
from app.core.config import settings

app = FastAPI(
    title="DeFiQuantAI API",
    description="Quantitative trading platform API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(market_data.router, prefix="/api/market-data", tags=["market-data"])
app.include_router(strategies.router, prefix="/api/strategies", tags=["strategies"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["portfolio"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["predictions"])

@app.get("/")
async def root():
    return {"message": "DeFiQuantAI API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}