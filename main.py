from contextlib import asynccontextmanager
from fastapi import FastAPI
from db.database import Base, engine, SessionLocal
from routers import clients, plan
from create_plans import create_plan

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        create_plan(db)
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(clients.router)
app.include_router(plan.router)