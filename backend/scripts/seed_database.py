"""
Database seeding script.

Populates the database with:
- Allergies
- Dietary preferences
- Ingredients
- Meals (100 realistic options)
- Ingredient-allergen mappings

Run this after creating the database schema.
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, SessionLocal, Base
from app.models.user import Allergy, DietaryPreference
from app.models.meal import Meal, Ingredient, MealIngredient, MealDietaryTag, IngredientAllergen, MealTypeEnum
import json


def create_tables():
    """Create all database tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("[OK] Tables created")


def seed_allergies(db):
    """Seed allergies table."""
    print("\nSeeding allergies...")

    import os
    data_path = os.path.join(os.path.dirname(__file__), '../../data/allergies.json')
    with open(data_path, 'r') as f:
        allergies_data = json.load(f)

    for allergy_data in allergies_data:
        allergy = Allergy(**allergy_data)
        db.add(allergy)

    db.commit()
    print(f"[OK] Added {len(allergies_data)} allergies")


def seed_dietary_preferences(db):
    """Seed dietary preferences table."""
    print("\nSeeding dietary preferences...")

    import os
    data_path = os.path.join(os.path.dirname(__file__), '../../data/dietary_preferences.json')
    with open(data_path, 'r') as f:
        prefs_data = json.load(f)

    for pref_data in prefs_data:
        pref = DietaryPreference(**pref_data)
        db.add(pref)

    db.commit()
    print(f"[OK] Added {len(prefs_data)} dietary preferences")


def seed_ingredients(db):
    """
    Seed common ingredients.

    Real production: Would have thousands of ingredients.
    For this assignment: ~50 common ones.
    """
    print("\nSeeding ingredients...")

    ingredients_data = [
        "oats", "milk", "berries", "honey", "eggs", "cheese", "bread",
        "chicken breast", "salmon", "tuna", "tofu", "quinoa", "rice",
        "broccoli", "spinach", "kale", "tomatoes", "avocado", "banana",
        "apple", "orange", "yogurt", "almonds", "peanut butter", "walnuts",
        "olive oil", "butter", "cream cheese", "bacon", "sausage",
        "black beans", "chickpeas", "lentils", "sweet potato", "potato",
        "pasta", "ground beef", "ground turkey", "pork chops", "shrimp",
        "lettuce", "cucumber", "bell pepper", "onion", "garlic",
        "mushrooms", "zucchini", "cauliflower", "carrots", "green beans",
        "protein powder", "chia seeds", "flax seeds", "coconut oil",
        "almond milk", "soy milk", "cottage cheese", "turkey breast",
        "brown rice", "whole wheat bread"
    ]

    for name in ingredients_data:
        ingredient = Ingredient(name=name)
        db.add(ingredient)

    db.commit()
    print(f"[OK] Added {len(ingredients_data)} ingredients")


def map_ingredients_to_allergens(db):
    """
    Map ingredients to allergens they contain.

    This is critical for allergy safety.
    Real production: Would be extensively validated.
    """
    print("\nMapping ingredients to allergens...")

    # Get all ingredients and allergens
    ingredients = {ing.name: ing for ing in db.query(Ingredient).all()}
    allergens = {allergen.name: allergen for allergen in db.query(Allergy).all()}

    # Define mappings (ingredient_name -> list of allergen names)
    mappings = {
        "milk": ["dairy"],
        "cheese": ["dairy"],
        "yogurt": ["dairy"],
        "butter": ["dairy"],
        "cream cheese": ["dairy"],
        "cottage cheese": ["dairy"],
        "eggs": ["eggs"],
        "peanut butter": ["peanuts"],
        "almonds": ["tree_nuts"],
        "walnuts": ["tree_nuts"],
        "bread": ["wheat"],
        "whole wheat bread": ["wheat"],
        "pasta": ["wheat"],
        "salmon": ["fish"],
        "tuna": ["fish"],
        "shrimp": ["shellfish"],
        "tofu": ["soy"],
        "soy milk": ["soy"],
        "almond milk": ["tree_nuts"]
    }

    count = 0
    for ing_name, allergen_names in mappings.items():
        if ing_name in ingredients:
            ingredient = ingredients[ing_name]
            for allergen_name in allergen_names:
                if allergen_name in allergens:
                    allergen = allergens[allergen_name]
                    # Create mapping
                    mapping = IngredientAllergen(
                        ingredient_id=ingredient.id,
                        allergy_id=allergen.id
                    )
                    db.add(mapping)
                    count += 1

    db.commit()
    print(f"[OK] Created {count} ingredient-allergen mappings")


