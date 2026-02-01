"""
Meal plan models.

Models in this module:
- MealPlan: Daily meal plan for a user
- MealPlanItem: Individual meal within a plan
"""

from sqlalchemy import Column, Integer, Float, ForeignKey, Date, DateTime, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from ..database import Base


class MealSlotEnum(str, enum.Enum):
    """
    Time slots for meals within a day.

    Allows flexibility: main meals + snacks.
    """
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK_1 = "snack_1"
    SNACK_2 = "snack_2"


class MealPlan(Base):
    """
    Daily meal plan for a user.

    Stores the complete plan with nutritional targets and actual values.
    Why store this?
    - Caching: Don't recompute every time
    - History: Track what user was recommended
    - Analytics: See what plans work best
    """
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_date = Column(Date, nullable=False)  # Date this plan is for

    # Nutritional targets (calculated from user profile)
    target_calories = Column(Integer, nullable=False)
    target_protein_g = Column(Integer, nullable=False)
    target_carbs_g = Column(Integer, nullable=False)
    target_fat_g = Column(Integer, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="meal_plans")
    items = relationship("MealPlanItem", back_populates="meal_plan", cascade="all, delete-orphan")

    # Constraint: One plan per user per date
    __table_args__ = (
        UniqueConstraint('user_id', 'plan_date', name='unique_user_date'),
    )

    def __repr__(self):
        return f"<MealPlan(id={self.id}, user_id={self.user_id}, date={self.plan_date})>"

    @property
    def actual_calories(self) -> float:
        """Calculate actual calories from all meal items."""
        return sum(item.meal.calories * item.servings for item in self.items)

    @property
    def actual_protein_g(self) -> float:
        """Calculate actual protein from all meal items."""
        return sum(item.meal.protein_g * item.servings for item in self.items)

    @property
    def actual_carbs_g(self) -> float:
        """Calculate actual carbs from all meal items."""
        return sum(item.meal.carbs_g * item.servings for item in self.items)

    @property
    def actual_fat_g(self) -> float:
        """Calculate actual fat from all meal items."""
        return sum(item.meal.fat_g * item.servings for item in self.items)


class MealPlanItem(Base):
    """
    Individual meal within a meal plan.

    Links a specific meal to a plan with serving size.
    Why servings? Sometimes you need 1.5 servings to hit targets.
    """
    __tablename__ = "meal_plan_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    meal_plan_id = Column(Integer, ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False)
    meal_id = Column(Integer, ForeignKey("meals.id", ondelete="CASCADE"), nullable=False)
    meal_slot = Column(Enum(MealSlotEnum), nullable=False)
    servings = Column(Float, default=1.0, nullable=False)  # Serving multiplier

    # Relationships
    meal_plan = relationship("MealPlan", back_populates="items")
    meal = relationship("Meal", back_populates="meal_plan_items")

    def __repr__(self):
        return f"<MealPlanItem(meal_id={self.meal_id}, slot='{self.meal_slot}', servings={self.servings})>"
