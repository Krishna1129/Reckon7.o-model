"""
Restaurant Customer Prediction UI
A Streamlit web application for predicting restaurant customer arrivals.
Deployed on Streamlit Cloud.
"""

import streamlit as st
import pandas as pd
import joblib
import os
import sys
import importlib
from datetime import datetime
from pathlib import Path

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Restaurant Demand Predictor",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# LOAD MODEL
# ============================================================================

@st.cache_resource
def load_model():
    """Load the trained model"""
    # Resolve model path relative to this file so it works locally and on Streamlit Cloud.
    model_path = Path(__file__).resolve().parent / "restaurant_demand_model.pkl"
    if not os.path.exists(model_path):
        st.error(f"Model file '{model_path.name}' not found. Please ensure the model file is uploaded to the repository.")
        st.info("💡 **For deployment:** Make sure to include `restaurant_demand_model.pkl` in your repository.")
        return None
    try:
        # Compatibility bridge for environments where numpy._core does not exist
        # (some older NumPy layouts use numpy.core instead).
        try:
            importlib.import_module("numpy._core")
        except ModuleNotFoundError:
            import numpy.core as np_core
            sys.modules["numpy._core"] = np_core

            import numpy.core.multiarray as np_multiarray
            sys.modules["numpy._core.multiarray"] = np_multiarray

        model = joblib.load(model_path)
        return model
    except Exception as e:
        st.error(f"❌ Error loading model: {e}")
        return None

model = load_model()

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_feature_vector(date, meal_slot, is_weekend, holiday, special_event,
                         event_size, last_day_customers, last_7_day_avg,
                         temperature, weather_condition):
    """
    Create feature vector for prediction
    """
    # Extract date features
    day_of_week = date.weekday()  # 0=Monday, 6=Sunday
    month = date.month
    day = date.day

    # Initialize all features to 0
    features = {
        'is_weekend': int(is_weekend),
        'holiday': int(holiday),
        'last_day_customers': last_day_customers,
        'last_7_day_avg': last_7_day_avg,
        'temperature': temperature,
        'day_of_week': day_of_week,
        'month': month,
        'day': day,
        'meal_slot_dinner': 0,
        'meal_slot_lunch': 0,
        'special_event_effect_increase': 0,
        'special_event_effect_none': 0,
        'event_size_medium': 0,
        'event_size_none': 0,
        'event_size_small': 0,
        'weather_condition_rainy': 0,
        'weather_condition_storm': 0,
        'weather_condition_sunny': 0
    }

    # Set meal slot
    if meal_slot == 'dinner':
        features['meal_slot_dinner'] = 1
    elif meal_slot == 'lunch':
        features['meal_slot_lunch'] = 1
    # breakfast is the reference (all zeros)

    # Set special event effect
    if special_event == 'increase':
        features['special_event_effect_increase'] = 1
    elif special_event == 'none':
        features['special_event_effect_none'] = 1
    # decrease is the reference (all zeros)

    # Set event size
    if event_size == 'medium':
        features['event_size_medium'] = 1
    elif event_size == 'none':
        features['event_size_none'] = 1
    elif event_size == 'small':
        features['event_size_small'] = 1
    # large is the reference (all zeros)

    # Set weather condition
    if weather_condition == 'rainy':
        features['weather_condition_rainy'] = 1
    elif weather_condition == 'storm':
        features['weather_condition_storm'] = 1
    elif weather_condition == 'sunny':
        features['weather_condition_sunny'] = 1
    # cloudy is the reference (all zeros)

    return pd.DataFrame([features])

# ============================================================================
# MAIN UI
# ============================================================================