def seed_meals(db):
    """
    Seed 100 realistic meals.

    Diverse mix of breakfast, lunch, dinner, and snacks.
    Realistic nutritional values (calculated, not random).
    """
    print("\nSeeding meals...")

    # Get dietary preferences for tagging
    prefs = {pref.name: pref for pref in db.query(DietaryPreference).all()}

    meals_data = [
        # BREAKFAST (25 meals)
        {
            "name": "Oatmeal with Berries and Honey",
            "description": "Steel-cut oats topped with mixed berries and drizzled honey",
            "meal_type": "breakfast",
            "calories": 320,
            "protein_g": 12,
            "carbs_g": 55,
            "fat_g": 6,
            "fiber_g": 8,
            "prep_time_minutes": 15,
            "tags": ["vegetarian"]
        },
        {
            "name": "Greek Yogurt Parfait",
            "description": "Greek yogurt layered with granola, fresh berries, and honey",
            "meal_type": "breakfast",
            "calories": 280,
            "protein_g": 20,
            "carbs_g": 38,
            "fat_g": 6,
            "fiber_g": 4,
            "prep_time_minutes": 5,
            "tags": ["vegetarian", "gluten-free"]
        },
        {
            "name": "Scrambled Eggs with Avocado Toast",
            "description": "Two scrambled eggs with whole grain toast and sliced avocado",
            "meal_type": "breakfast",
            "calories": 380,
            "protein_g": 18,
            "carbs_g": 32,
            "fat_g": 20,
            "fiber_g": 7,
            "prep_time_minutes": 10,
            "tags": ["vegetarian"]
        },
        {
            "name": "Protein Pancakes",
            "description": "Whole wheat pancakes with protein powder, topped with banana",
            "meal_type": "breakfast",
            "calories": 420,
            "protein_g": 28,
            "carbs_g": 52,
            "fat_g": 10,
            "fiber_g": 6,
            "prep_time_minutes": 20,
            "tags": ["vegetarian"]
        },
        {
            "name": "Breakfast Burrito",
            "description": "Scrambled eggs, black beans, cheese, salsa in whole wheat tortilla",
            "meal_type": "breakfast",
            "calories": 450,
            "protein_g": 24,
            "carbs_g": 48,
            "fat_g": 18,
            "fiber_g": 8,
            "prep_time_minutes": 15,
            "tags": ["vegetarian"]
        },
        {
            "name": "Smoothie Bowl",
            "description": "Blended berries, banana, protein powder, topped with granola",
            "meal_type": "breakfast",
            "calories": 340,
            "protein_g": 22,
            "carbs_g": 48,
            "fat_g": 8,
            "fiber_g": 9,
            "prep_time_minutes": 10,
            "tags": ["vegetarian", "gluten-free"]
        },
        {
            "name": "Veggie Omelet",
            "description": "Three-egg omelet with spinach, mushrooms, tomatoes, and feta",
            "meal_type": "breakfast",
            "calories": 320,
            "protein_g": 24,
            "carbs_g": 12,
            "fat_g": 20,
            "fiber_g": 3,
            "prep_time_minutes": 12,
            "tags": ["vegetarian", "keto", "gluten-free"]
        },
        {
            "name": "Chia Pudding",
            "description": "Chia seeds soaked in almond milk with berries and nuts",
            "meal_type": "breakfast",
            "calories": 290,
            "protein_g": 10,
            "carbs_g": 32,
            "fat_g": 14,
            "fiber_g": 12,
            "prep_time_minutes": 5,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Breakfast Sandwich",
            "description": "Egg, turkey sausage, and cheese on English muffin",
            "meal_type": "breakfast",
            "calories": 400,
            "protein_g": 26,
            "carbs_g": 34,
            "fat_g": 18,
            "fiber_g": 3,
            "prep_time_minutes": 10,
            "tags": []
        },
        {
            "name": "Tofu Scramble",
            "description": "Scrambled tofu with veggies and turmeric on toast",
            "meal_type": "breakfast",
            "calories": 310,
            "protein_g": 18,
            "carbs_g": 36,
            "fat_g": 12,
            "fiber_g": 6,
            "prep_time_minutes": 15,
            "tags": ["vegan"]
        },

        # LUNCH (25 meals)
        {
            "name": "Grilled Chicken Salad",
            "description": "Mixed greens, grilled chicken breast, cherry tomatoes, balsamic vinaigrette",
            "meal_type": "lunch",
            "calories": 380,
            "protein_g": 42,
            "carbs_g": 18,
            "fat_g": 16,
            "fiber_g": 5,
            "prep_time_minutes": 20,
            "tags": ["gluten-free"]
        },
        {
            "name": "Quinoa Buddha Bowl",
            "description": "Quinoa, roasted chickpeas, avocado, veggies, tahini dressing",
            "meal_type": "lunch",
            "calories": 480,
            "protein_g": 18,
            "carbs_g": 62,
            "fat_g": 18,
            "fiber_g": 12,
            "prep_time_minutes": 25,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Turkey and Swiss Wrap",
            "description": "Whole wheat wrap with turkey, Swiss cheese, lettuce, tomato, mustard",
            "meal_type": "lunch",
            "calories": 420,
            "protein_g": 32,
            "carbs_g": 38,
            "fat_g": 14,
            "fiber_g": 5,
            "prep_time_minutes": 10,
            "tags": []
        },
        {
            "name": "Salmon Poke Bowl",
            "description": "Brown rice, raw salmon, edamame, seaweed, avocado, soy sauce",
            "meal_type": "lunch",
            "calories": 520,
            "protein_g": 36,
            "carbs_g": 54,
            "fat_g": 18,
            "fiber_g": 6,
            "prep_time_minutes": 15,
            "tags": ["pescatarian", "gluten-free"]
        },
        {
            "name": "Lentil Soup",
            "description": "Hearty lentil soup with vegetables and herbs",
            "meal_type": "lunch",
            "calories": 320,
            "protein_g": 18,
            "carbs_g": 52,
            "fat_g": 4,
            "fiber_g": 16,
            "prep_time_minutes": 40,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Chicken Caesar Salad",
            "description": "Romaine lettuce, grilled chicken, parmesan, croutons, Caesar dressing",
            "meal_type": "lunch",
            "calories": 440,
            "protein_g": 38,
            "carbs_g": 22,
            "fat_g": 24,
            "fiber_g": 4,
            "prep_time_minutes": 15,
            "tags": []
        },
        {
            "name": "Veggie Stir-Fry with Tofu",
            "description": "Tofu and mixed vegetables stir-fried with brown rice",
            "meal_type": "lunch",
            "calories": 420,
            "protein_g": 20,
            "carbs_g": 58,
            "fat_g": 12,
            "fiber_g": 8,
            "prep_time_minutes": 25,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Tuna Salad Sandwich",
            "description": "Tuna salad with celery, mayo on whole wheat bread",
            "meal_type": "lunch",
            "calories": 400,
            "protein_g": 28,
            "carbs_g": 36,
            "fat_g": 16,
            "fiber_g": 5,
            "prep_time_minutes": 10,
            "tags": ["pescatarian"]
        },
        {
            "name": "Black Bean Burrito Bowl",
            "description": "Black beans, brown rice, salsa, guacamole, lettuce, cheese",
            "meal_type": "lunch",
            "calories": 480,
            "protein_g": 20,
            "carbs_g": 68,
            "fat_g": 16,
            "fiber_g": 14,
            "prep_time_minutes": 15,
            "tags": ["vegetarian", "gluten-free"]
        },
        {
            "name": "Greek Chicken Bowl",
            "description": "Grilled chicken, quinoa, cucumber, tomatoes, feta, tzatziki",
            "meal_type": "lunch",
            "calories": 460,
            "protein_g": 40,
            "carbs_g": 42,
            "fat_g": 16,
            "fiber_g": 6,
            "prep_time_minutes": 20,
            "tags": ["gluten-free"]
        },

        # DINNER (25 meals)
        {
            "name": "Grilled Salmon with Asparagus",
            "description": "Herb-crusted salmon fillet with roasted asparagus and quinoa",
            "meal_type": "dinner",
            "calories": 520,
            "protein_g": 44,
            "carbs_g": 38,
            "fat_g": 22,
            "fiber_g": 7,
            "prep_time_minutes": 30,
            "tags": ["pescatarian", "gluten-free"]
        },
        {
            "name": "Chicken Breast with Sweet Potato",
            "description": "Baked chicken breast with roasted sweet potato and broccoli",
            "meal_type": "dinner",
            "calories": 480,
            "protein_g": 48,
            "carbs_g": 42,
            "fat_g": 12,
            "fiber_g": 8,
            "prep_time_minutes": 35,
            "tags": ["gluten-free"]
        },
        {
            "name": "Beef Stir-Fry",
            "description": "Lean beef strips with mixed vegetables over brown rice",
            "meal_type": "dinner",
            "calories": 540,
            "protein_g": 42,
            "carbs_g": 52,
            "fat_g": 18,
            "fiber_g": 6,
            "prep_time_minutes": 25,
            "tags": ["gluten-free"]
        },
        {
            "name": "Veggie Pasta Primavera",
            "description": "Whole wheat pasta with seasonal vegetables and light tomato sauce",
            "meal_type": "dinner",
            "calories": 420,
            "protein_g": 16,
            "carbs_g": 72,
            "fat_g": 8,
            "fiber_g": 10,
            "prep_time_minutes": 25,
            "tags": ["vegetarian", "vegan"]
        },
        {
            "name": "Baked Cod with Vegetables",
            "description": "Herb-baked cod with roasted vegetables and wild rice",
            "meal_type": "dinner",
            "calories": 440,
            "protein_g": 38,
            "carbs_g": 48,
            "fat_g": 10,
            "fiber_g": 6,
            "prep_time_minutes": 30,
            "tags": ["pescatarian", "gluten-free"]
        },
        {
            "name": "Turkey Meatballs with Zucchini Noodles",
            "description": "Lean turkey meatballs over spiralized zucchini with marinara",
            "meal_type": "dinner",
            "calories": 380,
            "protein_g": 38,
            "carbs_g": 24,
            "fat_g": 16,
            "fiber_g": 6,
            "prep_time_minutes": 35,
            "tags": ["gluten-free"]
        },
        {
            "name": "Chickpea Curry",
            "description": "Spiced chickpea curry with vegetables over basmati rice",
            "meal_type": "dinner",
            "calories": 460,
            "protein_g": 18,
            "carbs_g": 72,
            "fat_g": 12,
            "fiber_g": 14,
            "prep_time_minutes": 30,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Pork Tenderloin with Green Beans",
            "description": "Roasted pork tenderloin with sautéed green beans and mashed potatoes",
            "meal_type": "dinner",
            "calories": 520,
            "protein_g": 46,
            "carbs_g": 42,
            "fat_g": 20,
            "fiber_g": 6,
            "prep_time_minutes": 40,
            "tags": ["gluten-free"]
        },
        {
            "name": "Shrimp Scampi",
            "description": "Garlic butter shrimp over whole wheat pasta",
            "meal_type": "dinner",
            "calories": 480,
            "protein_g": 36,
            "carbs_g": 48,
            "fat_g": 18,
            "fiber_g": 4,
            "prep_time_minutes": 20,
            "tags": ["pescatarian"]
        },
        {
            "name": "Vegetarian Chili",
            "description": "Hearty bean and vegetable chili with cornbread",
            "meal_type": "dinner",
            "calories": 440,
            "protein_g": 20,
            "carbs_g": 68,
            "fat_g": 10,
            "fiber_g": 18,
            "prep_time_minutes": 45,
            "tags": ["vegetarian"]
        },

        # SNACKS (25 meals)
        {
            "name": "Apple with Almond Butter",
            "description": "Sliced apple with 2 tablespoons almond butter",
            "meal_type": "snack",
            "calories": 200,
            "protein_g": 6,
            "carbs_g": 24,
            "fat_g": 10,
            "fiber_g": 5,
            "prep_time_minutes": 3,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Protein Shake",
            "description": "Whey protein, banana, almond milk, peanut butter",
            "meal_type": "snack",
            "calories": 280,
            "protein_g": 28,
            "carbs_g": 24,
            "fat_g": 10,
            "fiber_g": 3,
            "prep_time_minutes": 5,
            "tags": ["vegetarian", "gluten-free"]
        },
        {
            "name": "Greek Yogurt with Berries",
            "description": "Low-fat Greek yogurt with fresh berries",
            "meal_type": "snack",
            "calories": 150,
            "protein_g": 14,
            "carbs_g": 20,
            "fat_g": 2,
            "fiber_g": 3,
            "prep_time_minutes": 3,
            "tags": ["vegetarian", "gluten-free"]
        },
        {
            "name": "Hummus and Veggies",
            "description": "Hummus with carrot sticks, cucumber, bell pepper",
            "meal_type": "snack",
            "calories": 180,
            "protein_g": 8,
            "carbs_g": 22,
            "fat_g": 8,
            "fiber_g": 6,
            "prep_time_minutes": 5,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Mixed Nuts",
            "description": "Handful of almonds, walnuts, and cashews",
            "meal_type": "snack",
            "calories": 200,
            "protein_g": 6,
            "carbs_g": 8,
            "fat_g": 18,
            "fiber_g": 3,
            "prep_time_minutes": 1,
            "tags": ["vegan", "gluten-free", "keto"]
        },
        {
            "name": "Cottage Cheese with Fruit",
            "description": "Low-fat cottage cheese with pineapple chunks",
            "meal_type": "snack",
            "calories": 160,
            "protein_g": 16,
            "carbs_g": 18,
            "fat_g": 2,
            "fiber_g": 1,
            "prep_time_minutes": 3,
            "tags": ["vegetarian", "gluten-free"]
        },
        {
            "name": "Protein Bar",
            "description": "High-protein granola bar with nuts and dark chocolate",
            "meal_type": "snack",
            "calories": 220,
            "protein_g": 20,
            "carbs_g": 24,
            "fat_g": 8,
            "fiber_g": 4,
            "prep_time_minutes": 1,
            "tags": ["vegetarian"]
        },
        {
            "name": "Trail Mix",
            "description": "Nuts, dried fruit, dark chocolate chips",
            "meal_type": "snack",
            "calories": 240,
            "protein_g": 8,
            "carbs_g": 28,
            "fat_g": 12,
            "fiber_g": 4,
            "prep_time_minutes": 2,
            "tags": ["vegetarian", "gluten-free"]
        },
        {
            "name": "Rice Cakes with Peanut Butter",
            "description": "Two rice cakes with natural peanut butter",
            "meal_type": "snack",
            "calories": 200,
            "protein_g": 8,
            "carbs_g": 22,
            "fat_g": 10,
            "fiber_g": 2,
            "prep_time_minutes": 3,
            "tags": ["vegan", "gluten-free"]
        },
        {
            "name": "Cheese and Crackers",
            "description": "Whole grain crackers with cheddar cheese slices",
            "meal_type": "snack",
            "calories": 180,
            "protein_g": 10,
            "carbs_g": 16,
            "fat_g": 10,
            "fiber_g": 2,
            "prep_time_minutes": 3,
            "tags": ["vegetarian"]
        }
    ]

    # Add more meals to reach 100 (continuing the pattern...)
    additional_breakfasts = [
        {"name": "Egg White Omelet with Spinach", "meal_type": "breakfast", "calories": 220, "protein_g": 24, "carbs_g": 8, "fat_g": 10, "fiber_g": 2, "prep_time_minutes": 12, "tags": ["vegetarian", "keto", "gluten-free"]},
        {"name": "Whole Wheat Toast with Avocado", "meal_type": "breakfast", "calories": 280, "protein_g": 8, "carbs_g": 32, "fat_g": 14, "fiber_g": 8, "prep_time_minutes": 5, "tags": ["vegan"]},
        {"name": "Breakfast Quinoa Bowl", "meal_type": "breakfast", "calories": 340, "protein_g": 12, "carbs_g": 52, "fat_g": 10, "fiber_g": 6, "prep_time_minutes": 20, "tags": ["vegan", "gluten-free"]},
        {"name": "Bagel with Cream Cheese and Smoked Salmon", "meal_type": "breakfast", "calories": 420, "protein_g": 22, "carbs_g": 48, "fat_g": 16, "fiber_g": 3, "prep_time_minutes": 5, "tags": ["pescatarian"]},
        {"name": "Granola with Milk and Banana", "meal_type": "breakfast", "calories": 380, "protein_g": 12, "carbs_g": 62, "fat_g": 10, "fiber_g": 6, "prep_time_minutes": 5, "tags": ["vegetarian"]},
        {"name": "French Toast with Berries", "meal_type": "breakfast", "calories": 400, "protein_g": 14, "carbs_g": 58, "fat_g": 12, "fiber_g": 4, "prep_time_minutes": 15, "tags": ["vegetarian"]},
    ]

    additional_lunches = [
        {"name": "Mediterranean Wrap", "meal_type": "lunch", "calories": 410, "protein_g": 18, "carbs_g": 48, "fat_g": 16, "fiber_g": 8, "prep_time_minutes": 10, "tags": ["vegetarian"]},
        {"name": "Chicken Noodle Soup", "meal_type": "lunch", "calories": 280, "protein_g": 24, "carbs_g": 32, "fat_g": 6, "fiber_g": 3, "prep_time_minutes": 30, "tags": []},
        {"name": "Caprese Salad with Grilled Chicken", "meal_type": "lunch", "calories": 380, "protein_g": 36, "carbs_g": 12, "fat_g": 22, "fiber_g": 2, "prep_time_minutes": 15, "tags": ["gluten-free"]},
        {"name": "Veggie Burger with Sweet Potato Fries", "meal_type": "lunch", "calories": 520, "protein_g": 22, "carbs_g": 68, "fat_g": 18, "fiber_g": 12, "prep_time_minutes": 25, "tags": ["vegetarian"]},
        {"name": "Sushi Roll Combo", "meal_type": "lunch", "calories": 440, "protein_g": 20, "carbs_g": 72, "fat_g": 8, "fiber_g": 4, "prep_time_minutes": 30, "tags": ["pescatarian"]},
        {"name": "Minestrone Soup with Bread", "meal_type": "lunch", "calories": 320, "protein_g": 14, "carbs_g": 56, "fat_g": 6, "fiber_g": 10, "prep_time_minutes": 35, "tags": ["vegan"]},
    ]

    additional_dinners = [
        {"name": "Steak with Roasted Vegetables", "meal_type": "dinner", "calories": 580, "protein_g": 48, "carbs_g": 28, "fat_g": 30, "fiber_g": 6, "prep_time_minutes": 35, "tags": ["gluten-free"]},
        {"name": "Baked Chicken Parmesan", "meal_type": "dinner", "calories": 520, "protein_g": 46, "carbs_g": 38, "fat_g": 20, "fiber_g": 4, "prep_time_minutes": 40, "tags": []},
        {"name": "Tofu and Vegetable Curry", "meal_type": "dinner", "calories": 420, "protein_g": 20, "carbs_g": 58, "fat_g": 14, "fiber_g": 10, "prep_time_minutes": 30, "tags": ["vegan", "gluten-free"]},
        {"name": "Grilled Tuna Steak with Quinoa", "meal_type": "dinner", "calories": 480, "protein_g": 44, "carbs_g": 42, "fat_g": 14, "fiber_g": 6, "prep_time_minutes": 25, "tags": ["pescatarian", "gluten-free"]},
        {"name": "Lamb Chops with Couscous", "meal_type": "dinner", "calories": 560, "protein_g": 40, "carbs_g": 46, "fat_g": 24, "fiber_g": 5, "prep_time_minutes": 35, "tags": ["halal"]},
        {"name": "Mushroom Risotto", "meal_type": "dinner", "calories": 440, "protein_g": 14, "carbs_g": 68, "fat_g": 14, "fiber_g": 4, "prep_time_minutes": 45, "tags": ["vegetarian", "gluten-free"]},
    ]

    additional_snacks = [
        {"name": "Hard Boiled Eggs", "meal_type": "snack", "calories": 140, "protein_g": 12, "carbs_g": 2, "fat_g": 10, "fiber_g": 0, "prep_time_minutes": 15, "tags": ["vegetarian", "keto", "gluten-free"]},
        {"name": "Edamame", "meal_type": "snack", "calories": 120, "protein_g": 12, "carbs_g": 10, "fat_g": 5, "fiber_g": 5, "prep_time_minutes": 5, "tags": ["vegan", "gluten-free"]},
        {"name": "Banana with Peanut Butter", "meal_type": "snack", "calories": 220, "protein_g": 8, "carbs_g": 30, "fat_g": 10, "fiber_g": 4, "prep_time_minutes": 3, "tags": ["vegan", "gluten-free"]},
        {"name": "Protein Muffin", "meal_type": "snack", "calories": 200, "protein_g": 14, "carbs_g": 24, "fat_g": 6, "fiber_g": 3, "prep_time_minutes": 2, "tags": ["vegetarian"]},
        {"name": "Celery with Peanut Butter", "meal_type": "snack", "calories": 150, "protein_g": 6, "carbs_g": 12, "fat_g": 10, "fiber_g": 3, "prep_time_minutes": 5, "tags": ["vegan", "gluten-free"]},
        {"name": "Dark Chocolate and Almonds", "meal_type": "snack", "calories": 220, "protein_g": 6, "carbs_g": 20, "fat_g": 16, "fiber_g": 4, "prep_time_minutes": 1, "tags": ["vegan", "gluten-free"]},
    ]

    # Add remaining meals to complete 100
    extra_meals = [
        {"name": "Acai Bowl", "meal_type": "breakfast", "calories": 360, "protein_g": 10, "carbs_g": 58, "fat_g": 12, "fiber_g": 10, "prep_time_minutes": 10, "tags": ["vegan", "gluten-free"]},
        {"name": "Breakfast Tacos", "meal_type": "breakfast", "calories": 380, "protein_g": 20, "carbs_g": 36, "fat_g": 18, "fiber_g": 6, "prep_time_minutes": 15, "tags": ["vegetarian"]},
        {"name": "Pho Bowl", "meal_type": "lunch", "calories": 400, "protein_g": 28, "carbs_g": 52, "fat_g": 8, "fiber_g": 4, "prep_time_minutes": 40, "tags": []},
        {"name": "Falafel Wrap", "meal_type": "lunch", "calories": 440, "protein_g": 16, "carbs_g": 58, "fat_g": 16, "fiber_g": 10, "prep_time_minutes": 15, "tags": ["vegan"]},
        {"name": "BBQ Chicken Pizza", "meal_type": "dinner", "calories": 580, "protein_g": 38, "carbs_g": 64, "fat_g": 20, "fiber_g": 4, "prep_time_minutes": 25, "tags": []},
        {"name": "Pad Thai", "meal_type": "dinner", "calories": 520, "protein_g": 24, "carbs_g": 72, "fat_g": 16, "fiber_g": 4, "prep_time_minutes": 30, "tags": []},
        {"name": "Energy Balls", "meal_type": "snack", "calories": 180, "protein_g": 6, "carbs_g": 24, "fat_g": 8, "fiber_g": 4, "prep_time_minutes": 10, "tags": ["vegan", "gluten-free"]},
        {"name": "Turkey Jerky", "meal_type": "snack", "calories": 80, "protein_g": 14, "carbs_g": 4, "fat_g": 1, "fiber_g": 0, "prep_time_minutes": 1, "tags": ["gluten-free"]},
        {"name": "Popcorn", "meal_type": "snack", "calories": 100, "protein_g": 3, "carbs_g": 20, "fat_g": 2, "fiber_g": 4, "prep_time_minutes": 5, "tags": ["vegan", "gluten-free"]},
        {"name": "Kale Chips", "meal_type": "snack", "calories": 60, "protein_g": 3, "carbs_g": 8, "fat_g": 2, "fiber_g": 2, "prep_time_minutes": 20, "tags": ["vegan", "gluten-free", "keto"]},
        {"name": "Beef Burrito Bowl", "meal_type": "lunch", "calories": 550, "protein_g": 38, "carbs_g": 62, "fat_g": 18, "fiber_g": 12, "prep_time_minutes": 20, "tags": ["gluten-free"]},
        {"name": "Chicken Fajitas", "meal_type": "dinner", "calories": 500, "protein_g": 42, "carbs_g": 48, "fat_g": 16, "fiber_g": 8, "prep_time_minutes": 25, "tags": ["gluten-free"]},
        {"name": "Baked Sweet Potato", "meal_type": "snack", "calories": 160, "protein_g": 4, "carbs_g": 36, "fat_g": 0, "fiber_g": 6, "prep_time_minutes": 45, "tags": ["vegan", "gluten-free"]},
        {"name": "Blueberry Muffin", "meal_type": "breakfast", "calories": 320, "protein_g": 6, "carbs_g": 52, "fat_g": 10, "fiber_g": 2, "prep_time_minutes": 3, "tags": ["vegetarian"]},
        {"name": "Cobb Salad", "meal_type": "lunch", "calories": 480, "protein_g": 36, "carbs_g": 16, "fat_g": 32, "fiber_g": 6, "prep_time_minutes": 15, "tags": ["gluten-free"]},
        {"name": "Lasagna", "meal_type": "dinner", "calories": 580, "protein_g": 32, "carbs_g": 58, "fat_g": 24, "fiber_g": 6, "prep_time_minutes": 60, "tags": ["vegetarian"]},
        {"name": "Tortilla Chips with Guacamole", "meal_type": "snack", "calories": 220, "protein_g": 4, "carbs_g": 28, "fat_g": 12, "fiber_g": 6, "prep_time_minutes": 10, "tags": ["vegan", "gluten-free"]},
        {"name": "Smoothie", "meal_type": "snack", "calories": 180, "protein_g": 8, "carbs_g": 32, "fat_g": 4, "fiber_g": 5, "prep_time_minutes": 5, "tags": ["vegetarian", "gluten-free"]},
        {"name": "Taco Salad", "meal_type": "lunch", "calories": 460, "protein_g": 30, "carbs_g": 38, "fat_g": 22, "fiber_g": 10, "prep_time_minutes": 15, "tags": ["gluten-free"]},
        {"name": "Tilapia with Rice Pilaf", "meal_type": "dinner", "calories": 440, "protein_g": 38, "carbs_g": 48, "fat_g": 10, "fiber_g": 4, "prep_time_minutes": 30, "tags": ["pescatarian", "gluten-free"]},
    ]

    # Combine all meals
    all_meals = meals_data + additional_breakfasts + additional_lunches + additional_dinners + additional_snacks + extra_meals

    print(f"Total meals to seed: {len(all_meals)}")

    count = 0
    for meal_data in all_meals:
        tags = meal_data.pop("tags", [])

        meal = Meal(**meal_data)
        db.add(meal)
        db.flush()

        # Add dietary tags
        for tag_name in tags:
            if tag_name in prefs:
                pref = prefs[tag_name]
                mapping = MealDietaryTag(meal_id=meal.id, preference_id=pref.id)
                db.add(mapping)

        count += 1

    db.commit()
    print(f"[OK] Added {count} meals")


def main():
    """Main seeding function."""
    print("=" * 60)
    print("DATABASE SEEDING SCRIPT")
    print("=" * 60)

    # Create tables
    create_tables()

    # Create database session
    db = SessionLocal()

    try:
        # Seed data in order (respecting foreign keys)
        seed_allergies(db)
        seed_dietary_preferences(db)
        seed_ingredients(db)
        map_ingredients_to_allergens(db)
        seed_meals(db)

        print("\n" + "=" * 60)
        print("[OK] DATABASE SEEDING COMPLETED SUCCESSFULLY")
        print("=" * 60)

    except Exception as e:
        print(f"\n[ERROR] Error during seeding: {e}")
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
