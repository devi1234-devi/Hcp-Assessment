from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Interaction, HCP, FollowUp, Material
from schemas import (
    InteractionCreate, InteractionOut, InteractionUpdate,
    HCPCreate, HCPOut,
    FollowUpCreate, FollowUpOut,
    MaterialOut,
)

router = APIRouter(prefix="/api", tags=["interactions"])


# ── HCPs ─────────────────────────────────────────────────────────────────────

@router.get("/hcps", response_model=List[HCPOut])
def list_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).all()


@router.post("/hcps", response_model=HCPOut, status_code=201)
def create_hcp(payload: HCPCreate, db: Session = Depends(get_db)):
    hcp = HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


@router.get("/hcps/{hcp_id}", response_model=HCPOut)
def get_hcp(hcp_id: int, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


# ── Interactions ──────────────────────────────────────────────────────────────

@router.get("/interactions", response_model=List[InteractionOut])
def list_interactions(hcp_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Interaction)
    if hcp_id:
        q = q.filter(Interaction.hcp_id == hcp_id)
    return q.order_by(Interaction.created_at.desc()).all()


@router.post("/interactions", response_model=InteractionOut, status_code=201)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == payload.hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    interaction = Interaction(**payload.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


@router.get("/interactions/{interaction_id}", response_model=InteractionOut)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    i = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not i:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return i


@router.patch("/interactions/{interaction_id}", response_model=InteractionOut)
def update_interaction(interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)):
    i = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not i:
        raise HTTPException(status_code=404, detail="Interaction not found")
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(i, k, v)
    db.commit()
    db.refresh(i)
    return i


@router.delete("/interactions/{interaction_id}", status_code=204)
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    i = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not i:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(i)
    db.commit()


# ── Follow-ups ────────────────────────────────────────────────────────────────

@router.get("/follow-ups", response_model=List[FollowUpOut])
def list_follow_ups(hcp_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(FollowUp)
    if hcp_id:
        q = q.filter(FollowUp.hcp_id == hcp_id)
    return q.order_by(FollowUp.created_at.desc()).all()


@router.post("/follow-ups", response_model=FollowUpOut, status_code=201)
def create_follow_up(payload: FollowUpCreate, db: Session = Depends(get_db)):
    fu = FollowUp(**payload.model_dump())
    db.add(fu)
    db.commit()
    db.refresh(fu)
    return fu


# ── Materials ─────────────────────────────────────────────────────────────────

@router.get("/materials", response_model=List[MaterialOut])
def list_materials(q: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Material)
    if q:
        query = query.filter(Material.name.ilike(f"%{q}%"))
    return query.all()
