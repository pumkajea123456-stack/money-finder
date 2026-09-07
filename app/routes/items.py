from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api/items", tags=["items"])

@router.get("/")
def list_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all items with pagination"""
    return crud.get_items(db, skip, limit)

@router.get("/{item_id}")
def get_item(item_id: int, db: Session = Depends(get_db)):
    """Get a specific item by ID"""
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.post("/")
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    """Create a new item"""
    return crud.create_item(db, item)

@router.put("/{item_id}")
def update_item(item_id: int, item: schemas.ItemUpdate, db: Session = Depends(get_db)):
    """Update an item"""
    updated = crud.update_item(db, item_id, item)
    if not updated:
        raise HTTPException(status_code=404, detail="Item not found")
    return updated

@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    """Delete an item"""
    item = crud.delete_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Item deleted successfully"}

@router.get("/type/{item_type}")
def get_items_by_type(item_type: str, db: Session = Depends(get_db)):
    """Get items filtered by type (income/expense)"""
    try:
        item_type_enum = schemas.ItemType(item_type)
        return crud.get_items_by_type(db, item_type_enum)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid item type. Use 'income' or 'expense'")

@router.get("/stats/totals")
def get_totals(db: Session = Depends(get_db)):
    """Get total income and expenses"""
    total_income = crud.get_total_by_type(db, schemas.ItemType.INCOME)
    total_expenses = crud.get_total_by_type(db, schemas.ItemType.EXPENSE)
    balance = total_income - total_expenses
    
    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance
    }
