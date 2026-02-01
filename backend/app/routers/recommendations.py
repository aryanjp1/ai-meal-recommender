"""
Recommendation API routes.

This is the core functionality - generating personalized meal plans.

Endpoints:
- GET /recommendations/daily/{user_id} - Get daily meal plan
- GET /recommendations/weekly/{user_id} - Get weekly meal plan
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from ..dependencies import get_db
from ..services.recommendation_service import RecommendationService
from ..schemas.recommendation import DailyPlanResponse, WeeklyPlanResponse

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/daily/{user_id}", response_model=DailyPlanResponse)
def get_daily_recommendation(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Generate personalized daily meal plan for a user.

    This is the main recommendation endpoint.

    Process:
    1. Fetch user profile
    2. Calculate nutritional targets (BMR, TDEE, macros)
    3. Filter meals by user's dietary restrictions
    4. Score meals using ML algorithm
    5. Select optimal combination
    6. Return complete meal plan

    Returns:
    - Breakfast, lunch, dinner, and snack
    - Nutritional totals and targets
    - Accuracy metrics
    """
    service = RecommendationService(db)

    try:
        result = service.get_daily_recommendation(user_id)
        return result
    except ValueError as e:
        # Business logic errors (user not found, incomplete profile, etc.)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        # Unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating recommendation: {str(e)}"
        )


@router.get("/weekly/{user_id}", response_model=WeeklyPlanResponse)
def get_weekly_recommendation(
    user_id: int,
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Generate personalized weekly meal plan for a user.

    Generates 7 days of meal plans with variety optimization.

    Args:
        user_id: Database ID of the user
        start_date: Optional start date (defaults to today)

    Returns:
        7-day meal plan with minimal meal repetition
    """
    service = RecommendationService(db)

    # Parse start date if provided
    parsed_date = None
    if start_date:
        try:
            parsed_date = date.fromisoformat(start_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date format. Use YYYY-MM-DD"
            )

    try:
        result = service.get_weekly_recommendation(user_id, parsed_date)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating weekly recommendation: {str(e)}"
        )


@router.get("/meal-details/{meal_id}")
def get_meal_details(
    meal_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific meal.

    Includes ingredients, allergens, and complete nutritional data.
    Useful for "tell me more" functionality in frontend.
    """
    service = RecommendationService(db)

    try:
        result = service.get_meal_details(meal_id)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