def main():
    st.title("🍽️ Restaurant Demand Predictor")
    st.markdown("---")

    # Model status check
    if model is None:
        st.error("❌ Model not loaded. Please check the model file and try again.")
        st.stop()

    # Create two columns for layout
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("📝 Input Parameters")

        # Date selection
        selected_date = st.date_input(
            "📅 Select Date",
            value=datetime.today(),
            help="Choose the date for prediction"
        )

        # Meal slot
        meal_slot = st.selectbox(
            "🍽️ Meal Slot",
            options=["breakfast", "lunch", "dinner"],
            help="Select the meal period"
        )

        # Weekend/Holiday
        col_a, col_b = st.columns(2)
        with col_a:
            is_weekend = st.checkbox("🏖️ Is Weekend?", help="Check if it's Saturday or Sunday")
        with col_b:
            holiday = st.checkbox("🎉 Holiday?", help="Check if it's a holiday")

        # Customer data
        st.subheader("👥 Customer History")
        col_c, col_d = st.columns(2)
        with col_c:
            last_day_customers = st.number_input(
                "Yesterday's Customers",
                min_value=0,
                max_value=200,
                value=80,
                help="Number of customers from the previous day"
            )
        with col_d:
            last_7_day_avg = st.number_input(
                "7-Day Average Customers",
                min_value=0.0,
                max_value=200.0,
                value=75.0,
                step=0.1,
                help="Average customers over the last 7 days"
            )

        # Weather and temperature
        st.subheader("🌤️ Weather Conditions")
        col_e, col_f = st.columns(2)
        with col_e:
            temperature = st.slider(
                "🌡️ Temperature (°F)",
                min_value=0,
                max_value=100,
                value=70,
                help="Current temperature in Fahrenheit"
            )
        with col_f:
            weather_condition = st.selectbox(
                "🌤️ Weather Condition",
                options=["sunny", "cloudy", "rainy", "storm"],
                help="Current weather condition"
            )

        # Special events
        st.subheader("🎪 Special Events")
        col_g, col_h = st.columns(2)
        with col_g:
            special_event = st.selectbox(
                "Event Effect",
                options=["decrease", "none", "increase"],
                help="Impact of special events on customer traffic"
            )
        with col_h:
            event_size = st.selectbox(
                "Event Size",
                options=["large", "medium", "small", "none"],
                help="Size/scale of any special event"
            )

    with col2:
        st.header("🎯 Prediction")

        # Prediction button
        if st.button("🔮 Predict Customer Count", type="primary", use_container_width=True):
            with st.spinner("Making prediction..."):
                # Create feature vector
                features_df = create_feature_vector(
                    selected_date, meal_slot, is_weekend, holiday, special_event,
                    event_size, last_day_customers, last_7_day_avg,
                    temperature, weather_condition
                )

                # Make prediction
                try:
                    prediction = model.predict(features_df)[0]
                except Exception as err:
                    st.error(f"Prediction failed: {err}")
                    st.stop()

                # Display result
                st.success("✅ Prediction Complete!")

                # Large prediction display
                st.metric(
                    label="Predicted Customers",
                    value=f"{prediction:.0f}",
                    delta=None
                )

                # Additional info
                st.info(f"**Expected range:** {max(0, prediction-11):.0f} - {prediction+11:.0f} customers")

                # Show input summary
                with st.expander("📋 Input Summary"):
                    summary_data = {
                        "Date": selected_date.strftime("%Y-%m-%d"),
                        "Day of Week": selected_date.strftime("%A"),
                        "Meal Slot": meal_slot.title(),
                        "Weekend": "Yes" if is_weekend else "No",
                        "Holiday": "Yes" if holiday else "No",
                        "Temperature": f"{temperature}°F",
                        "Weather": weather_condition.title(),
                        "Yesterday's Customers": last_day_customers,
                        "7-Day Average": f"{last_7_day_avg:.1f}",
                        "Event Effect": special_event.title(),
                        "Event Size": event_size.title()
                    }
                    st.json(summary_data)

        # Model info
        st.markdown("---")
        st.subheader("📊 Model Info")
        st.info("""
        **Model Performance:**
        - Mean Absolute Error: ~7 customers
        - R² Score: 91.1%
        - Best for dinner predictions
        """)

        # Tips
        st.markdown("---")
        st.subheader("💡 Tips")
        st.markdown("""
        - **Dinner** predictions are most accurate
        - **Weather** significantly impacts predictions
        - **Historical data** (last day/7-day avg) is crucial
        """)

    # Footer
    st.markdown("---")
    st.markdown("*Built with Streamlit • Powered by Random Forest*")

if __name__ == "__main__":
    main()