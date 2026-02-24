from fastapi import FastAPI
from routers import dashboard, calculator
import uvicorn


app = FastAPI()
app.include_router(dashboard.router)
app.include_router(calculator.router)

if __name__ == "__main__":
    uvicorn.run("main:app", port=8001, reload=True, host="localhost")