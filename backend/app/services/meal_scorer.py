"""
Meal scoring service using ML techniques.

This is the AI/ML component of the recommendation system.

Approach: Content-based filtering using cosine similarity.

Why content-based?
- We have meal features (nutritional data)
- No user history (cold start problem)
- No collaborative data (user-item matrix)
- Explainable (can show WHY meal was recommended)

Why cosine similarity?
- Standard in content-based recommendation systems
- Scale-invariant (works with different feature ranges)
- Fast to compute
- Interpretable: 1.0 = perfect match, 0 = orthogonal

Alternative approaches considered but rejected:
- Collaborative filtering: No user-item interaction data
- Deep learning: Overkill, no data, harder to explain
- Matrix factorization: Same issue, no interaction matrix
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Tuple, Dict
from ..models.meal import Meal


class MealScorer:
    """
    Scores meals based on how well they fit user's nutritional targets.

    Uses feature engineering + cosine similarity.
    """

    def __init__(self):
        """
        Initialize scorer with feature weights.

        These weights determine importance of different features.
        In production, these would be tuned through A/B testing.

        Current weights based on domain knowledge:
        - Macro match: Most important (hitting protein/carb/fat targets)
        - Calorie match: Important but secondary to macros
        - Fiber: Health factor (bonus points)
        - Prep time: Convenience factor
        """
        self.feature_weights = {
            'macro_match': 0.5,
            'calorie_match': 0.3,
            'fiber': 0.1,
            'prep_time': 0.1
        }

    def create_meal_feature_vector(
        self,
        meal: Meal,
        target_calories: float,
        target_macros: Dict[str, float]
    ) -> np.ndarray:
        """
        Convert meal to feature vector for ML scoring.

        Features (all normalized to 0-1 scale):
        1. Protein ratio (meal's protein% vs target protein%)
        2. Carbs ratio (meal's carbs% vs target carbs%)
        3. Fat ratio (meal's fat% vs target fat%)
        4. Calorie density score
        5. Fiber score (normalized, higher is better)
        6. Prep time score (inverse: faster is better)

        Why these features?
        - Macros: Core nutrition matching
        - Calories: Overall energy balance
        - Fiber: Health indicator
        - Prep time: Practical consideration

        Normalization is critical for cosine similarity to work correctly.

        Args:
            meal: Meal object
            target_calories: Target calories for this meal slot
            target_macros: Dict with 'protein', 'carbs', 'fat' percentages

        Returns:
            numpy array of features
        """
        # Calculate meal's macro ratios
        total_calories = meal.calories if meal.calories > 0 else 1  # Avoid division by zero

        # Macro percentages (protein and carbs are 4 cal/g, fat is 9 cal/g)
        protein_cals = meal.protein_g * 4
        carbs_cals = meal.carbs_g * 4
        fat_cals = meal.fat_g * 9
        total_macro_cals = protein_cals + carbs_cals + fat_cals

        if total_macro_cals > 0:
            protein_ratio = protein_cals / total_macro_cals
            carbs_ratio = carbs_cals / total_macro_cals
            fat_ratio = fat_cals / total_macro_cals
        else:
            protein_ratio = carbs_ratio = fat_ratio = 0

        # Calorie density: how close is meal to target calories?
        # Use inverse of absolute percentage difference
        # Perfect match = 1.0, way off = 0.0
        if target_calories > 0:
            cal_diff_pct = abs(meal.calories - target_calories) / target_calories
            calorie_score = max(0, 1.0 - cal_diff_pct)
        else:
            calorie_score = 0.5

        # Fiber score: normalized to 0-1
        # Assume 10g fiber = perfect score (high but achievable)
        fiber_score = min(meal.fiber_g / 10.0, 1.0) if meal.fiber_g else 0.3

        # Prep time score: faster is better
        # Inverse normalized: 0 minutes = 1.0, 120+ minutes = 0.0
        if meal.prep_time_minutes is not None:
            prep_time_score = max(0, 1.0 - (meal.prep_time_minutes / 120.0))
        else:
            prep_time_score = 0.5  # Neutral if unknown

        # Construct feature vector
        features = np.array([
            protein_ratio,
            carbs_ratio,
            fat_ratio,
            calorie_score,
            fiber_score,
            prep_time_score
        ], dtype=np.float64)

        return features

    def create_target_feature_vector(
        self,
        target_calories: float,
        target_macros: Dict[str, float]
    ) -> np.ndarray:
        """
        Create ideal feature vector based on targets.

        This represents the "perfect meal" for this slot.
        We'll score meals by similarity to this ideal.

        Args:
            target_calories: Target calories for this meal
            target_macros: Dict with 'protein', 'carbs', 'fat' percentages

        Returns:
            numpy array of ideal features
        """
        # Target macro ratios (already percentages)
        protein_ratio = target_macros.get('protein', 0.25)
        carbs_ratio = target_macros.get('carbs', 0.45)
        fat_ratio = target_macros.get('fat', 0.30)

        # Perfect calorie match
        calorie_score = 1.0

        # Ideal fiber (prefer high)
        fiber_score = 0.7

        # Ideal prep time (prefer quick)
        prep_time_score = 0.8

        features = np.array([
            protein_ratio,
            carbs_ratio,
            fat_ratio,
            calorie_score,
            fiber_score,
            prep_time_score
        ], dtype=np.float64)

        return features

    def score_meal(
        self,
        meal: Meal,
        target_calories: float,
        target_macros: Dict[str, float]
    ) -> float:
        """
        Score a single meal using cosine similarity.

        Args:
            meal: Meal object to score
            target_calories: Target calories for this meal slot
            target_macros: Target macro percentages

        Returns:
            Similarity score (0 to 1, higher is better)
        """
        meal_vec = self.create_meal_feature_vector(meal, target_calories, target_macros)
        target_vec = self.create_target_feature_vector(target_calories, target_macros)

        # Reshape for sklearn (needs 2D arrays)
        meal_vec = meal_vec.reshape(1, -1)
        target_vec = target_vec.reshape(1, -1)

        # Compute cosine similarity
        similarity = cosine_similarity(meal_vec, target_vec)[0][0]

        # Ensure score is in [0, 1] range
        # (cosine similarity can theoretically be negative, though unlikely here)
        score = max(0.0, min(1.0, float(similarity)))

        return score

    def score_meals(
        self,
        meals: List[Meal],
        target_calories: float,
        target_macros: Dict[str, float]
    ) -> List[Tuple[Meal, float]]:
        """
        Score all meals and return sorted by score.

        This is the main method used by the meal plan generator.

        Args:
            meals: List of Meal objects to score
            target_calories: Target calories for this meal slot
            target_macros: Target macro percentages

        Returns:
            List of (meal, score) tuples, sorted by score (highest first)
        """
        if not meals:
            return []

        scored_meals = []
        for meal in meals:
            score = self.score_meal(meal, target_calories, target_macros)
            scored_meals.append((meal, score))

        # Sort by score (descending)
        scored_meals.sort(key=lambda x: x[1], reverse=True)

        return scored_meals

    def explain_score(
        self,
        meal: Meal,
        target_calories: float,
        target_macros: Dict[str, float]
    ) -> Dict[str, any]:
        """
        Explain why a meal received its score.

        This is for transparency and debugging.
        Real production systems need explainability.

        Args:
            meal: Meal object
            target_calories: Target calories
            target_macros: Target macros

        Returns:
            Dict with score breakdown
        """
        meal_vec = self.create_meal_feature_vector(meal, target_calories, target_macros)
        target_vec = self.create_target_feature_vector(target_calories, target_macros)

        feature_names = [
            'protein_ratio',
            'carbs_ratio',
            'fat_ratio',
            'calorie_match',
            'fiber',
            'prep_time'
        ]

        explanation = {
            'meal_name': meal.name,
            'overall_score': self.score_meal(meal, target_calories, target_macros),
            'features': {}
        }

        for i, name in enumerate(feature_names):
            explanation['features'][name] = {
                'meal_value': float(meal_vec[i]),
                'target_value': float(target_vec[i]),
                'difference': abs(float(meal_vec[i] - target_vec[i]))
            }

        return explanation
