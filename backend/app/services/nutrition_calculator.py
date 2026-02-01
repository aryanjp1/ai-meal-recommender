"""
Nutrition calculation service.

Implements evidence-based formulas for:
- BMR (Basal Metabolic Rate)
- TDEE (Total Daily Energy Expenditure)
- Target calories based on health goals
- Macronutrient split ratios

All formulas are research-backed and commonly used in fitness/nutrition apps.
"""

from typing import Dict


class NutritionCalculator:
    """
    Encapsulates nutrition science formulas.

    Why static methods?
    - No state needed (pure functions)
    - Easy to test
    - Can be used independently
    """

    @staticmethod
    def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
        """
        Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation.

        This is the number of calories your body burns at rest.

        Why Mifflin-St Jeor?
        - More accurate than Harris-Benedict (1984 vs 1919)
        - Validated for modern populations
        - Standard in nutrition apps (MyFitnessPal, Lose It, etc.)

        Formula:
        Men: BMR = (10 × weight in kg) + (6.25 × height in cm) - (5 × age) + 5
        Women: BMR = (10 × weight in kg) + (6.25 × height in cm) - (5 × age) - 161

        Source: Mifflin et al. (1990) "A new predictive equation for resting
        energy expenditure in healthy individuals" Am J Clin Nutr

        Args:
            weight_kg: Weight in kilograms
            height_cm: Height in centimeters
            age: Age in years
            gender: 'male', 'female', or 'other'

        Returns:
            BMR in calories per day
        """
        if gender == 'male':
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
        elif gender == 'female':
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
        else:
            # For non-binary: use average of male and female formulas
            # This is a practical approach, though not research-backed
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 78

        return round(bmr, 2)

    @staticmethod
    def calculate_tdee(bmr: float, activity_level: str) -> float:
        """
        Calculate Total Daily Energy Expenditure.

        TDEE = BMR × Activity Multiplier

        This represents the total calories burned including activity.

        Activity multipliers based on validated research:
        - Sedentary (little/no exercise): BMR × 1.2
        - Lightly Active (1-3 days/week): BMR × 1.375
        - Moderately Active (3-5 days/week): BMR × 1.55
        - Very Active (6-7 days/week): BMR × 1.725
        - Extra Active (athlete, physical job): BMR × 1.9

        Args:
            bmr: Basal Metabolic Rate (from calculate_bmr)
            activity_level: One of the ActivityLevelEnum values

        Returns:
            TDEE in calories per day
        """
        multipliers = {
            'sedentary': 1.2,
            'lightly_active': 1.375,
            'moderately_active': 1.55,
            'very_active': 1.725,
            'extra_active': 1.9
        }

        multiplier = multipliers.get(activity_level, 1.2)
        tdee = bmr * multiplier

        return round(tdee, 2)

    @staticmethod
    def calculate_target_calories(tdee: float, goal: str) -> int:
        """
        Adjust TDEE based on health goal.

        Guidelines:
        - Weight loss: 500 cal deficit → ~0.5kg/week loss (safe, sustainable)
        - Muscle gain: 300-500 surplus → minimize fat gain while building muscle
        - Maintenance: No adjustment
        - Endurance: Small surplus for recovery

        Why these numbers?
        - 500 cal deficit = ~3500 cal/week = ~0.5kg fat loss (proven safe rate)
        - Larger deficits risk muscle loss and metabolic slowdown
        - Moderate surplus for muscle gain minimizes fat gain

        Safety bounds:
        - Minimum 1200 calories (below is unhealthy for most adults)
        - Maximum 5000 calories (sanity check, prevents errors)

        Real-world consideration: These are liability concerns.
        Recommending dangerously low calories could harm users.

        Args:
            tdee: Total Daily Energy Expenditure
            goal: One of the HealthGoalEnum values

        Returns:
            Target daily calories (integer)
        """
        adjustments = {
            'weight_loss': -500,
            'muscle_gain': 400,
            'maintenance': 0,
            'endurance': 200
        }

        target = tdee + adjustments.get(goal, 0)

        # Safety bounds
        min_calories = 1200
        max_calories = 5000

        # Clamp to safe range
        target = max(min_calories, min(target, max_calories))

        return int(target)

    @staticmethod
    def calculate_macro_split(goal: str) -> Dict[str, float]:
        """
        Calculate macronutrient ratios based on health goal.

        Macros: Protein, Carbs, Fat (as percentages of total calories)

        Research-backed ratios:

        Weight Loss (35/35/30):
        - High protein: preserves muscle during deficit, increases satiety
        - Moderate carbs: provides energy, not too low (sustainability)
        - Moderate fat: hormonal health, vitamin absorption

        Muscle Gain (30/45/25):
        - High protein: muscle protein synthesis
        - High carbs: fuel for workouts, insulin for anabolism
        - Lower fat: make room for protein and carbs

        Maintenance (25/45/30):
        - Balanced approach
        - Standard dietary guidelines

        Endurance (20/55/25):
        - High carbs: primary fuel for endurance activities
        - Moderate protein: recovery
        - Lower fat: prioritize carbs

        Note: These are starting points. Real apps would personalize further
        based on response, preferences, etc.

        Args:
            goal: One of the HealthGoalEnum values

        Returns:
            Dict with keys 'protein', 'carbs', 'fat' (values are decimal percentages)
        """
        splits = {
            'weight_loss': {
                'protein': 0.35,
                'carbs': 0.35,
                'fat': 0.30
            },
            'muscle_gain': {
                'protein': 0.30,
                'carbs': 0.45,
                'fat': 0.25
            },
            'maintenance': {
                'protein': 0.25,
                'carbs': 0.45,
                'fat': 0.30
            },
            'endurance': {
                'protein': 0.20,
                'carbs': 0.55,
                'fat': 0.25
            }
        }

        return splits.get(goal, splits['maintenance'])

    @staticmethod
    def calories_to_grams(calories: float, macro_percentage: float, macro_type: str) -> float:
        """
        Convert calories to grams for a specific macronutrient.

        Caloric values per gram:
        - Protein: 4 calories/gram
        - Carbs: 4 calories/gram
        - Fat: 9 calories/gram

        Example:
        2000 calories, 30% protein
        → 2000 * 0.30 = 600 calories from protein
        → 600 / 4 = 150g protein

        Args:
            calories: Total daily calories
            macro_percentage: Percentage as decimal (e.g., 0.30 for 30%)
            macro_type: 'protein', 'carbs', or 'fat'

        Returns:
            Grams of the macronutrient
        """
        calories_from_macro = calories * macro_percentage

        cals_per_gram = {
            'protein': 4,
            'carbs': 4,
            'fat': 9
        }

        grams = calories_from_macro / cals_per_gram.get(macro_type, 4)

        return round(grams, 1)
