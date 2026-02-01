"""
User-related database models.

Models in this module:
- User: Core user profile with health metrics
- Allergy: Master list of possible allergies
- DietaryPreference: Master list of diet types (vegan, keto, etc.)
- UserAllergy: Junction table for user's allergies
- UserDietaryPreference: Junction table for user's diet preferences
"""

from sqlalchemy import Column, Integer, String, Float, Enum, ForeignKey, DateTime, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from ..database import Base


class GenderEnum(str, enum.Enum):
    """
    Gender options for BMR calculation.

    Why enum? Type safety and database constraints.
    """
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class ActivityLevelEnum(str, enum.Enum):
    """
    Activity level for TDEE calculation.

    Based on standard fitness industry classifications.
    """
    SEDENTARY = "sedentary"  # Little or no exercise
    LIGHTLY_ACTIVE = "lightly_active"  # 1-3 days/week
    MODERATELY_ACTIVE = "moderately_active"  # 3-5 days/week
    VERY_ACTIVE = "very_active"  # 6-7 days/week
    EXTRA_ACTIVE = "extra_active"  # Athlete level


class HealthGoalEnum(str, enum.Enum):
    """
    User's health/fitness goal.

    Determines calorie adjustment and macro split.
    """
    WEIGHT_LOSS = "weight_loss"
    MUSCLE_GAIN = "muscle_gain"
    MAINTENANCE = "maintenance"
    ENDURANCE = "endurance"


class User(Base):
    """
    User profile with health and fitness data.

    Contains all information needed for personalized meal recommendations:
    - Physical metrics (age, height, weight)
    - Activity level
    - Health goals
    - Dietary restrictions (via relationships)
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)

    # Physical metrics for BMR/TDEE calculation
    age = Column(Integer, nullable=False)
    gender = Column(Enum(GenderEnum), nullable=False)
    height_cm = Column(Float, nullable=False)  # Height in centimeters
    weight_kg = Column(Float, nullable=False)  # Weight in kilograms

    # Activity and goals
    activity_level = Column(Enum(ActivityLevelEnum), nullable=False)
    health_goal = Column(Enum(HealthGoalEnum), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    allergies = relationship("Allergy", secondary="user_allergies", back_populates="users")
    dietary_preferences = relationship("DietaryPreference", secondary="user_dietary_preferences", back_populates="users")
    meal_plans = relationship("MealPlan", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', goal='{self.health_goal}')>"


class Allergy(Base):
    """
    Master table of possible allergies.

    Pre-populated with common allergens.
    Why separate table? Ensures consistency and enables easy querying.
    """
    __tablename__ = "allergies"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)  # e.g., "peanuts", "dairy", "gluten"
    description = Column(String(255))  # Optional: detailed description

    # Relationships
    users = relationship("User", secondary="user_allergies", back_populates="allergies")
    ingredients = relationship("Ingredient", secondary="ingredient_allergens", back_populates="allergens")

    def __repr__(self):
        return f"<Allergy(id={self.id}, name='{self.name}')>"


class DietaryPreference(Base):
    """
    Master table of dietary preferences/restrictions.

    Examples: vegetarian, vegan, keto, paleo, halal, kosher
    Why separate? Same as allergies - consistency and queryability.
    """
    __tablename__ = "dietary_preferences"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(255))

    # Relationships
    users = relationship("User", secondary="user_dietary_preferences", back_populates="dietary_preferences")
    meals = relationship("Meal", secondary="meal_dietary_tags", back_populates="dietary_tags")

    def __repr__(self):
        return f"<DietaryPreference(id={self.id}, name='{self.name}')>"


class UserAllergy(Base):
    """
    Junction table: User ↔ Allergy (many-to-many).

    A user can have multiple allergies.
    An allergy can affect multiple users.
    """
    __tablename__ = "user_allergies"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    allergy_id = Column(Integer, ForeignKey("allergies.id", ondelete="CASCADE"), primary_key=True)


class UserDietaryPreference(Base):
    """
    Junction table: User ↔ DietaryPreference (many-to-many).

    A user can follow multiple diet types (e.g., vegetarian + gluten-free).
    """
    __tablename__ = "user_dietary_preferences"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    preference_id = Column(Integer, ForeignKey("dietary_preferences.id", ondelete="CASCADE"), primary_key=True)
