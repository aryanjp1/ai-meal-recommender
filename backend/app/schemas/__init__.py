"""
Pydantic schemas for API request/response validation.

These define the structure of data going in and out of the API.
"""

from .user import UserCreate, UserUpdate, UserResponse
from .meal import MealResponse
from .recommendation import RecommendationResponse, DailyPlanResponse, WeeklyPlanResponse

__all__ = [
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "MealResponse",
    "RecommendationResponse",
    "DailyPlanResponse",
    "WeeklyPlanResponse",
]
