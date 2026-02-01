"""
High-level recommendation service.

This is the main entry point for getting meal recommendations.
Orchestrates the entire workflow and handles business logic.

Why separate from API routes?
- Business logic independent of HTTP
- Easier to test (no FastAPI dependencies)
- Can reuse in CLI tools, batch jobs, etc.
- Single Responsibility Principle
"""

from typing import Dict, List, Optional
from datetime import date
from sqlalchemy.orm import Session

from ..models.user import User
from ..models.meal import Meal
from .meal_plan_generator import MealPlanGenerator


class RecommendationService:
    """
    High-level service for meal recommendations.

    Handles:
    - User validation
    - Data fetching
    - Plan generation
    - Error handling
    """

    def __init__(self, db: Session):
        """
        Initialize service with database session.

        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.plan_generator = MealPlanGenerator()

    def get_daily_recommendation(self, user_id: int) -> Dict:
        """
        Get daily meal plan recommendation for a user.

        This is the main method called by the API.

        Workflow:
        1. Fetch user from database
        2. Validate user has complete profile
        3. Fetch all available meals
        4. Generate plan
        5. Return structured response

        Args:
            user_id: Database ID of the user

        Returns:
            Dict with plan data or error

        Raises:
            ValueError: If user not found or profile incomplete
        """
        # Fetch user with relationships loaded
        user = self.db.query(User).filter(User.id == user_id).first()

        if not user:
            raise ValueError(f"User with ID {user_id} not found")

        # Validate user profile completeness
        self._validate_user_profile(user)

        # Fetch all meals
        all_meals = self.db.query(Meal).all()

        if len(all_meals) < 10:
            raise ValueError(
                f"Insufficient meal data in database. "
                f"Found {len(all_meals)} meals, need at least 10."
            )

        # Generate plan
        plan = self.plan_generator.generate_daily_plan(user, all_meals)

        # Add user context
        result = {
            'user_id': user.id,
            'user_name': user.name,
            'type': 'daily',
            'plan': plan
        }

        return result

    def get_weekly_recommendation(
        self,
        user_id: int,
        start_date: Optional[date] = None
    ) -> Dict:
        """
        Get weekly meal plan recommendation for a user.

        Args:
            user_id: Database ID of the user
            start_date: Optional start date (defaults to today)

        Returns:
            Dict with weekly plan data

        Raises:
            ValueError: If user not found or profile incomplete
        """
        # Fetch user
        user = self.db.query(User).filter(User.id == user_id).first()

        if not user:
            raise ValueError(f"User with ID {user_id} not found")

        # Validate profile
        self._validate_user_profile(user)

        # Fetch all meals
        all_meals = self.db.query(Meal).all()

        if len(all_meals) < 20:
            # Weekly plan needs more variety
            raise ValueError(
                f"Insufficient meal data for weekly plan. "
                f"Found {len(all_meals)} meals, need at least 20."
            )

        # Generate weekly plan
        weekly_plan = self.plan_generator.generate_weekly_plan(
            user,
            all_meals,
            start_date
        )

        result = {
            'user_id': user.id,
            'user_name': user.name,
            'type': 'weekly',
            'start_date': (start_date or date.today()).isoformat(),
            'plans': weekly_plan
        }

        return result

    def _validate_user_profile(self, user: User) -> None:
        """
        Validate that user has complete profile data.

        Real-world consideration: Incomplete profiles lead to poor recommendations.
        Better to fail fast with clear error message.

        Args:
            user: User object to validate

        Raises:
            ValueError: If profile is incomplete
        """
        required_fields = {
            'age': user.age,
            'gender': user.gender,
            'height_cm': user.height_cm,
            'weight_kg': user.weight_kg,
            'activity_level': user.activity_level,
            'health_goal': user.health_goal
        }

        missing_fields = [
            field for field, value in required_fields.items()
            if value is None
        ]

        if missing_fields:
            raise ValueError(
                f"User profile incomplete. Missing fields: {', '.join(missing_fields)}"
            )

        # Validate ranges (sanity checks)
        if not (10 <= user.age <= 120):
            raise ValueError(f"Invalid age: {user.age}")

        if not (100 <= user.height_cm <= 250):
            raise ValueError(f"Invalid height: {user.height_cm}cm")

        if not (30 <= user.weight_kg <= 300):
            raise ValueError(f"Invalid weight: {user.weight_kg}kg")

    def get_meal_details(self, meal_id: int) -> Dict:
        """
        Get detailed information about a specific meal.

        Useful for "tell me more about this meal" functionality.

        Args:
            meal_id: Database ID of the meal

        Returns:
            Dict with meal details

        Raises:
            ValueError: If meal not found
        """
        meal = self.db.query(Meal).filter(Meal.id == meal_id).first()

        if not meal:
            raise ValueError(f"Meal with ID {meal_id} not found")

        return {
            'id': meal.id,
            'name': meal.name,
            'description': meal.description,
            'meal_type': meal.meal_type.value,
            'nutrition': {
                'calories': meal.calories,
                'protein_g': meal.protein_g,
                'carbs_g': meal.carbs_g,
                'fat_g': meal.fat_g,
                'fiber_g': meal.fiber_g
            },
            'dietary_tags': [tag.name for tag in meal.dietary_tags],
            'ingredients': [
                {
                    'name': ing.name,
                    'allergens': [allergen.name for allergen in ing.allergens]
                }
                for ing in meal.ingredients
            ],
            'prep_time_minutes': meal.prep_time_minutes
        }
