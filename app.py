import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Weather Dashboard",
    page_icon="🌤️",
    layout="wide"
)

# ---------- CUSTOM DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #07133b, #101e59, #172d72);
    color: white;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
h1, h2, h3, p, label {
    color: white !important;
}
.main-title {
    font-size: 43px;
    font-weight: 900;
    text-align: center;
    background: linear-gradient(90deg, #ffffff, #48dcff, #d9a5ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.subtitle {
    text-align: center;
    color: #c8d9ff;
    font-size: 17px;
    margin-bottom: 20px;
}
.weather-hero {
    background: linear-gradient(110deg, #7138d5, #174db4, #00a9cf);
    border: 1px solid #71caff;
    border-radius: 24px;
    padding: 25px;
    text-align: center;
    box-shadow: 0 8px 30px #07102d;
}
.weather-hero .temp {
    font-size: 55px;
    font-weight: 900;
}
.metric-card {
    padding: 23px 10px;
    border-radius: 20px;
    text-align: center;
    min-height: 145px;
    box-shadow: 0 6px 20px #07102d;
}
.metric-card h2 {
    font-size: 30px;
}
.metric-card p {
    font-size: 15px;
}
.blue { background: linear-gradient(135deg,#087de4,#1238a8); }
.teal { background: linear-gradient(135deg,#00bca9,#087d9e); }
.purple { background: linear-gradient(135deg,#9048ed,#4930bd); }
.sunrise {
    background: linear-gradient(135deg,#ff9d36,#e64d91);
    border-radius: 20px;
    padding: 20px;
    text-align: center;
}
.forecast-card {
    border-radius: 18px;
    padding: 15px 5px;
    text-align: center;
    min-height: 185px;
    box-shadow: 0 6px 18px #07102d;
}
.forecast-card h2 { font-size: 34px; }
.forecast-card p { margin: 5px 0; }
.f1 { background: linear-gradient(145deg,#078ce9,#2439c9); }
.f2 { background: linear-gradient(145deg,#00bda9,#087c94); }
.f3 { background: linear-gradient(145deg,#4388f5,#4834c5); }
.f4 { background: linear-gradient(145deg,#ff9c32,#d52b82); }
.f5 { background: linear-gradient(145deg,#db318f,#6335d4); }
.section-heading {
    font-size: 25px;
    font-weight: 800;
    margin-top: 25px;
    margin-bottom: 15px;
}
.stButton button {
    background: linear-gradient(90deg,#00c9ff,#7b2ff7,#e940bd);
    color: white;
    border: 0;
    border-radius: 14px;
    height: 45px;
    font-size: 17px;
    font-weight: bold;
}
.stButton button:hover {
    border: 1px solid white;
    color: white;
}
div[data-testid="stTextInput"] input {
    background: white;
    color: #14234f;
    border-radius: 12px;
}
div[data-testid="stForm"] {
    border: none;
    padding: 0;
}
div[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg,#00c9ff,#7b2ff7,#e940bd);
    color: white;
    border: 0;
    border-radius: 14px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# ---------- HEADER ----------
st.markdown(
    '<div class="main-title">🌤️ Weather Dashboard</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Explore weather conditions around the world 🌍</div>',
    unsafe_allow_html=True
)

# ---------- CITY SEARCH ----------
with st.form("weather_search"):
    c1, c2 = st.columns([4, 1])
    with c1:
        city = st.text_input(
            "Enter your city",
            placeholder="Example: Hyderabad"
        )
    with c2:
        st.write("")
        st.write("")
        search = st.form_submit_button("🌍 Get Weather")

# ---------- WEATHER FUNCTIONS ----------
def weather_icon(code):
    icons = {
        0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️",
        45: "🌫️", 48: "🌫️",
        51: "🌦️", 53: "🌦️", 55: "🌧️",
        61: "🌧️", 63: "🌧️", 65: "🌧️",
        71: "❄️", 73: "❄️", 75: "❄️",
        80: "🌦️", 81: "🌧️", 82: "🌧️",
        95: "⛈️", 96: "⛈️", 99: "⛈️"
    }
    return icons.get(code, "🌡️")


def weather_name(code):
    names = {
        0: "Clear Sky", 1: "Mainly Clear",
        2: "Partly Cloudy", 3: "Cloudy",
        45: "Fog", 48: "Fog",
        51: "Light Drizzle", 53: "Drizzle",
        55: "Heavy Drizzle", 61: "Light Rain",
        63: "Rain", 65: "Heavy Rain",
        71: "Light Snow", 73: "Snow",
        75: "Heavy Snow", 80: "Rain Showers",
        81: "Rain Showers", 82: "Heavy Showers",
        95: "Thunderstorm", 96: "Thunderstorm",
        99: "Heavy Thunderstorm"
    }
    return names.get(code, "Weather")


def format_time(value):
    return pd.to_datetime(value).strftime("%I:%M %p")


# ---------- GET LIVE WEATHER ----------
if search:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        try:
            with st.spinner("Loading weather information..."):

                geo = requests.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={
                        "name": city.strip(),
                        "count": 1,
                        "language": "en"
                    },
                    timeout=20
                )
                geo.raise_for_status()
                geo_data = geo.json()

                if not geo_data.get("results"):
                    st.error("City not found. Please try another city.")
                    st.stop()

                place = geo_data["results"][0]

                response = requests.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": place["latitude"],
                        "longitude": place["longitude"],
                        "current": (
                            "temperature_2m,relative_humidity_2m,"
                            "wind_speed_10m,weather_code"
                        ),
                        "daily": (
                            "temperature_2m_max,temperature_2m_min,"
                            "weather_code,sunrise,sunset"
                        ),
                        "timezone": "auto",
                        "forecast_days": 5
                    },
                    timeout=20
                )
                response.raise_for_status()
                data = response.json()

            current = data["current"]
            daily = data["daily"]

            st.markdown(
                f"### 📍 {place['name']}, {place.get('country', '')}"
            )

            # Current weather
            icon = weather_icon(current["weather_code"])
            condition = weather_name(current["weather_code"])

            left, right = st.columns([3, 1])

            with left:
                st.markdown(f"""
                <div class="weather-hero">
                    <div style="font-size:65px">{icon}</div>
                    <div class="temp">{current['temperature_2m']}°C</div>
                    <h2>{condition}</h2>
                    <p>Current Weather</p>
                </div>
                """, unsafe_allow_html=True)

            with right:
                st.markdown(f"""
                <div class="sunrise">
                    <h2>🌅 Sunrise</h2>
                    <h2>{format_time(daily['sunrise'][0])}</h2>
                    <hr>
                    <h2>🌇 Sunset</h2>
                    <h2>{format_time(daily['sunset'][0])}</h2>
                </div>
                """, unsafe_allow_html=True)

            st.markdown(
                '<div class="section-heading">✨ Weather Details</div>',
                unsafe_allow_html=True
            )

            a, b, c = st.columns(3)

            with a:
                st.markdown(f"""
                <div class="metric-card blue">
                    <h2>🌡️</h2>
                    <h2>{current['temperature_2m']}°C</h2>
                    <p>Temperature</p>
                </div>
                """, unsafe_allow_html=True)

            with b:
                st.markdown(f"""
                <div class="metric-card teal">
                    <h2>💧</h2>
                    <h2>{current['relative_humidity_2m']}%</h2>
                    <p>Humidity</p>
                </div>
                """, unsafe_allow_html=True)

            with c:
                st.markdown(f"""
                <div class="metric-card purple">
                    <h2>💨</h2>
                    <h2>{current['wind_speed_10m']} km/h</h2>
                    <p>Wind Speed</p>
                </div>
                """, unsafe_allow_html=True)

            # Five day forecast
            st.markdown(
                '<div class="section-heading">📅 5 Days Forecast</div>',
                unsafe_allow_html=True
            )

            forecast_cols = st.columns(5)
            card_styles = ["f1", "f2", "f3", "f4", "f5"]

            for i in range(5):
                day = pd.to_datetime(daily["time"][i]).strftime("%a, %b %d")
                icon = weather_icon(daily["weather_code"][i])

                with forecast_cols[i]:
                    st.markdown(f"""
                    <div class="forecast-card {card_styles[i]}">
                        <h3>{day}</h3>
                        <h2>{icon}</h2>
                        <p>Max: <b>{daily['temperature_2m_max'][i]}°C</b></p>
                        <p>Min: <b>{daily['temperature_2m_min'][i]}°C</b></p>
                    </div>
                    """, unsafe_allow_html=True)

            # Temperature graph
            st.markdown(
                '<div class="section-heading">📈 Temperature Trend</div>',
                unsafe_allow_html=True
            )

            chart_data = pd.DataFrame({
                "Date": daily["time"],
                "Maximum Temperature": daily["temperature_2m_max"],
                "Minimum Temperature": daily["temperature_2m_min"]
            }).set_index("Date")

            st.line_chart(
                chart_data,
                color=["#FF9F1C", "#20D9FF"],
                height=300
            )

            st.success("Weather information loaded successfully! 🌈")

        except requests.RequestException:
            st.error("Weather service unavailable. Please try again.")
        except (KeyError, ValueError, IndexError):
            st.error("Unable to process weather information.")

else:
    st.info("👆 Enter your city and click Get Weather to start.")
    st.markdown("""
    <div class="weather-hero">
        <div style="font-size:65px">🌤️ 🌈 ☀️</div>
        <h2>Welcome to Your Weather Dashboard!</h2>
        <p>Discover current weather and a five-day forecast for your city.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown(
    "<p style='text-align:center;color:#b8c9ee;'>"
    "Made with ❤️ using Python and Streamlit</p>",
    unsafe_allow_html=True
)