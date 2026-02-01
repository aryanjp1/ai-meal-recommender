#  Quick Setup Guide

## Step-by-Step Installation

### 1. Prerequisites Check

```bash
# Check Python version (need 3.9+)
python --version

# Check MySQL (need 8.0+)
mysql --version

# Check pip
pip --version
```

### 2. Database Setup

```bash
# Login to MySQL
mysql -u root -p

# Create database
CREATE DATABASE meal_recommender;

# Verify
SHOW DATABASES;

# Exit
exit;
```

### 3. Backend Setup

```bash
# Navigate to backend
cd /home/user/Desktop/meal-recommender/backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file with your MySQL credentials
nano .env

# Update these values:
# DB_USER=root
# DB_PASSWORD=your_mysql_password
# DB_NAME=meal_recommender
```

### 4. Seed Database

```bash
# Still in backend directory
python scripts/seed_database.py

# You should see:
# ✓ Tables created
# ✓ Added 9 allergies
# ✓ Added 8 dietary preferences
# ✓ Added 60 ingredients
# ✓ Created XX ingredient-allergen mappings
# ✓ Added 100 meals
# ✓ DATABASE SEEDING COMPLETED SUCCESSFULLY
```

### 5. Start Backend

```bash
# Start FastAPI server
uvicorn app.main:app --reload --port 8000

# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Application startup complete
```

**Test it**: Open `http://localhost:8000/docs` in your browser

### 6. Frontend Setup (New Terminal)

```bash
# Navigate to frontend
cd /home/user/Desktop/meal-recommender/frontend

# Install dependencies
pip install -r requirements.txt

# Start Streamlit
streamlit run app.py

# You should see:
# Local URL: http://localhost:8501
```

**Test it**: Streamlit will auto-open browser at `http://localhost:8501`

##  Quick Test

### Test 1: API Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"healthy","environment":"development"}
```

### Test 2: Create User and Get Recommendation

```bash
# Create user
curl -X POST "http://localhost:8000/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "name": "Test User",
    "age": 30,
    "gender": "male",
    "height_cm": 175.0,
    "weight_kg": 75.0,
    "activity_level": "moderately_active",
    "health_goal": "muscle_gain",
    "dietary_preferences": [],
    "allergies": []
  }'

# Note the "id" in response (e.g., 1)

# Get recommendation (replace 1 with actual user_id)
curl http://localhost:8000/recommendations/daily/1
```

### Test 3: Use Frontend

1. Open `http://localhost:8501`
2. Fill in the form on the left sidebar
3. Click "Get Daily Meal Plan"
4. View your personalized meal plan!

##  Troubleshooting

### Issue: "Cannot connect to MySQL"

**Solution**:
```bash
# Check MySQL is running
sudo systemctl status mysql

# If not running, start it
sudo systemctl start mysql

# Verify .env credentials are correct
cat backend/.env
```

### Issue: "Module not found" errors

**Solution**:
```bash
# Make sure you're in the correct directory
cd backend  # or frontend

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Cannot connect to API" in Streamlit

**Solution**:
1. Make sure backend is running (`uvicorn app.main:app --reload`)
2. Check backend is on port 8000 (`http://localhost:8000/health`)
3. Check firewall settings

### Issue: "Insufficient meals matching user preferences"

**Solution**:
- Try removing dietary preferences (vegan + keto = very few meals)
- Or add more meals to the database

##  Database Schema Overview

```
users
├── id, email, name
├── age, gender, height_cm, weight_kg
├── activity_level, health_goal
└── relationships: allergies, dietary_preferences, meal_plans

meals
├── id, name, description
├── meal_type (breakfast/lunch/dinner/snack)
├── calories, protein_g, carbs_g, fat_g, fiber_g
├── prep_time_minutes
└── relationships: ingredients, dietary_tags

allergies (master table)
dietary_preferences (master table)
ingredients (master table)

meal_plans (cached recommendations)
```

##  Next Steps

1. **Explore the API**: Visit `http://localhost:8000/docs`
2. **Test with Postman**: Import `/postman/meal_recommender.postman_collection.json`
3. **Customize**: Add your own meals to the database
4. **Experiment**: Try different user profiles and goals

##  Additional Resources

- **API Documentation**: http://localhost:8000/docs
- **Main README**: [README.md](README.md)
- **Postman Collection**: [postman/meal_recommender.postman_collection.json](postman/meal_recommender.postman_collection.json)
