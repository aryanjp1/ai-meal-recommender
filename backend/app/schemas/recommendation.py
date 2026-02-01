"""
Pydantic schemas for Recommendation-related responses.
"""

from pydantic import BaseModel
from typing import Dict, List, Any


class RecommendationResponse(BaseModel):
    """
    Generic recommendation response schema.
    """
    user_id: int
    user_name: str
    type: str  # 'daily' or 'weekly'
    data: Dict[str, Any]

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "user_name": "John Doe",
                "type": "daily",
                "data": {
                    "meals": {},
                    "totals": {},
                    "targets": {},
                    "accuracy": {}
                }
            }
        }


class DailyPlanResponse(BaseModel):
    """
    Schema for daily meal plan response.
    """
    user_id: int
    user_name: str
    type: str = "daily"
    plan: Dict[str, Any]

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "user_name": "John Doe",
                "type": "daily",
                "plan": {
                    "meals": {
                        "breakfast": {
                            "meal_name": "Oatmeal with Berries",
                            "actual_calories": 320,
                            "protein_g": 12,
                            "carbs_g": 55,
                            "fat_g": 6
                        }
                    },
                    "totals": {
                        "calories": 2000,
                        "protein_g": 150,
                        "carbs_g": 200,
                        "fat_g": 67
                    },
                    "targets": {
                        "calories": 2200,
                        "protein_g": 165,
                        "carbs_g": 220,
                        "fat_g": 73
                    },
                    "accuracy": {
                        "calories": 91.0,
                        "protein": 90.9,
                        "carbs": 90.9,
                        "fat": 91.8
                    }
                }
            }
        }


class WeeklyPlanResponse(BaseModel):
    """
    Schema for weekly meal plan response.
    """
    user_id: int
    user_name: str
    type: str = "weekly"
    start_date: str
    plans: List[Dict[str, Any]]

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "user_name": "John Doe",
                "type": "weekly",
                "start_date": "2024-01-15",
                "plans": [
                    {
                        "day": 1,
                        "date": "2024-01-15",
                        "plan": {}
                    }
                ]
            }
        }
