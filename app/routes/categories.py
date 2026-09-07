from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api/categories", tags=["categories"])

@router.get("/")
def list_categories(db: Session = Depends(get_db)):
    """Get all categories"""
    return crud.get_categories(db)

@router.get("/{category_id}")
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Get a specific category by ID"""
    category = crud.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.post("/")
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    """Create a new category"""
    try:
        return crud.create_category(db, category)
    except Exception as e:
        raise HTTPException(status_code=400, detail="Category already exists or invalid data")

@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """Delete a category"""
    category = crud.delete_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"message": "Category deleted successfully"}
