from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class PlansOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    visits: int | None
    days: int
    price: int

class ClientCreate(BaseModel):
    name: str = Field(min_length=1)
    phone: str = Field(min_length=1)

class ClientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str

class MembershipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plan_id: int
    data_of_purchase: datetime
    end_date: datetime
    visits_left: int | None

class ClientDetail(ClientOut):
    active_membership: MembershipOut | None

class MembershipCreate(BaseModel):
    plan_id: int

class VisitRecOut(BaseModel):
    id: int
    visit: datetime
    visit_left: int | None

class VisitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    membership_id: int
    visited_at: datetime