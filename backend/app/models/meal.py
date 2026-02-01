"""
Meal-related database models.

Models in this module:
- Meal: Core meal with nutritional information
- Ingredient: Master list of ingredients
- MealIngredient: Junction table linking meals to ingredients
- MealDietaryTag: Junction table linking meals to dietary preferences
- IngredientAllergen: Maps ingredients to allergens they contain
"""

from sqlalchemy import Column, Integer, String, Float, Enum, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from ..database import Base


class MealTypeEnum(str, enum.Enum):
    """
    Type of meal by time of day.

    Used for meal plan generation (breakfast, lunch, dinner, snacks).
    """
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"


class Meal(Base):
    """
    Meal with complete nutritional information.

    Core entity for the recommendation system.
    Contains macros, tags, and relationships to ingredients.
    """
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text)  # Detailed description or recipe

    # Meal classification
    meal_type = Column(Enum(MealTypeEnum), nullable=False)

    # Macronutrients (in grams, except calories)
    calories = Column(Float, nullable=False)
    protein_g = Column(Float, nullable=False)
    carbs_g = Column(Float, nullable=False)
    fat_g = Column(Float, nullable=False)
    fiber_g = Column(Float, default=0.0)  # Fiber is important for health scoring

    # Additional metadata
    prep_time_minutes = Column(Integer)  # Preparation time (used in scoring)

    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)

    # Relationships
    ingredients = relationship("Ingredient", secondary="meal_ingredients", back_populates="meals")
    dietary_tags = relationship("DietaryPreference", secondary="meal_dietary_tags", back_populates="meals")
    meal_plan_items = relationship("MealPlanItem", back_populates="meal")

    def __repr__(self):
        return f"<Meal(id={self.id}, name='{self.name}', type='{self.meal_type}', cal={self.calories})>"

    @property
    def total_macros_g(self) -> float:
        """Total grams of macronutrients (for ratio calculations)."""
        return self.protein_g + self.carbs_g + self.fat_g

    @property
    def protein_ratio(self) -> float:
        """Protein as percentage of total macros."""
        total = self.total_macros_g
        return (self.protein_g / total) if total > 0 else 0

    @property
    def carbs_ratio(self) -> float:
        """Carbs as percentage of total macros."""
        total = self.total_macros_g
        return (self.carbs_g / total) if total > 0 else 0

    @property
    def fat_ratio(self) -> float:
        """Fat as percentage of total macros."""
        total = self.total_macros_g
        return (self.fat_g / total) if total > 0 else 0


class Ingredient(Base):
    """
    Master table of ingredients.

    Enables ingredient-level allergy checking.
    Real-world consideration: Some users are allergic to specific ingredients,
    not just broad categories.
    """
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255))

    # Relationships
    meals = relationship("Meal", secondary="meal_ingredients", back_populates="ingredients")
    allergens = relationship("Allergy", secondary="ingredient_allergens", back_populates="ingredients")

    def __repr__(self):
        return f"<Ingredient(id={self.id}, name='{self.name}')>"


class MealIngredient(Base):
    """
    Junction table: Meal ↔ Ingredient (many-to-many).

    Tracks which ingredients are in which meals.
    Quantity is optional (nice to have for detailed recipe info).
    """
    __tablename__ = "meal_ingredients"

    meal_id = Column(Integer, ForeignKey("meals.id", ondelete="CASCADE"), primary_key=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id", ondelete="CASCADE"), primary_key=True)
    quantity = Column(String(50))  # e.g., "2 cups", "100g" (optional, for display)


class MealDietaryTag(Base):
    """
    Junction table: Meal ↔ DietaryPreference (many-to-many).

    Tags meals with applicable dietary labels (vegan, keto, etc.).
    Enables efficient filtering during recommendation.
    """
    __tablename__ = "meal_dietary_tags"

    meal_id = Column(Integer, ForeignKey("meals.id", ondelete="CASCADE"), primary_key=True)
    preference_id = Column(Integer, ForeignKey("dietary_preferences.id", ondelete="CASCADE"), primary_key=True)


class IngredientAllergen(Base):
    """
    Junction table: Ingredient ↔ Allergy (many-to-many).

    Maps ingredients to allergens they contain.
    Example: "milk" ingredient → "dairy" allergen

    Why this complexity?
    - Accurate allergy detection (safety critical!)
    - Can query "all meals safe for dairy allergy" efficiently
    """
    __tablename__ = "ingredient_allergens"

    ingredient_id = Column(Integer, ForeignKey("ingredients.id", ondelete="CASCADE"), primary_key=True)
    allergy_id = Column(Integer, ForeignKey("allergies.id", ondelete="CASCADE"), primary_key=True)
