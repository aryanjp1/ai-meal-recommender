"""
Streamlit Frontend for AI Meal Recommender.

This provides a user-friendly interface to interact with the recommendation API.
Perfect for demoing the ML capabilities without needing frontend framework knowledge.
"""

import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from typing import Dict, List

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="AI Meal Recommender",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def check_api_health():
    """Check if API is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def create_user(user_data: Dict) -> Dict:
    """Create a new user via API."""
    try:
        response = requests.post(f"{API_BASE_URL}/users/", json=user_data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"Error creating user: {e.response.text}")
        return None
    except Exception as e:
        st.error(f"Connection error: {str(e)}")
        return None


def get_daily_recommendation(user_id: int) -> Dict:
    """Get daily meal recommendation."""
    try:
        response = requests.get(f"{API_BASE_URL}/recommendations/daily/{user_id}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"Error getting recommendation: {e.response.text}")
        return None
    except Exception as e:
        st.error(f"Connection error: {str(e)}")
        return None


def get_weekly_recommendation(user_id: int) -> Dict:
    """Get weekly meal recommendation."""
    try:
        response = requests.get(f"{API_BASE_URL}/recommendations/weekly/{user_id}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"Error getting recommendation: {e.response.text}")
        return None
    except Exception as e:
        st.error(f"Connection error: {str(e)}")
        return None


def display_nutrition_chart(totals: Dict, targets: Dict):
    """Display nutrition comparison chart using Plotly."""
    categories = ['Calories', 'Protein (g)', 'Carbs (g)', 'Fat (g)']

    actual_values = [
        totals.get('calories', 0),
        totals.get('protein_g', 0),
        totals.get('carbs_g', 0),
        totals.get('fat_g', 0)
    ]

    target_values = [
        targets.get('calories', 0),
        targets.get('protein_g', 0),
        targets.get('carbs_g', 0),
        targets.get('fat_g', 0)
    ]

    fig = go.Figure(data=[
        go.Bar(name='Actual', x=categories, y=actual_values, marker_color='#1f77b4'),
        go.Bar(name='Target', x=categories, y=target_values, marker_color='#ff7f0e')
    ])

    fig.update_layout(
        title='Nutritional Breakdown: Actual vs Target',
        barmode='group',
        height=400,
        yaxis_title='Value',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    return fig


def main():
    """Main Streamlit app."""

    # Header
    st.markdown('<h1 class="main-header">AI Meal Recommender</h1>', unsafe_allow_html=True)

    # Check API health
    if not check_api_health():
        st.error("Cannot connect to API. Please ensure the backend is running on http://localhost:8000")
        st.info("Run: `cd backend && uvicorn app.main:app --reload`")
        return

    st.success("Connected to API")

    # Sidebar for user input
    st.sidebar.header("User Profile")

    # Personal Info
    st.sidebar.subheader("Personal Information")
    name = st.sidebar.text_input("Name", value="John Doe")
    email = st.sidebar.text_input("Email", value="john.doe@example.com")

    col1, col2 = st.sidebar.columns(2)
    age = col1.number_input("Age", min_value=10, max_value=120, value=30)
    gender = col2.selectbox("Gender", ["male", "female", "other"])

    # Physical Metrics
    st.sidebar.subheader("Physical Metrics")
    col1, col2 = st.sidebar.columns(2)
    height_cm = col1.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=175.0, step=1.0)
    weight_kg = col2.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=75.0, step=0.5)

    # Activity and Goals
    st.sidebar.subheader("Activity & Goals")
    activity_level = st.sidebar.selectbox(
        "Activity Level",
        ["sedentary", "lightly_active", "moderately_active", "very_active", "extra_active"],
        index=2
    )

    health_goal = st.sidebar.selectbox(
        "Health Goal",
        ["weight_loss", "muscle_gain", "maintenance", "endurance"],
        index=1
    )

    # Dietary Preferences
    st.sidebar.subheader("Dietary Preferences")
    dietary_prefs = st.sidebar.multiselect(
        "Dietary Preferences",
        ["vegetarian", "vegan", "keto", "paleo", "gluten-free", "dairy-free", "halal", "pescatarian"],
        default=[]
    )

    allergies = st.sidebar.multiselect(
        "Allergies",
        ["peanuts", "tree_nuts", "dairy", "eggs", "soy", "wheat", "shellfish", "fish", "sesame"],
        default=[]
    )

    # Action buttons
    st.sidebar.markdown("---")

    if st.sidebar.button("Get Daily Meal Plan", type="primary", use_container_width=True):
        with st.spinner("Creating profile and generating recommendations..."):
            # Create user
            user_data = {
                "email": email,
                "name": name,
                "age": age,
                "gender": gender,
                "height_cm": height_cm,
                "weight_kg": weight_kg,
                "activity_level": activity_level,
                "health_goal": health_goal,
                "dietary_preferences": dietary_prefs,
                "allergies": allergies
            }

            user = create_user(user_data)

            if user:
                user_id = user['id']
                st.session_state['user_id'] = user_id
                st.session_state['user_name'] = user['name']

                # Get recommendation
                recommendation = get_daily_recommendation(user_id)

                if recommendation:
                    st.session_state['daily_recommendation'] = recommendation
                    st.session_state['view_mode'] = 'daily'

    if st.sidebar.button("Get Weekly Meal Plan", use_container_width=True):
        with st.spinner("Creating profile and generating weekly plan..."):
            # Create user
            user_data = {
                "email": email,
                "name": name,
                "age": age,
                "gender": gender,
                "height_cm": height_cm,
                "weight_kg": weight_kg,
                "activity_level": activity_level,
                "health_goal": health_goal,
                "dietary_preferences": dietary_prefs,
                "allergies": allergies
            }

            user = create_user(user_data)

            if user:
                user_id = user['id']
                st.session_state['user_id'] = user_id
                st.session_state['user_name'] = user['name']

                # Get weekly recommendation
                recommendation = get_weekly_recommendation(user_id)

                if recommendation:
                    st.session_state['weekly_recommendation'] = recommendation
                    st.session_state['view_mode'] = 'weekly'

    # Main content area
    if 'view_mode' in st.session_state:
        if st.session_state['view_mode'] == 'daily':
            display_daily_plan()
        elif st.session_state['view_mode'] == 'weekly':
            display_weekly_plan()
    else:
        # Welcome screen
        st.info("Fill in your profile details in the sidebar and click 'Get Daily Meal Plan' to start")

        # Show features
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### AI-Powered")
            st.write("Uses machine learning (cosine similarity) to match meals to your nutritional needs")

        with col2:
            st.markdown("### Personalized")
            st.write("Calculates your TDEE and macro split based on your goals and activity level")

        with col3:
            st.markdown("### Safe")
            st.write("Respects allergies and dietary preferences with ingredient-level checking")


def display_daily_plan():
    """Display daily meal plan results."""
    rec = st.session_state['daily_recommendation']
    plan = rec['plan']

    if 'error' in plan:
        st.error(f"Error: {plan['error']}")
        return

    st.header(f"Daily Meal Plan for {rec['user_name']}")

    # Display accuracy metrics
    if 'accuracy' in plan:
        st.subheader("Accuracy Metrics")
        cols = st.columns(4)
        accuracy = plan['accuracy']

        metrics = [
            ("Calories", accuracy.get('calories', 0)),
            ("Protein", accuracy.get('protein', 0)),
            ("Carbs", accuracy.get('carbs', 0)),
            ("Fat", accuracy.get('fat', 0))
        ]

        for col, (label, value) in zip(cols, metrics):
            col.metric(label, f"{value:.1f}%")

    # Nutrition chart
    if 'totals' in plan and 'targets' in plan:
        st.subheader("Nutritional Breakdown")
        fig = display_nutrition_chart(plan['totals'], plan['targets'])
        st.plotly_chart(fig, use_container_width=True)

    # Meals
    st.subheader("Your Meals")

    if 'meals' in plan:
        for slot_name, meal_data in plan['meals'].items():
            with st.expander(f"**{slot_name.upper()}** - {meal_data.get('meal_name', 'N/A')}", expanded=True):
                col1, col2, col3, col4 = st.columns(4)

                col1.metric("Calories", f"{meal_data.get('actual_calories', 0):.0f}")
                col2.metric("Protein", f"{meal_data.get('protein_g', 0):.1f}g")
                col3.metric("Carbs", f"{meal_data.get('carbs_g', 0):.1f}g")
                col4.metric("Fat", f"{meal_data.get('fat_g', 0):.1f}g")

                if 'score' in meal_data:
                    st.progress(meal_data['score'], text=f"Match Score: {meal_data['score']*100:.1f}%")

    # Summary table
    st.subheader("Summary")
    summary_data = {
        "Metric": ["Calories", "Protein", "Carbs", "Fat", "Fiber"],
        "Actual": [
            f"{plan['totals'].get('calories', 0):.0f}",
            f"{plan['totals'].get('protein_g', 0):.1f}g",
            f"{plan['totals'].get('carbs_g', 0):.1f}g",
            f"{plan['totals'].get('fat_g', 0):.1f}g",
            f"{plan['totals'].get('fiber_g', 0):.1f}g"
        ],
        "Target": [
            f"{plan['targets'].get('calories', 0):.0f}",
            f"{plan['targets'].get('protein_g', 0):.1f}g",
            f"{plan['targets'].get('carbs_g', 0):.1f}g",
            f"{plan['targets'].get('fat_g', 0):.1f}g",
            "N/A"
        ]
    }

    st.table(pd.DataFrame(summary_data))


def display_weekly_plan():
    """Display weekly meal plan results."""
    rec = st.session_state['weekly_recommendation']

    st.header(f"Weekly Meal Plan for {rec['user_name']}")
    st.subheader(f"Starting from: {rec['start_date']}")

    # Display each day
    for day_plan in rec['plans']:
        day_num = day_plan['day']
        plan = day_plan['plan']

        with st.expander(f"**Day {day_num}** - {day_plan['date']}", expanded=(day_num == 1)):
            if 'error' in plan:
                st.error(plan['error'])
                continue

            # Show meals for this day
            if 'meals' in plan:
                cols = st.columns(len(plan['meals']))

                for col, (slot_name, meal_data) in zip(cols, plan['meals'].items()):
                    with col:
                        st.markdown(f"**{slot_name.upper()}**")
                        st.write(meal_data.get('meal_name', 'N/A'))
                        st.caption(f"{meal_data.get('actual_calories', 0):.0f} cal")

            # Show daily totals
            if 'totals' in plan:
                st.markdown("**Daily Totals:**")
                totals = plan['totals']
                st.write(f"{totals.get('calories', 0):.0f} cal | "
                        f"{totals.get('protein_g', 0):.0f}g protein | "
                        f"{totals.get('carbs_g', 0):.0f}g carbs | "
                        f"{totals.get('fat_g', 0):.0f}g fat")


if __name__ == "__main__":
    main()
