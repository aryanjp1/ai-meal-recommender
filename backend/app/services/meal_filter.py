"""
Meal filtering service.

Handles constraint-based filtering (hard constraints that MUST be satisfied):
- Dietary preferences (vegan, keto, etc.)
- Allergies (safety critical!)
- Meal type (breakfast, lunch, dinner, snack)

Why separate from ML scoring?
- These are binary constraints (pass/fail), not optimization
- Allergies are safety-critical - can't be relaxed
- Keeps ML layer clean and focused
"""

from typing import List, Set
from ..models.meal import Meal


class MealFilter:
    """
    Filters meals based on hard constraints.

    All methods are static because filtering is stateless.
    """

    @staticmethod
    def filter_by_dietary_preference(meals: List[Meal], preferences: List[str]) -> List[Meal]:
        """
        Keep only meals matching ALL dietary preferences.

        Logic: If user selects both 'vegan' and 'gluten-free',
        meal must have BOTH tags.

        Real-world consideration:
        - Some preference combinations are rare (e.g., vegan + keto)
        - May result in very few meals
        - In production, we'd show a warning or relax constraints

        Args:
            meals: List of Meal objects
            preferences: List of preference names (strings)

        Returns:
            Filtered list of meals
        """
        if not preferences:
            return meals

        preference_set = set(preferences)
        filtered = []

        for meal in meals:
            # Get meal's dietary tags as set of names
            meal_tags = set(tag.name for tag in meal.dietary_tags)

            # Meal must have ALL required preferences
            if preference_set.issubset(meal_tags):
                filtered.append(meal)

        return filtered

    @staticmethod
    def filter_by_allergies(meals: List[Meal], user_allergies: List[str]) -> List[Meal]:
        """
        Remove meals containing allergenic ingredients.

        CRITICAL SAFETY FEATURE: One mistake could hospitalize someone.

        Logic:
        1. For each meal, get all ingredients
        2. For each ingredient, get all allergens it contains
        3. If any allergen matches user's allergies, EXCLUDE meal

        Conservative approach: When in doubt, exclude.
        Better to show fewer meals than risk an allergic reaction.

        Args:
            meals: List of Meal objects
            user_allergies: List of allergy names (strings)

        Returns:
            List of safe meals (no allergens)
        """
        if not user_allergies:
            return meals

        allergy_set = set(user_allergies)
        safe_meals = []

        for meal in meals:
            # Collect all allergens in this meal
            meal_allergens = set()
            for ingredient in meal.ingredients:
                for allergen in ingredient.allergens:
                    meal_allergens.add(allergen.name)

            # If no overlap with user allergies, meal is safe
            if not meal_allergens.intersection(allergy_set):
                safe_meals.append(meal)

        return safe_meals

    @staticmethod
    def filter_by_meal_type(meals: List[Meal], meal_type: str) -> List[Meal]:
        """
        Filter to specific meal type (breakfast, lunch, dinner, snack).

        Simple but important: You don't want pizza for breakfast
        (well, most people don't).

        Args:
            meals: List of Meal objects
            meal_type: One of MealTypeEnum values

        Returns:
            Meals of the specified type
        """
        return [meal for meal in meals if meal.meal_type == meal_type]

    @staticmethod
    def filter_by_calorie_range(meals: List[Meal], min_cal: float, max_cal: float) -> List[Meal]:
        """
        Filter meals within a calorie range.

        Useful for finding meals that fit within a specific slot's
        calorie budget.

        Args:
            meals: List of Meal objects
            min_cal: Minimum calories
            max_cal: Maximum calories

        Returns:
            Meals within the calorie range
        """
        return [meal for meal in meals if min_cal <= meal.calories <= max_cal]

    @staticmethod
    def remove_used_meals(meals: List[Meal], used_meal_ids: Set[int]) -> List[Meal]:
        """
        Remove meals that have already been used (for variety).

        Ensures we don't recommend the same meal multiple times
        in a single day or week.

        Args:
            meals: List of Meal objects
            used_meal_ids: Set of meal IDs already selected

        Returns:
            Meals not in the used set
        """
        return [meal for meal in meals if meal.id not in used_meal_ids]

    @staticmethod
    def apply_all_filters(
        meals: List[Meal],
        dietary_preferences: List[str] = None,
        allergies: List[str] = None,
        meal_type: str = None,
        used_meal_ids: Set[int] = None
    ) -> List[Meal]:
        """
        Apply multiple filters in sequence.

        Convenience method to chain filters.
        Order matters: most restrictive filters first for efficiency.

        Filter order:
        1. Allergies (safety first, most restrictive)
        2. Dietary preferences (typically restrictive)
        3. Meal type (less restrictive)
        4. Remove used meals (least restrictive)

        Args:
            meals: Initial list of meals
            dietary_preferences: List of diet preference names
            allergies: List of allergy names
            meal_type: Meal type to filter by
            used_meal_ids: Set of already-used meal IDs

        Returns:
            Filtered list of meals
        """
        result = meals

        # Apply filters in order of restrictiveness
        if allergies:
            result = MealFilter.filter_by_allergies(result, allergies)

        if dietary_preferences:
            result = MealFilter.filter_by_dietary_preference(result, dietary_preferences)

        if meal_type:
            result = MealFilter.filter_by_meal_type(result, meal_type)

        if used_meal_ids:
            result = MealFilter.remove_used_meals(result, used_meal_ids)

        return result
