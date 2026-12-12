from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.deps import require_dispatcher
from app.security import hash_password

router = APIRouter(
    prefix="/users", tags=["users"], dependencies=[Depends(require_dispatcher)]
)


@router.post("", response_model=schemas.UserOut, status_code=201)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    if payload.driver_id is not None and db.get(models.Driver, payload.driver_id) is None:
        raise HTTPException(status_code=404, detail="Driver not found")
    user = models.User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        driver_id=payload.driver_id,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already in use, or that driver already has an account",
        )
    db.refresh(user)
    return user