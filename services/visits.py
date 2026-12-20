from datetime import datetime, timezone
from sqlalchemy.orm import Session
from models.models import Visit
from services.membership import get_active_membership

class NoActiveMemvership(Exception):
    pass

def record_visit(db:Session, client_id:int):
    m = get_active_membership(db, client_id)
    if m is None:
        raise NoActiveMemvership
    if m.visits_left is not None:
        m.visits_left -= 1
    visit = Visit(
        client_id = client_id,
        membership_id = m.id,
        visited_at = datetime.now(timezone.utc),
        )
    db.add(visit)
    db.commit()
    db.refresh(visit)
    db.refresh(m)
    return visit, m