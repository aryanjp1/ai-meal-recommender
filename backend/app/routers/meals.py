"""
Meal data API routes.

Endpoints:
- GET /meals - List all meals (with optional filters)
- GET /meals/{meal_id} - Get meal by ID
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..dependencies import get_db
from ..schemas.meal import MealResponse
from ..models.meal import Meal, MealTypeEnum

router = APIRouter(prefix="/meals", tags=["meals"])


@router.get("/", response_model=List[MealResponse])
def list_meals(
    meal_type: Optional[str] = Query(None, description="Filter by meal type"),
    dietary_tag: Optional[str] = Query(None, description="Filter by dietary tag"),
    max_calories: Optional[float] = Query(None, description="Maximum calories"),
    min_protein: Optional[float] = Query(None, description="Minimum protein (grams)"),
    limit: int = Query(100, le=1000, description="Maximum number of results"),
    db: Session = Depends(get_db)
):
    """
    List meals with optional filters.

    Useful for exploring available meals or building custom plans.
    """
    query = db.query(Meal)

    # Apply filters
    if meal_type:
        query = query.filter(Meal.meal_type == meal_type)

    if max_calories:
        query = query.filter(Meal.calories <= max_calories)

    if min_protein:
        query = query.filter(Meal.protein_g >= min_protein)

    if dietary_tag:
        # Filter by dietary tag (requires join)
        query = query.join(Meal.dietary_tags).filter(
            DietaryPreference.name == dietary_tag
        )

    # Apply limit
    meals = query.limit(limit).all()

    # Build response
    return [_build_meal_response(meal) for meal in meals]


@router.get("/{meal_id}", response_model=MealResponse)
def get_meal(meal_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific meal.
    """
    meal = db.query(Meal).filter(Meal.id == meal_id).first()

    if not meal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Meal with ID {meal_id} not found"
        )

    return _build_meal_response(meal)


def _build_meal_response(meal: Meal) -> dict:
    """
    Helper to build meal response dict.
    """
    return {
        'id': meal.id,
        'name': meal.name,
        'description': meal.description,
        'meal_type': meal.meal_type.value,
        'calories': meal.calories,
        'protein_g': meal.protein_g,
        'carbs_g': meal.carbs_g,
        'fat_g': meal.fat_g,
        'fiber_g': meal.fiber_g if meal.fiber_g else 0.0,
        'prep_time_minutes': meal.prep_time_minutes,
        'dietary_tags': [tag.name for tag in meal.dietary_tags]
    }
