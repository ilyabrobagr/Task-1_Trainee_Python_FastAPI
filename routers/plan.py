from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from models.models import Plan
from schemas.schemas import PlansOut

router = APIRouter(prefix="/plans", tags=["cleints"])

@router.get("", response_model=list[PlansOut])
def get_all_plans(db: Session = Depends(get_db)):
    return (
        db.query(Plan)
        .all()
    )