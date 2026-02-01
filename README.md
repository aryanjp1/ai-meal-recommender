#  AI Meal Recommender

A personalized meal recommendation system using AI/ML techniques to generate optimized meal plans based on individual health goals, dietary preferences, and nutritional needs.

##  Overview

This project implements a content-based recommendation system that:
- Calculates personalized nutritional targets (TDEE, macros)
- Uses machine learning (cosine similarity) to score meals
- Generates daily and weekly meal plans
- Respects dietary preferences and allergies
- Provides explainable recommendations

##  Features

- **Personalized Nutrition Calculation**
  - BMR calculation using Mifflin-St Jeor equation
  - TDEE adjustment based on activity level
  - Custom macro splits for different health goals

- **AI-Powered Meal Matching**
  - Content-based filtering using meal nutritional profiles
  - ML scoring with scikit-learn cosine similarity
  - Feature engineering (macros, calories, fiber, prep time)

- **Smart Constraints**
  - Ingredient-level allergy checking
  - Dietary preference filtering (vegan, keto, gluten-free, etc.)
  - Meal variety optimization

- **User-Friendly Interface**
  - FastAPI backend with auto-generated documentation
  - Streamlit frontend for easy interaction
  - RESTful API design

##  Architecture

```
┌─────────────────────────────────────────┐
│         Streamlit Frontend              │
│  (Interactive UI for meal planning)     │
└────────────────┬────────────────────────┘
                 │ HTTP REST API
┌────────────────▼────────────────────────┐
│          FastAPI Backend                │
│  ┌────────────────────────────────────┐ │
│  │  API Layer (Routes)                │ │
│  │  - User Management                 │ │
│  │  - Meal Data                       │ │
│  │  - Recommendations                 │ │
│  └──────────────┬─────────────────────┘ │
│                 │                        │
│  ┌──────────────▼─────────────────────┐ │
│  │  Service Layer                     │ │
│  │  - RecommendationService           │ │
│  │  - Business Logic                  │ │
│  └──────────────┬─────────────────────┘ │
│                 │                        │
│  ┌──────────────▼─────────────────────┐ │
│  │  ML/Logic Layer                    │ │
│  │  - NutritionCalculator             │ │
│  │  - MealFilter                      │ │
│  │  - MealScorer (ML)                 │ │
│  │  - MealPlanGenerator               │ │
│  └──────────────┬─────────────────────┘ │
│                 │                        │
│  ┌──────────────▼─────────────────────┐ │
│  │  Data Layer (SQLAlchemy ORM)      │ │
│  └──────────────┬─────────────────────┘ │
└─────────────────┼──────────────────────┘
                  │
┌─────────────────▼──────────────────────┐
│         MySQL Database                 │
│  - Users & Profiles                    │
│  - Meals & Ingredients                 │
│  - Allergies & Dietary Preferences     │
│  - Meal Plans (cached)                 │
└────────────────────────────────────────┘
```

##  ML Approach

### Why Content-Based Filtering?

- **No user history**: Cold start problem - new users have no interaction data
- **Feature-rich data**: Detailed nutritional information for meals
- **Explainable**: Can show why a meal was recommended
- **Fast**: No training required, real-time recommendations

### Algorithm: Cosine Similarity

1. **Feature Vector Creation**:
   ```
   Meal Features = [protein_ratio, carbs_ratio, fat_ratio,
                    calorie_score, fiber_score, prep_time_score]
   ```

