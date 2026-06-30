from fastapi import FastAPI

from app.database import Base, engine
from app import models
from app.routes import router

app = FastAPI(
    title="Currency Exchange API"
)

Base.metadata.create_all(bind=engine)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Currency Exchange API works!"
        }