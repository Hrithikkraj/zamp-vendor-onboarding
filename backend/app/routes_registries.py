from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import get_db
from .models import BankDirectory, ExistingVendor, SanctionsList, TaxRegistry

router = APIRouter(prefix="/api/registries", tags=["registries"])


@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    return {
        "tax_registry": db.scalar(select(func.count()).select_from(TaxRegistry)),
        "existing_vendors": db.scalar(select(func.count()).select_from(ExistingVendor)),
        "sanctions_list": db.scalar(select(func.count()).select_from(SanctionsList)),
        "bank_directory": db.scalar(select(func.count()).select_from(BankDirectory)),
    }
