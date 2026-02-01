"""
Pydantic schemas for User-related requests and responses.

Why Pydantic schemas separate from SQLAlchemy models?
- Input validation (type checking, range validation)
- Serialization (control what data is returned)
- Documentation (auto-generated API docs)
- Security (prevent exposing sensitive fields)
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional
from enum import Enum


class GenderEnum(str, Enum):
    """Gender options for API."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class ActivityLevelEnum(str, Enum):
    """Activity level options for API."""
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"
    EXTRA_ACTIVE = "extra_active"


class HealthGoalEnum(str, Enum):
    """Health goal options for API."""
    WEIGHT_LOSS = "weight_loss"
    MUSCLE_GAIN = "muscle_gain"
    MAINTENANCE = "maintenance"
    ENDURANCE = "endurance"


class UserCreate(BaseModel):
    """
    Schema for creating a new user.

    Validates all required fields and ranges.
    """
    email: EmailStr = Field(..., description="User's email address")
    name: str = Field(..., min_length=1, max_length=100, description="User's full name")

    # Physical metrics
    age: int = Field(..., ge=10, le=120, description="Age in years")
    gender: GenderEnum = Field(..., description="Gender (male/female/other)")
    height_cm: float = Field(..., ge=100, le=250, description="Height in centimeters")
    weight_kg: float = Field(..., ge=30, le=300, description="Weight in kilograms")

    # Activity and goals
    activity_level: ActivityLevelEnum = Field(..., description="Physical activity level")
    health_goal: HealthGoalEnum = Field(..., description="Health/fitness goal")

    # Optional: dietary preferences and allergies
    dietary_preferences: List[str] = Field(
        default=[],
        description="List of dietary preferences (e.g., ['vegetarian', 'gluten-free'])"
    )
    allergies: List[str] = Field(
        default=[],
        description="List of allergies (e.g., ['peanuts', 'dairy'])"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "email": "john.doe@example.com",
                "name": "John Doe",
                "age": 30,
                "gender": "male",
                "height_cm": 175.0,
                "weight_kg": 75.0,
                "activity_level": "moderately_active",
                "health_goal": "muscle_gain",
                "dietary_preferences": ["vegetarian"],
                "allergies": ["peanuts"]
            }
        }


class UserUpdate(BaseModel):
    """
    Schema for updating an existing user.

    All fields optional (partial update).
    """
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=10, le=120)
    gender: Optional[GenderEnum] = None
    height_cm: Optional[float] = Field(None, ge=100, le=250)
    weight_kg: Optional[float] = Field(None, ge=30, le=300)
    activity_level: Optional[ActivityLevelEnum] = None
    health_goal: Optional[HealthGoalEnum] = None
    dietary_preferences: Optional[List[str]] = None
    allergies: Optional[List[str]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "weight_kg": 73.5,
                "health_goal": "weight_loss"
            }
        }


class UserResponse(BaseModel):
    """
    Schema for user data in API responses.

    Includes all user data plus calculated metadata.
    """
    id: int
    email: str
    name: str
    age: int
    gender: str
    height_cm: float
    weight_kg: float
    activity_level: str
    health_goal: str
    dietary_preferences: List[str]
    allergies: List[str]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True  # Allows creation from ORM models
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "john.doe@example.com",
                "name": "John Doe",
                "age": 30,
                "gender": "male",
                "height_cm": 175.0,
                "weight_kg": 75.0,
                "activity_level": "moderately_active",
                "health_goal": "muscle_gain",
                "dietary_preferences": ["vegetarian"],
                "allergies": ["peanuts"],
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }
