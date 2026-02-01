"""
Pydantic schemas for Meal-related responses.
"""

from pydantic import BaseModel, Field
from typing import List


class MealResponse(BaseModel):
    """
    Schema for meal data in API responses.
    """
    id: int
    name: str
    description: str | None
    meal_type: str
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    prep_time_minutes: int | None
    dietary_tags: List[str] = []

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Oatmeal with Berries",
                "description": "Steel-cut oats with fresh berries and honey",
                "meal_type": "breakfast",
                "calories": 320.0,
                "protein_g": 12.0,
                "carbs_g": 55.0,
                "fat_g": 6.0,
                "fiber_g": 8.0,
                "prep_time_minutes": 15,
                "dietary_tags": ["vegetarian", "gluten-free"]
            }
        }
