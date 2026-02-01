"""
User management API routes.

Endpoints:
- POST /users - Create new user
- GET /users/{user_id} - Get user by ID
- PUT /users/{user_id} - Update user
- DELETE /users/{user_id} - Delete user
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..dependencies import get_db
from ..schemas.user import UserCreate, UserUpdate, UserResponse
from ..models.user import User, Allergy, DietaryPreference, UserAllergy, UserDietaryPreference

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user profile.

    Validates data and stores in database.
    Also handles many-to-many relationships (allergies, dietary preferences).
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email {user_data.email} already exists"
        )

    # Create user object
    user = User(
        email=user_data.email,
        name=user_data.name,
        age=user_data.age,
        gender=user_data.gender,
        height_cm=user_data.height_cm,
        weight_kg=user_data.weight_kg,
        activity_level=user_data.activity_level,
        health_goal=user_data.health_goal
    )

    # Add to session (but don't commit yet)
    db.add(user)
    db.flush()  # Get user ID

    # Handle allergies
    for allergy_name in user_data.allergies:
        allergy = db.query(Allergy).filter(Allergy.name == allergy_name).first()
        if allergy:
            user.allergies.append(allergy)

    # Handle dietary preferences
    for pref_name in user_data.dietary_preferences:
        preference = db.query(DietaryPreference).filter(
            DietaryPreference.name == pref_name
        ).first()
        if preference:
            user.dietary_preferences.append(preference)

    # Commit transaction
    db.commit()
    db.refresh(user)

    # Build response (convert enums and relationships)
    response = _build_user_response(user)
    return response


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Get user by ID.

    Returns complete user profile including allergies and preferences.
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )

    return _build_user_response(user)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_data: UserUpdate, db: Session = Depends(get_db)):
    """
    Update user profile.

    Allows partial updates (only provided fields are updated).
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )

    # Update provided fields
    update_data = user_data.model_dump(exclude_unset=True)

    # Handle allergies separately
    if 'allergies' in update_data:
        allergy_names = update_data.pop('allergies')
        user.allergies = []
        for allergy_name in allergy_names:
            allergy = db.query(Allergy).filter(Allergy.name == allergy_name).first()
            if allergy:
                user.allergies.append(allergy)

    # Handle dietary preferences separately
    if 'dietary_preferences' in update_data:
        pref_names = update_data.pop('dietary_preferences')
        user.dietary_preferences = []
        for pref_name in pref_names:
            preference = db.query(DietaryPreference).filter(
                DietaryPreference.name == pref_name
            ).first()
            if preference:
                user.dietary_preferences.append(preference)

    # Update remaining fields
    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return _build_user_response(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Delete user.

    Cascade deletes all related data (meal plans, etc.).
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )

    db.delete(user)
    db.commit()

    return None


def _build_user_response(user: User) -> dict:
    """
    Helper to build user response dict.

    Converts enums and relationships to serializable format.
    """
    return {
        'id': user.id,
        'email': user.email,
        'name': user.name,
        'age': user.age,
        'gender': user.gender.value,
        'height_cm': user.height_cm,
        'weight_kg': user.weight_kg,
        'activity_level': user.activity_level.value,
        'health_goal': user.health_goal.value,
        'dietary_preferences': [pref.name for pref in user.dietary_preferences],
        'allergies': [allergy.name for allergy in user.allergies],
        'created_at': user.created_at.isoformat(),
        'updated_at': user.updated_at.isoformat()
    }
