from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db.database import get_db
from models.models import Client, Plan, Visit
from schemas.schemas import ClientCreate, ClientOut, MembershipOut, ClientDetail, MembershipCreate, VisitRecOut, VisitOut
from services import membership as m_scv
from services import visits as v_scv

router = APIRouter(prefix="/clients", tags=["cleints"])

@router.post("", response_model=ClientOut, status_code=201)
def create_client(payload: ClientCreate, db: Session = Depends(get_db)):
    if db.query(Client).filter(Client.phone == payload.phone).first():
        raise HTTPException(409, "Клиент с таким номером уже существует")
    c = Client(name=payload.name, phone = payload.phone)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.get("/{client_id}", response_model=ClientDetail)
def get_client(client_id: int, db:Session = Depends(get_db)):
    c = db.get(Client, client_id)
    if c is None:
        raise HTTPException(404, "Клиент не найден")
    m = m_scv.get_active_membership(db, client_id)
    return ClientDetail(
        id = c.id,
        name = c.name,
        phone = c.phone,
        active_membership = MembershipOut.model_validate(m) if m else None,
    )

@router.post("/{client_id}/memberships", response_model=MembershipOut, status_code=201)
def buy_membership(client_id: int, payload: MembershipCreate, db: Session = Depends(get_db)):
    c = db.get(Client, client_id)
    if c is None:
        raise HTTPException(404, "Клиент не найден")
    plan = db.get(Plan, payload.plan_id)
    if plan is None:
        raise HTTPException(404, "Тариф не найден")
    if m_scv.get_active_membership(db, client_id):
        raise HTTPException(409, "У килента уже есть активный абонемент")
    return m_scv.buy_membership(db, client_id, plan)

@router.post("/{client_id}/visits", response_model=VisitRecOut, status_code=201)
def recors_visit(client_id: int, db: Session = Depends(get_db)):
    if db.get(Client, client_id) is None:
        raise HTTPException(404, "Клиент не найден")
    try:
        visit, m = v_scv.record_visit(db, client_id)
    except v_scv.NoActiveMemvership:
        raise HTTPException(400, "Нет активного абонемента")
    return VisitRecOut(
        id=visit.id,
        visit=visit.visited_at,
        visit_left=m.visits_left,
    )

@router.get("/{client_id}/visits", response_model=list[VisitOut])
def visits_history(client_id: int, db: Session = Depends(get_db)):
    if db.get(Client, client_id) is None:
        raise HTTPException(404, "Клиент не найден")
    return (
        db.query(Visit)
        .filter(Visit.client_id == client_id)
        .order_by(Visit.visited_at.desc(), Visit.id.desc())
        .all()
    )

@router.get("", response_model=ClientOut)
def find_client_by_phone(phone:str, db:Session = Depends(get_db)):
    client =  db.query(Client).filter(Client.phone == phone).first()
    if client is None:
        raise HTTPException(404, "Клиент не найден")
    return client