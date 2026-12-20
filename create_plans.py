from sqlalchemy.orm import Session
from models.models import Plan

def create_plan(db: Session):
    if db.query(Plan).count() > 0:
        return
    db.add_all([
        Plan(id=1, name="Разовое", visits=1, days=7, price=1000),
        Plan(id=2, name="8 занятий", visits=8, days=30, price=6000),
        Plan(id=3, name="Безлимит", visits=None, days=30, price=9000),
    ])
    db.commit()