from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from models.models import Membership, Plan

def get_active_membership(db: Session, client_id: int) -> Membership | None:
    now = datetime.now(timezone.utc)
    m = (
        db.query(Membership)
        .filter(Membership.client_id == client_id, Membership.end_date > now)
        .order_by(Membership.id.desc())
        .first()
    )
    if m is None:
        return None
    if m.visits_left is not None and m.visits_left <= 0:
        return None
    return m

def buy_membership(db: Session, client_id: int, plan: Plan) -> Membership:
    now = datetime.now(timezone.utc)
    m = Membership(
        client_id = client_id,
        plan_id = plan.id,
        data_of_purchase = now,
        end_date = now + timedelta(days=plan.days),
        visits_left=plan.visits,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m