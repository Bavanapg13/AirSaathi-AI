
"""AirSaathi AI - GenAI-powered urban air quality assistant."""

import streamlit as st
import pandas as pd
import requests

from air_quality import (
    search_location,
    get_air_quality,
    classify_aqi
)
from ai_assistant import generate_recommendations
from impact import calculate_savings, EMISSION_FACTORS


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AirSaathi AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# 2. CUSTOM UI STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #f4f8f6;
        color: #173c32;
    }

    .stApp h1, .stApp h2, .stApp h3,
    .stApp p, .stApp label {
        color: #173c32;
    }

    .hero {
        background: linear-gradient(
            120deg, #064e3b, #087f65
        );
        padding: 35px;
        border-radius: 20px;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white !important;
        font-size: 42px;
        margin: 0;
    }

    .hero p {
        color: #e1fff4 !important;
        font-size: 17px;
        margin-top: 10px;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #dce8e2;
        padding: 18px;
        border-radius: 15px;
    }

    [data-testid="stMetric"] * {
        color: #173c32 !important;
    }

    .stButton > button {
        background-color: #087f65;
        color: white;
        border: none;
        border-radius: 10px;
        min-height: 44px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background-color: #064e3b;
        color: white;
    }

    .stButton > button:focus-visible {
        outline: 3px solid #eab308;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        flex-wrap: wrap;
    }

    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        min-height: 44px;
    }

    .info-card {
        background: white;
        padding: 20px;
        border-radius: 14px;
        border-left: 5px solid #087f65;
        margin-bottom: 12px;
    }

    .footer {
        text-align: center;
        color: #49665b;
        padding: 25px;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. SESSION STATE
# --------------------------------------------------

if "locations" not in st.session_state:
    st.session_state.locations = []

if "recommendations" not in st.session_state:
    st.session_state.recommendations = ""

if "recommendation_context" not in st.session_state:
    st.session_state.recommendation_context = None


# --------------------------------------------------
# 4. APPLICATION HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>🌿 AirSaathi AI</h1>
    <p>Breathe smarter. Live greener.</p>
    <p>
        Your personalized GenAI companion for cleaner air,
        healthier families and sustainable cities.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 5. SIDEBAR - LOCATION AND LIFESTYLE
# --------------------------------------------------

with st.sidebar:

    st.header("🌍 Your Environment")

    city = st.text_input(
        "Enter your city",
        value="Chennai",
        max_chars=80
    )

    if st.button("Search Location", use_container_width=True):

        if len(city.strip()) < 2:
            st.warning("Enter a valid city name.")

        else:
            try:
                with st.spinner("Finding your location..."):
                    st.session_state.locations = (
                        search_location(city)
                    )

                if not st.session_state.locations:
                    st.warning("No matching locations found.")

            except requests.RequestException:
                st.error(
                    "Location service unavailable. Try again."
                )

    # Load default city on first visit
    if not st.session_state.locations:
        try:
            st.session_state.locations = (
                search_location("Chennai")
            )
        except requests.RequestException:
            pass

    locations = st.session_state.locations

    selected = None

    if locations:
        selected = st.selectbox(
            "Select your location",
            options=locations,
            format_func=lambda x: (
                f"{x['name']}, "
                f"{x.get('admin1', '')}, "
                f"{x.get('country', '')}"
            )
        )

    st.divider()
    st.header("👨‍👩‍👧 Lifestyle Profile")

    family = st.multiselect(
        "Household members",
        [
            "Adults",
            "Children",
            "Elderly",
            "Pregnant individuals",
            "People with respiratory sensitivity"
        ],
        default=["Adults"]
    )

    lifestyle = st.selectbox(
        "Daily lifestyle",
        [
            "Student",
            "Office worker",
            "Work from home",
            "Outdoor worker",
            "Retired",
            "Homemaker"
        ]
    )

    transport = st.selectbox(
        "Usual transportation",
        list(EMISSION_FACTORS.keys())
    )

    outdoor_hours = st.slider(
        "Daily outdoor exposure (hours)",
        min_value=0,
        max_value=12,
        value=2
    )

    budget = st.selectbox(
        "Indoor air improvement budget",
        [
            "Free / No cost",
            "Below ₹500",
            "₹500 - ₹2,000",
            "Above ₹2,000"
        ]
    )

    language = st.selectbox(
        "AI response language",
        ["English", "Tamil", "Hindi"]
    )

    st.caption(
        "Only selected lifestyle categories and "
        "air quality information are sent to Gemini. "
        "Do not enter personal medical details."
    )


# --------------------------------------------------
# 6. FETCH AIR QUALITY
# --------------------------------------------------

if selected is None:
    st.error(
        "Location data is unavailable. "
        "Check your internet connection and try again."
    )
    st.stop()

location_name = (
    f"{selected['name']}, "
    f"{selected.get('country', '')}"
)

try:
    with st.spinner("Loading air quality data..."):
        air_data = get_air_quality(
            selected["latitude"],
            selected["longitude"]
        )

except requests.RequestException:
    st.error(
        "Unable to retrieve air quality data. "
        "Please try again later."
    )
    st.stop()

current = air_data.get("current", {})

aqi = current.get("us_aqi")
pm25 = current.get("pm2_5")
pm10 = current.get("pm10")

if aqi is None:
    st.warning("Current AQI data is unavailable.")
    st.stop()

category = classify_aqi(aqi)

st.subheader(f"📍 {location_name}")

st.caption(
    f"Model data timestamp: "
    f"{current.get('time', 'Unavailable')} | "
    "Source: Open-Meteo / CAMS | US AQI scale"
)


# --------------------------------------------------
# 7. AIR QUALITY DASHBOARD
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric("US AQI", aqi)
col2.metric(
    "PM2.5",
    f"{pm25} µg/m³" if pm25 is not None else "N/A"
)
col3.metric(
    "PM10",
    f"{pm10} µg/m³" if pm10 is not None else "N/A"
)
col4.metric("Air Quality Status", category)

if aqi <= 50:
    st.success(
        "Good air quality. Normal outdoor activities "
        "are generally suitable."
    )

elif aqi <= 100:
    st.info(
        "Moderate air quality. Unusually sensitive "
        "individuals should monitor their symptoms."
    )

elif aqi <= 150:
    st.warning(
        "Sensitive groups should reduce prolonged "
        "or strenuous outdoor activity."
    )

elif aqi <= 200:
    st.error(
        "Unhealthy air. Reduce prolonged outdoor "
        "exertion, especially for sensitive groups."
    )

else:
    st.error(
        "Very unhealthy or hazardous air. "
        "Avoid strenuous outdoor activities and "
        "follow local public health advisories."
    )

st.caption(
    "Air quality values are modeled estimates, "
    "not direct measurements at your home."
)


# --------------------------------------------------
# 8. APPLICATION NAVIGATION
# --------------------------------------------------

tabs = st.tabs([
    "📊 Forecast",
    "🤖 AI Assistant",
    "🏠 Indoor Air",
    "🌱 Carbon Impact",
    "🤝 Community"
])


# --------------------------------------------------
# 9. AIR QUALITY FORECAST
# --------------------------------------------------

with tabs[0]:

    st.header("Air Quality Forecast")

    hourly = air_data.get("hourly", {})

    if hourly.get("time") and hourly.get("us_aqi"):

        df = pd.DataFrame({
            "Time": pd.to_datetime(hourly["time"]),
            "AQI": hourly["us_aqi"]
        })

        current_time = pd.to_datetime(
            current.get("time"),
            errors="coerce"
        )

        if pd.notna(current_time):
            df = df[df["Time"] >= current_time]

        df = df.head(24).dropna(subset=["AQI"])

        if not df.empty:

            st.line_chart(
                df.set_index("Time")["AQI"]
            )

            best = df.loc[df["AQI"].idxmin()]

            st.info(
                f"Lowest forecast AQI: "
                f"{best['AQI']:.0f} at "
                f"{best['Time'].strftime('%I:%M %p')}. "
                "Lower pollution does not necessarily "
                "mean safe outdoor conditions."
            )

            with st.expander("View accessible forecast table"):
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

        else:
            st.info("Upcoming forecast is unavailable.")

    else:
        st.info("Forecast data is unavailable.")

    st.subheader("Understanding the US AQI scale")

    scale = pd.DataFrame({
        "AQI Range": [
            "0–50",
            "51–100",
            "101–150",
            "151–200",
            "201–300",
            "301+"
        ],
        "Category": [
            "Good",
            "Moderate",
            "Unhealthy for Sensitive Groups",
            "Unhealthy",
            "Very Unhealthy",
            "Hazardous"
        ]
    })

    st.dataframe(
        scale,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# 10. GENAI PERSONALIZED ASSISTANT
# --------------------------------------------------

with tabs[1]:

    st.header("Your Personalized AI Action Plan")

    st.write(
        "Generate a daily routine tailored to your "
        "location, household, lifestyle and air quality."
    )

    profile = {
        "location": location_name,
        "household": family,
        "lifestyle": lifestyle,
        "transport": transport,
        "outdoor_hours": outdoor_hours,
        "budget": budget,
        "response_language": language
    }

    air_context = {
        "us_aqi": aqi,
        "pm2_5": pm25,
        "pm10": pm10,
        "category": category,
        "timestamp": current.get("time"),
        "source": "Open-Meteo modeled air quality"
    }

    context = {
        "profile": profile,
        "air_quality": air_context
    }

    if st.button(
        "✨ Generate My AI Action Plan",
        use_container_width=True
    ):

        st.session_state.recommendations = ""
        st.session_state.recommendation_context = None

        try:
            with st.spinner(
                "Gemini is creating your personalized plan..."
            ):
                result = generate_recommendations(
                    profile,
                    air_context
                )

            st.session_state.recommendations = result
            st.session_state.recommendation_context = context

        except Exception:
            st.error(
                "AI generation is currently unavailable. "
                "Check your API key, model access or quota."
            )

            st.info(
                "Meanwhile, use the air quality alerts "
                "and indoor air guidance in this application."
            )

    if (
        st.session_state.recommendations
        and st.session_state.recommendation_context == context
    ):

        st.success("Personalized action plan generated!")

        st.markdown(
            st.session_state.recommendations
        )

        st.download_button(
            "Download My Action Plan",
            data=st.session_state.recommendations,
            file_name="AirSaathi_Action_Plan.md",
            mime="text/markdown",
            use_container_width=True
        )

    elif st.session_state.recommendations:
        st.info(
            "Your profile or air quality has changed. "
            "Generate a new action plan."
        )

    st.caption(
        "AI-generated guidance is educational and "
        "does not replace professional medical advice."
    )


# --------------------------------------------------
# 11. INDOOR AIR QUALITY GUIDANCE
# --------------------------------------------------

with tabs[2]:

    st.header("Healthy Homes, Healthier Families")

    tips = [
        (
            "🪟 Smart Ventilation",
            "Ventilate when outdoor air quality improves. "
            "Limit outdoor air entry during severe smog, "
            "while maintaining safe indoor ventilation.",
            "Reduces entry of outdoor particles."
        ),
        (
            "🧹 Damp Cleaning",
            "Use a damp cloth or mop instead of dry sweeping.",
            "Reduces dust becoming airborne again."
        ),
        (
            "🚭 Avoid Indoor Smoke",
            "Avoid smoking, incense and unnecessary "
            "burning of candles indoors.",
            "Reduces indoor particle pollution at its source."
        ),
        (
            "🍳 Cleaner Cooking",
            "Use an exhaust fan vented outdoors when "
            "cooking, if available.",
            "Helps remove cooking fumes and particles."
        ),
        (
            "💨 HEPA Filtration",
            "Consider a correctly sized HEPA air purifier "
            "that does not intentionally generate ozone.",
            "Can reduce airborne particulate matter."
        ),
        (
            "😷 Outdoor Protection",
            "Consider a well-fitting N95 or equivalent "
            "respirator when outdoor exposure is unavoidable.",
            "Can reduce inhalation of airborne particles."
        )
    ]

    for title, action, effect in tips:

        with st.expander(title):
            st.write(action)
            st.markdown(f"**Direct impact:** {effect}")

    st.subheader("Daily Healthy Home Checklist")

    checklist = [
        "Avoid indoor smoke and incense",
        "Damp mop dusty surfaces",
        "Check outdoor AQI before ventilation",
        "Use cooking exhaust when available",
        "Check on vulnerable household members"
    ]

    completed = sum(
        st.checkbox(item, key=f"home_{i}")
        for i, item in enumerate(checklist)
    )

    st.progress(completed / len(checklist))

    st.write(
        f"{completed} of {len(checklist)} actions completed."
    )


# --------------------------------------------------
# 12. CARBON IMPACT CALCULATOR
# --------------------------------------------------

with tabs[3]:

    st.header("Small Choices, Big Impact")

    st.write(
        "Estimate how changing your transportation "
        "routine could reduce carbon emissions."
    )

    c1, c2 = st.columns(2)

    with c1:

        distance = st.number_input(
            "Daily round-trip distance (km)",
            min_value=0.0,
            max_value=500.0,
            value=10.0,
            step=1.0
        )

        current_mode = st.selectbox(
            "Current transportation",
            list(EMISSION_FACTORS.keys()),
            key="current_transport"
        )

    with c2:

        days = st.slider(
            "Travel days per month",
            min_value=1,
            max_value=31,
            value=22
        )

        alternative = st.selectbox(
            "Alternative transportation",
            list(EMISSION_FACTORS.keys()),
            index=2
        )

    savings = calculate_savings(
        distance,
        current_mode,
        alternative,
        days
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Monthly CO₂e avoided",
        f"{savings:.2f} kg"
    )

    c2.metric(
        "Estimated annual CO₂e avoided",
        f"{savings * 12:.2f} kg"
    )

    if savings > 0:
        st.success(
            "This alternative has lower estimated "
            "operational carbon emissions."
        )

    elif savings == 0:
        st.info(
            "No estimated difference in operational emissions."
        )

    else:
        st.warning(
            "This alternative may increase carbon emissions."
        )

    if aqi > 150 and alternative in ["Walking", "Cycling"]:
        st.warning(
            "Current air quality is unhealthy. "
            "Avoid strenuous outdoor travel where possible. "
            "Consider suitable lower-exposure alternatives."
        )

    comparison = pd.DataFrame({
        "Transport": [current_mode, alternative],
        "Monthly CO₂e (kg)": [
            distance * days * EMISSION_FACTORS[current_mode],
            distance * days * EMISSION_FACTORS[alternative]
        ]
    })

    st.bar_chart(
        comparison.set_index("Transport")
    )

    with st.expander("Calculation and assumptions"):

        st.write(
            "Savings = daily distance × travel days × "
            "(current emission factor − alternative factor)"
        )

        st.dataframe(
            pd.DataFrame({
                "Transport": list(EMISSION_FACTORS.keys()),
                "Assumed kg CO₂e per km": list(
                    EMISSION_FACTORS.values()
                )
            }),
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            "Illustrative operational emission factors. "
            "Actual emissions depend on vehicle type, fuel, "
            "occupancy and local electricity generation. "
            "CO₂e savings do not directly quantify AQI "
            "improvements or personal exposure reduction."
        )


# --------------------------------------------------
# 13. COMMUNITY ACTION
# --------------------------------------------------

with tabs[4]:

    st.header("Together for Cleaner Cities")

    community = st.selectbox(
        "Choose your community",
        [
            "Residential community",
            "School or college",
            "Workplace",
            "Local neighborhood"
        ]
    )

    actions = {
        "Residential community": [
            "Organize shared transportation.",
            "Prevent open waste burning.",
            "Share pollution alerts with residents.",
            "Create a cleaner indoor common area."
        ],
        "School or college": [
            "Adjust outdoor sports during severe pollution.",
            "Encourage shared buses and public transport.",
            "Conduct air quality awareness sessions.",
            "Establish no-idling zones near entrances."
        ],
        "Workplace": [
            "Encourage remote work during severe smog.",
            "Organize employee carpooling.",
            "Maintain indoor air filtration systems.",
            "Reduce unnecessary vehicle idling."
        ],
        "Local neighborhood": [
            "Report open waste burning to local authorities.",
            "Promote accessible public transportation.",
            "Share verified air quality advisories.",
            "Encourage cleaner waste management."
        ]
    }

    for action in actions[community]:
        st.markdown(f"- {action}")

    st.subheader("Community Commitment")

    pledge = st.checkbox(
        "I commit to making cleaner and healthier choices."
    )

    if pledge:
        st.success(
            "Every responsible action contributes "
            "to a healthier community!"
        )

    st.caption(
        "Community-specific GenAI recommendations "
        "are also included in your personalized AI action plan."
    )


# --------------------------------------------------
# 14. SOURCES AND FOOTER
# --------------------------------------------------

st.divider()

with st.expander("About AirSaathi AI and data sources"):

    st.markdown("""
    **AirSaathi AI** is a GenAI-powered environmental
    decision-support application.

    **Technologies**
    - Python and Streamlit
    - Google Gemini API
    - Open-Meteo Air Quality API
    - Open-Meteo Geocoding API
    - Pandas

    **References**
    - [Open-Meteo Air Quality](https://open-meteo.com/en/docs/air-quality-api)
    - [AirNow AQI Guidance](https://www.airnow.gov/aqi/aqi-basics/)
    - [WHO Air Pollution](https://www.who.int/health-topics/air-pollution)

    **Limitations**

    Air quality data is modeled and may differ from local
    monitoring stations. Carbon savings are estimates.
    AI responses may contain inaccuracies. Follow official
    local health advisories during severe pollution.
    """)

st.markdown("""
<div class="footer">
    🌿 AirSaathi AI | Breathe smarter. Live greener.
    <br>
    Supporting SDG 3, SDG 11 and SDG 13
</div>
""", unsafe_allow_html=True)