2. **Target Vector** (ideal meal for user's goals)

3. **Similarity Calculation**:
   ```
   similarity = cosine_similarity(meal_vector, target_vector)
   ```

4. **Ranking**: Sort meals by similarity score

### Why Not Deep Learning?

- Insufficient data (100 meals, no user interactions)
- Unnecessary complexity for the problem
- Harder to explain
- Classical ML (cosine similarity) works well here

##  Tech Stack

### Backend
- **FastAPI**: Modern async web framework
- **SQLAlchemy**: ORM for database operations
- **MySQL**: Relational database
- **Pydantic**: Data validation
- **scikit-learn**: ML (cosine similarity)
- **NumPy**: Numerical computations

### Frontend
- **Streamlit**: Interactive web interface
- **Plotly**: Data visualization
- **Pandas**: Data manipulation

##  Installation

### Prerequisites
- Python 3.9+
- MySQL 8.0+
- pip or conda

### Setup

1. **Clone the repository**:
   ```bash
   cd /home/user/Desktop/meal-recommender
   ```

2. **Install backend dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Install frontend dependencies**:
   ```bash
   cd ../frontend
   pip install -r requirements.txt
   ```

4. **Set up MySQL database**:
   ```bash
   # Login to MySQL
   mysql -u root -p

   # Create database
   CREATE DATABASE meal_recommender;
   exit;
   ```

5. **Configure environment**:
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env with your database credentials
   ```

6. **Seed the database**:
   ```bash
   cd backend
   python scripts/seed_database.py
   ```

##  Running the Application

### Start Backend (Terminal 1)
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

API will be available at: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Start Frontend (Terminal 2)
```bash
cd frontend
streamlit run app.py
```

Frontend will open at: `http://localhost:8501`

##  API Endpoints

### User Management
- `POST /users/` - Create user
- `GET /users/{user_id}` - Get user
- `PUT /users/{user_id}` - Update user
- `DELETE /users/{user_id}` - Delete user

### Meals
- `GET /meals/` - List meals (with filters)
- `GET /meals/{meal_id}` - Get meal details

### Recommendations (Core Functionality)
- `GET /recommendations/daily/{user_id}` - Get daily meal plan
- `GET /recommendations/weekly/{user_id}` - Get weekly meal plan
- `GET /recommendations/meal-details/{meal_id}` - Get detailed meal info

##  Sample API Request/Response

### Create User
**Request**:
```bash
curl -X POST "http://localhost:8000/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "name": "John Doe",
    "age": 30,
    "gender": "male",
    "height_cm": 175.0,
    "weight_kg": 75.0,
    "activity_level": "moderately_active",
    "health_goal": "muscle_gain",
    "dietary_preferences": ["vegetarian"],
    "allergies": ["peanuts"]
  }'
```

**Response**:
```json
{
  "id": 1,
  "email": "john@example.com",
  "name": "John Doe",
  "age": 30,
  "gender": "male",
  "height_cm": 175.0,
  "weight_kg": 75.0,
  "activity_level": "moderately_active",
  "health_goal": "muscle_gain",
  "dietary_preferences": ["vegetarian"],
  "allergies": ["peanuts"],
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Get Daily Recommendation
**Request**:
```bash
curl -X GET "http://localhost:8000/recommendations/daily/1"
```

**Response**:
```json
{
  "user_id": 1,
  "user_name": "John Doe",
  "type": "daily",
  "plan": {
    "meals": {
      "breakfast": {
        "meal_name": "Protein Pancakes",
        "actual_calories": 420,
        "protein_g": 28,
        "carbs_g": 52,
        "fat_g": 10,
        "score": 0.912
      },
      ...
    },
    "totals": {
      "calories": 2250,
      "protein_g": 168,
      "carbs_g": 225,
      "fat_g": 72
    },
    "targets": {
      "calories": 2300,
      "protein_g": 173,
      "carbs_g": 259,
      "fat_g": 64
    },
    "accuracy": {
      "calories": 97.8,
      "protein": 97.1,
      "carbs": 86.9,
      "fat": 88.9
    }
  }
}
```

## 🧪 Testing

```bash
cd backend
pytest tests/
```

##  Project Structure

```
meal-recommender/
├── backend/
│   ├── app/
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic & ML
│   │   ├── routers/          # API endpoints
│   │   ├── config.py         # Configuration
│   │   ├── database.py       # DB connection
│   │   └── main.py           # FastAPI app
│   ├── scripts/
│   │   └── seed_database.py  # Data seeding
│   ├── requirements.txt
│   └── .env                  # Environment variables
│
├── frontend/
│   ├── app.py                # Streamlit app
│   └── requirements.txt
│
├── data/
│   ├── allergies.json
│   └── dietary_preferences.json
│
├── docs/
│   └── API.md                # API documentation
│
├── postman/
│   └── meal_recommender.postman_collection.json
│
└── README.md
```

##  Key Design Decisions

### 1. Layered Architecture
- **Why**: Separation of concerns, testability, maintainability
- **Trade-off**: More files, but cleaner code

### 2. Content-Based ML
- **Why**: No user history, explainable, fast
- **Trade-off**: Less personalized than collaborative filtering (which needs data)

### 3. Greedy Meal Selection
- **Why**: NP-hard optimization problem, greedy is "good enough" and fast
- **Trade-off**: Not globally optimal, but practical

### 4. Ingredient-Level Allergy Checking
- **Why**: Safety critical - can't compromise
- **Trade-off**: More complex schema, but necessary

### 5. Streamlit for Frontend
- **Why**: Fast development, perfect for ML demos, Python-based
- **Trade-off**: Less customizable than React, but fits the AI/ML SWE role

##  Security Considerations

- Input validation with Pydantic
- SQL injection protection (SQLAlchemy ORM)
- CORS configuration
- Environment variable management
- No hardcoded credentials

##  Future Enhancements

- User feedback loop (like/dislike meals)
- Collaborative filtering (when enough users)
- Recipe details and cooking instructions
- Shopping list generation
- Meal substitution API
- Mobile app
- Integration with fitness trackers

##  Author

**Aryan**

Developed as a technical assignment for AI/ML Software Engineer position.

##  License

MIT License

##  Acknowledgments

- Mifflin-St Jeor equation for BMR calculation
- FastAPI for excellent documentation
- Streamlit for making ML demos easy
- scikit-learn for ML tools
