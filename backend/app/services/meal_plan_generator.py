"""
Meal plan generation service.

This is where everything comes together:
- Uses NutritionCalculator for targets
- Uses MealFilter for constraints
- Uses MealScorer for optimization
- Generates complete daily/weekly plans

The core problem: Combinatorial optimization (variant of knapsack problem)
- Select N meals from M options
- Maximize nutritional match
- Satisfy hard constraints
- Ensure variety

This is NP-hard. Solutions:
1. Brute force: Infeasible (M^N combinations)
2. Dynamic programming: Complex to implement
3. Greedy algorithm: Good enough, fast, simple (chosen)

We use greedy with adjustments - not optimal, but practical.
"""

from typing import List, Dict, Set, Optional
from datetime import date, timedelta

from ..models.meal import Meal
from ..models.user import User
from .nutrition_calculator import NutritionCalculator
from .meal_filter import MealFilter
from .meal_scorer import MealScorer


class MealPlanGenerator:
    """
    Generates daily and weekly meal plans.

    Architecture note: This class orchestrates other services.
    It's the "conductor" of the recommendation system.
    """

    def __init__(self):
        self.nutrition_calc = NutritionCalculator()
        self.meal_filter = MealFilter()
        self.meal_scorer = MealScorer()

    def generate_daily_plan(
        self,
        user: User,
        all_meals: List[Meal],
        target_calories: Optional[int] = None,
        target_macros: Optional[Dict[str, float]] = None
    ) -> Dict:
        """
        Generate a single day's meal plan.

        Strategy (Greedy Algorithm):
        1. Calculate nutritional targets (if not provided)
        2. Filter by hard constraints (allergies, diet)
        3. Split calories across meal slots
        4. For each slot:
           a. Filter to meal type
           b. Score remaining meals
           c. Select highest-scored meal
           d. Mark as used (for variety)
        5. Calculate totals and accuracy

        Why greedy works here:
        - Local optimization (per meal slot) is reasonable
        - Constraints are handled separately
        - Fast (O(N*M) where N=slots, M=meals)
        - "Good enough" results in practice

        Args:
            user: User object with profile data
            all_meals: All available meals
            target_calories: Optional override (calculated if not provided)
            target_macros: Optional override (calculated if not provided)

        Returns:
            Dict with meal plan structure
        """
        # Step 1: Calculate targets if not provided
        if target_calories is None or target_macros is None:
            bmr = self.nutrition_calc.calculate_bmr(
                user.weight_kg,
                user.height_cm,
                user.age,
                user.gender.value
            )
            tdee = self.nutrition_calc.calculate_tdee(bmr, user.activity_level.value)
            target_calories = self.nutrition_calc.calculate_target_calories(
                tdee,
                user.health_goal.value
            )
            target_macros = self.nutrition_calc.calculate_macro_split(user.health_goal.value)

        # Step 2: Filter by hard constraints
        user_allergies = [allergy.name for allergy in user.allergies]
        user_prefs = [pref.name for pref in user.dietary_preferences]

        suitable_meals = self.meal_filter.apply_all_filters(
            all_meals,
            dietary_preferences=user_prefs,
            allergies=user_allergies
        )

        if len(suitable_meals) < 4:
            # Not enough meals to create a plan
            return {
                'error': 'Insufficient meals matching user preferences',
                'available_meals': len(suitable_meals),
                'required_meals': 4
            }

        # Step 3: Define meal slots with calorie distribution
        # Real-world consideration: Breakfast typically smaller, dinner larger
        # These are rough guidelines, not strict rules
        meal_slots = {
            'breakfast': {
                'type': 'breakfast',
                'calories': target_calories * 0.25  # 25% of daily calories
            },
            'lunch': {
                'type': 'lunch',
                'calories': target_calories * 0.35  # 35% of daily calories
            },
            'dinner': {
                'type': 'dinner',
                'calories': target_calories * 0.30  # 30% of daily calories
            },
            'snack': {
                'type': 'snack',
                'calories': target_calories * 0.10  # 10% of daily calories
            }
        }

        # Step 4: Select meals for each slot
        selected_meals = {}
        used_meal_ids = set()

        for slot_name, slot_config in meal_slots.items():
            # Filter to this meal type
            slot_meals = self.meal_filter.filter_by_meal_type(
                suitable_meals,
                slot_config['type']
            )

            # Remove already used meals (variety)
            slot_meals = self.meal_filter.remove_used_meals(slot_meals, used_meal_ids)

            if not slot_meals:
                # Fallback: allow reuse if necessary
                slot_meals = self.meal_filter.filter_by_meal_type(
                    suitable_meals,
                    slot_config['type']
                )

            if not slot_meals:
                # Still no meals? Skip this slot
                continue

            # Score meals for this slot
            scored = self.meal_scorer.score_meals(
                slot_meals,
                slot_config['calories'],
                target_macros
            )

            # Select top-scored meal
            if scored:
                best_meal, score = scored[0]
                selected_meals[slot_name] = {
                    'meal': best_meal,
                    'meal_id': best_meal.id,
                    'meal_name': best_meal.name,
                    'meal_type': best_meal.meal_type.value,
                    'score': round(score, 3),
                    'target_calories': round(slot_config['calories'], 1),
                    'actual_calories': round(best_meal.calories, 1),
                    'protein_g': round(best_meal.protein_g, 1),
                    'carbs_g': round(best_meal.carbs_g, 1),
                    'fat_g': round(best_meal.fat_g, 1),
                    'fiber_g': round(best_meal.fiber_g, 1) if best_meal.fiber_g else 0
                }
                used_meal_ids.add(best_meal.id)

        # Step 5: Calculate totals
        total_calories = sum(m['actual_calories'] for m in selected_meals.values())
        total_protein = sum(m['protein_g'] for m in selected_meals.values())
        total_carbs = sum(m['carbs_g'] for m in selected_meals.values())
        total_fat = sum(m['fat_g'] for m in selected_meals.values())
        total_fiber = sum(m['fiber_g'] for m in selected_meals.values())

        # Calculate target macros in grams
        target_protein_g = self.nutrition_calc.calories_to_grams(
            target_calories,
            target_macros['protein'],
            'protein'
        )
        target_carbs_g = self.nutrition_calc.calories_to_grams(
            target_calories,
            target_macros['carbs'],
            'carbs'
        )
        target_fat_g = self.nutrition_calc.calories_to_grams(
            target_calories,
            target_macros['fat'],
            'fat'
        )

        # Calculate accuracy (percentage difference from targets)
        cal_accuracy = 100 * (1 - abs(total_calories - target_calories) / target_calories) if target_calories > 0 else 0
        protein_accuracy = 100 * (1 - abs(total_protein - target_protein_g) / target_protein_g) if target_protein_g > 0 else 0
        carbs_accuracy = 100 * (1 - abs(total_carbs - target_carbs_g) / target_carbs_g) if target_carbs_g > 0 else 0
        fat_accuracy = 100 * (1 - abs(total_fat - target_fat_g) / target_fat_g) if target_fat_g > 0 else 0

        return {
            'meals': selected_meals,
            'totals': {
                'calories': round(total_calories, 1),
                'protein_g': round(total_protein, 1),
                'carbs_g': round(total_carbs, 1),
                'fat_g': round(total_fat, 1),
                'fiber_g': round(total_fiber, 1)
            },
            'targets': {
                'calories': target_calories,
                'protein_g': round(target_protein_g, 1),
                'carbs_g': round(target_carbs_g, 1),
                'fat_g': round(target_fat_g, 1)
            },
            'accuracy': {
                'calories': round(max(0, cal_accuracy), 1),
                'protein': round(max(0, protein_accuracy), 1),
                'carbs': round(max(0, carbs_accuracy), 1),
                'fat': round(max(0, fat_accuracy), 1)
            }
        }

    def generate_weekly_plan(
        self,
        user: User,
        all_meals: List[Meal],
        start_date: Optional[date] = None
    ) -> List[Dict]:
        """
        Generate 7-day meal plan.

        Additional complexity: Maximize variety across week.
        Strategy: Track meals used this week, avoid repeats.

        Args:
            user: User object
            all_meals: All available meals
            start_date: Starting date (defaults to today)

        Returns:
            List of 7 daily plans
        """
        if start_date is None:
            start_date = date.today()

        # Calculate targets once (same for all days)
        bmr = self.nutrition_calc.calculate_bmr(
            user.weight_kg,
            user.height_cm,
            user.age,
            user.gender.value
        )
        tdee = self.nutrition_calc.calculate_tdee(bmr, user.activity_level.value)
        target_calories = self.nutrition_calc.calculate_target_calories(
            tdee,
            user.health_goal.value
        )
        target_macros = self.nutrition_calc.calculate_macro_split(user.health_goal.value)

        weekly_plan = []
        used_meals_this_week = set()

        for day_offset in range(7):
            plan_date = start_date + timedelta(days=day_offset)

            # Filter out meals used earlier this week
            available_meals = [
                meal for meal in all_meals
                if meal.id not in used_meals_this_week
            ]

            # If running low on meals, reset (allow some repeats)
            if len(available_meals) < 10:
                used_meals_this_week.clear()
                available_meals = all_meals

            # Generate daily plan
            daily_plan = self.generate_daily_plan(
                user,
                available_meals,
                target_calories,
                target_macros
            )

            # Track used meals
            if 'meals' in daily_plan:
                for slot_data in daily_plan['meals'].values():
                    if 'meal_id' in slot_data:
                        used_meals_this_week.add(slot_data['meal_id'])

            # Add to weekly plan
            weekly_plan.append({
                'day': day_offset + 1,
                'date': plan_date.isoformat(),
                'plan': daily_plan
            })

        return weekly_plan
