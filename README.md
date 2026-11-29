
# 🌿 AirSaathi AI

### Breathe Smarter. Live Greener.

A GenAI-powered urban air quality assistant that helps
families and communities navigate winter smog and urban
air pollution through personalized, sustainable actions.

## Problem Statement

Urban air pollution affects millions of people.
Families often lack personalized, actionable guidance
on reducing pollution exposure and environmental impact.

AirSaathi AI bridges this gap by combining modeled
air quality data with generative artificial intelligence.

## Key Features

- Location-based air quality dashboard
- US AQI, PM2.5 and PM10 monitoring
- 24-hour air quality forecast
- Gemini-powered personalized daily routines
- Family and lifestyle-specific recommendations
- Affordable indoor air quality improvements
- Sustainable transportation alternatives
- Carbon emission savings calculator
- Community action recommendations
- English, Tamil and Hindi AI responses
- Downloadable personalized action plans

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Interface | Streamlit |
| Generative AI | Google Gemini |
| Air Quality | Open-Meteo / CAMS |
| Geocoding | Open-Meteo |
| Data Processing | Pandas |
| Testing | Pytest |
| Deployment | Streamlit Community Cloud |

## System Architecture

```mermaid
flowchart TD
    A[User Lifestyle Profile] --> B[Streamlit Dashboard]
    B --> C[Geocoding API]
    C --> D[Air Quality API]
    D --> B
    B --> E[Gemini AI]
    E --> F[Personalized Action Plan]
    B --> G[Carbon Impact Calculator]
    F --> H[Healthier Daily Decisions]
    G --> H
```

## Installation

Clone the repository and install dependencies.

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key
```

Run the application:

```bash
python -m streamlit run app.py
```

## Testing

```bash
python -m pytest test_app.py -v
```

Tests cover AQI classification, carbon calculations,
input validation, mocked external APIs and GenAI integration.

## Security and Efficiency

- API keys stored in environment variables
- Sensitive configuration excluded from Git
- External API request timeouts
- Cached location and air quality requests
- Bounded user inputs
- AI generation triggered only on request
- Error handling for external service failures

## Accessibility

- Descriptive input labels
- Keyboard-accessible Streamlit controls
- Text-based pollution severity indicators
- Accessible forecast tables
- Multilingual AI recommendations

## Environmental Impact

AirSaathi AI explains how daily choices can reduce
pollution exposure and operational carbon emissions.

Carbon savings are calculated using transparent,
illustrative emission factors.

## Sustainable Development Goals

- SDG 3: Good Health and Well-being
- SDG 11: Sustainable Cities and Communities
- SDG 13: Climate Action

## Limitations

- Air quality values are modeled estimates.
- The application uses the US AQI scale.
- Carbon emission factors are illustrative assumptions.
- AI-generated recommendations may contain inaccuracies.
- The application does not replace medical advice
  or official public health advisories.

## Data Sources

- https://open-meteo.com/en/docs/air-quality-api
- https://www.airnow.gov/aqi/aqi-basics/
- https://www.who.int/health-topics/air-pollution

## Developer

Bavana P G

B.Tech Information Technology

Developed for Hack2skill Challenge 6:
Urban Air Quality Assistant.
