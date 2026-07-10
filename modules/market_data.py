# ============================================================
#  market_data.py  —  Crop Market Prices & Government Schemes
#  Smart Farming Advice Agent
#  In production: replace stub data with a live API call
#  (e.g. Agmarknet, data.gov.in commodity price API).
# ============================================================

import os
import random
import datetime
import requests
import logging

logger = logging.getLogger(__name__)

# ── Minimum Support Price (MSP) 2024-25 — ₹ per quintal ──────────────────────
MSP_2024_25 = {
    "Paddy (Common)":       2300,
    "Paddy (Grade A)":      2320,
    "Jowar (Hybrid)":       3371,
    "Jowar (Maldandi)":     3421,
    "Bajra":                2625,
    "Maize":                2225,
    "Ragi":                 4290,
    "Arhar (Tur)":          7550,
    "Moong":                8682,
    "Urad":                 7400,
    "Groundnut":            6783,
    "Sunflower Seed":       7280,
    "Soybean (Yellow)":     4892,
    "Sesame":              9267,
    "Nigerseed":            7734,
    "Cotton (Medium Staple)": 7121,
    "Cotton (Long Staple)":   7521,
    "Wheat":                2275,
    "Barley":               1735,
    "Gram":                 5440,
    "Lentil (Masur)":       6425,
    "Rapeseed/Mustard":     5950,
    "Safflower":            5800,
    "Jute":                 5335,
    "Copra (Ball)":        11582,
    "Copra (Milling)":     11535,
    "Sugarcane":              340,
}

# ── Representative mandi price ranges (₹/quintal) — update from API ──────────
MANDI_PRICE_RANGES = {
    "Wheat":          (2200, 2700),
    "Rice":           (2100, 2600),
    "Paddy":          (2200, 2400),
    "Maize":          (1900, 2400),
    "Soybean":        (4500, 5200),
    "Cotton":         (6500, 8000),
    "Onion":          (800,  3500),
    "Potato":         (500,  1800),
    "Tomato":         (300,  4000),
    "Mustard":        (5500, 6800),
    "Chickpea (Gram)":(5000, 6000),
    "Arhar Dal":      (7200, 9000),
    "Moong Dal":      (8000,10000),
    "Groundnut":      (6000, 7500),
    "Bajra":          (2400, 2900),
    "Jowar":          (3000, 3800),
    "Sugarcane":      (320,  380),
    "Turmeric":       (8000,15000),
    "Ginger":         (5000,20000),
    "Banana":         (800,  2000),
    "Mango":          (2000,10000),
}

# ── Major mandis with state ───────────────────────────────────────────────────
MAJOR_MANDIS = [
    {"name": "Azadpur",        "city": "Delhi",      "state": "Delhi"},
    {"name": "Khanna",         "city": "Ludhiana",   "state": "Punjab"},
    {"name": "Lasalgaon",      "city": "Nashik",     "state": "Maharashtra"},
    {"name": "Rajkot APMC",    "city": "Rajkot",     "state": "Gujarat"},
    {"name": "Warangal APMC",  "city": "Warangal",   "state": "Telangana"},
    {"name": "Mysuru APMC",    "city": "Mysuru",     "state": "Karnataka"},
    {"name": "Patna",          "city": "Patna",      "state": "Bihar"},
    {"name": "Indore APMC",    "city": "Indore",     "state": "Madhya Pradesh"},
    {"name": "Kolkata APMC",   "city": "Kolkata",    "state": "West Bengal"},
    {"name": "Kochi",          "city": "Kochi",      "state": "Kerala"},
]

# ── Government schemes ────────────────────────────────────────────────────────
GOVERNMENT_SCHEMES = [
    {
        "name": "PM-KISAN",
        "full_name": "Pradhan Mantri Kisan Samman Nidhi",
        "benefit": "₹6,000/year direct income support in 3 instalments",
        "eligibility": "Small & marginal farmers with cultivable land",
        "how_to_apply": "Online at pmkisan.gov.in or nearest CSC",
        "url": "https://pmkisan.gov.in",
        "category": "Income Support",
        "icon": "bi-cash-coin",
    },
    {
        "name": "PMFBY",
        "full_name": "Pradhan Mantri Fasal Bima Yojana",
        "benefit": "Crop insurance at 2% premium (Kharif) / 1.5% (Rabi)",
        "eligibility": "All farmers including sharecroppers & tenant farmers",
        "how_to_apply": "Through bank/cooperative at the time of crop loan",
        "url": "https://pmfby.gov.in",
        "category": "Crop Insurance",
        "icon": "bi-shield-check",
    },
    {
        "name": "Kisan Credit Card",
        "full_name": "Kisan Credit Card Scheme",
        "benefit": "Short-term credit at 4% interest (after 2% subvention)",
        "eligibility": "All farmers, sharecroppers, SHG members",
        "how_to_apply": "Apply at any nationalised bank or cooperative bank",
        "url": "https://www.nabard.org/content.aspx?id=591",
        "category": "Credit",
        "icon": "bi-credit-card",
    },
    {
        "name": "Soil Health Card",
        "full_name": "Soil Health Card Scheme",
        "benefit": "Free soil testing + nutrient management report every 2 yrs",
        "eligibility": "All farmers",
        "how_to_apply": "Contact nearest agriculture department / gram panchayat",
        "url": "https://soilhealth.dac.gov.in",
        "category": "Soil & Input",
        "icon": "bi-geo-alt",
    },
    {
        "name": "PM-KUSUM",
        "full_name": "Pradhan Mantri Kisan Urja Suraksha evam Utthan Mahabhiyan",
        "benefit": "Solar pump subsidy (60–90%) for irrigation",
        "eligibility": "Individual farmers / FPOs / Water User Associations",
        "how_to_apply": "State nodal agencies / MNRE portal",
        "url": "https://mnre.gov.in/solar/schemes",
        "category": "Energy & Irrigation",
        "icon": "bi-sun",
    },
    {
        "name": "e-NAM",
        "full_name": "National Agriculture Market",
        "benefit": "Online transparent price discovery across 1000+ mandis",
        "eligibility": "Registered farmers with any APMC commodity",
        "how_to_apply": "Register at enam.gov.in through your APMC/mandi",
        "url": "https://enam.gov.in",
        "category": "Market Access",
        "icon": "bi-shop",
    },
    {
        "name": "PMKSY",
        "full_name": "Pradhan Mantri Krishi Sinchai Yojana",
        "benefit": "Drip/sprinkler irrigation subsidy (up to 55–90%)",
        "eligibility": "Individual farmers, FPOs, SHGs, cooperatives",
        "how_to_apply": "State agriculture department / district horticulture office",
        "url": "https://pmksy.gov.in",
        "category": "Energy & Irrigation",
        "icon": "bi-droplet",
    },
    {
        "name": "ATMA",
        "full_name": "Agricultural Technology Management Agency",
        "benefit": "Free training, demonstrations, farm school & extension support",
        "eligibility": "All farmers — priority to small, marginal & women farmers",
        "how_to_apply": "Block Technology Team (BTT) in your district",
        "url": "https://atma-india.net",
        "category": "Training & Extension",
        "icon": "bi-mortarboard",
    },
    {
        "name": "NMOOP",
        "full_name": "National Mission on Oilseeds and Oil Palm",
        "benefit": "Input subsidy, breeder seed, minikit for oilseed crops",
        "eligibility": "Oilseed-growing farmers in target states",
        "how_to_apply": "State agriculture department / district office",
        "url": "https://nmoop.gov.in",
        "category": "Soil & Input",
        "icon": "bi-flower1",
    },
    {
        "name": "GrAMs",
        "full_name": "Gramin Agricultural Markets",
        "benefit": "Development of 22,000 rural haats as retail markets",
        "eligibility": "Farmers near notified rural haats",
        "how_to_apply": "Local panchayat / district administration",
        "url": "https://dac.gov.in",
        "category": "Market Access",
        "icon": "bi-basket",
    },
]


def get_simulated_mandi_prices(crop: str | None = None, top_n: int = 15) -> list:
    """
    Returns a list of simulated mandi price records.
    In production: replace with a call to data.gov.in or Agmarknet API.
    """
    today = datetime.date.today().strftime("%d %b %Y")
    records = []
    crops = [crop] if crop else list(MANDI_PRICE_RANGES.keys())[:top_n]

    for c in crops:
        lo, hi = MANDI_PRICE_RANGES.get(c, (1000, 5000))
        price  = random.randint(lo, hi)
        msp    = MSP_2024_25.get(c)
        trend  = random.choice(["↑ Rising", "↓ Falling", "→ Stable"])
        mandi  = random.choice(MAJOR_MANDIS)
        records.append({
            "crop":    c,
            "mandi":   mandi["name"],
            "city":    mandi["city"],
            "state":   mandi["state"],
            "price":   price,
            "msp":     msp,
            "trend":   trend,
            "date":    today,
            "above_msp": (price >= msp) if msp else None,
        })
    return records


def get_weather_advisory(city: str | None = None) -> dict:
    """
    Fetches weather from OpenWeatherMap and returns farming-relevant advisory.
    Falls back to a canned demo response if WEATHER_API_KEY is not set.
    """
    api_key = os.getenv("WEATHER_API_KEY", "")
    city    = city or os.getenv("WEATHER_DEFAULT_CITY", "New Delhi")

    if not api_key:
        return _demo_weather(city)

    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={api_key}&units=metric"
        )
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        return _parse_weather(data)
    except Exception as exc:
        logger.warning("Weather API error: %s — using demo data", exc)
        return _demo_weather(city)


def _parse_weather(data: dict) -> dict:
    temp    = data["main"]["temp"]
    humidity= data["main"]["humidity"]
    desc    = data["weather"][0]["description"].title()
    wind    = data["wind"]["speed"]
    city    = data.get("name", "Unknown")

    advisory = []
    if temp > 38:
        advisory.append("Extreme heat alert — avoid field work 11 AM–4 PM. Increase irrigation.")
    elif temp < 5:
        advisory.append("Frost risk — cover sensitive crops or use anti-frost irrigation.")
    if humidity > 80:
        advisory.append("High humidity — scout for fungal diseases (blast, blight, rust).")
    if wind > 10:
        advisory.append("High winds — avoid spraying pesticides/herbicides today.")
    if not advisory:
        advisory.append("Conditions look good for regular field operations.")

    return {
        "city":       city,
        "temp":       round(temp, 1),
        "humidity":   humidity,
        "description":desc,
        "wind_speed": wind,
        "advisory":   advisory,
        "icon":       data["weather"][0]["icon"],
        "demo":       False,
    }


def _demo_weather(city: str) -> dict:
    """Canned weather demo when API key is absent."""
    today = datetime.date.today()
    month = today.month
    # Seasonal estimates for India
    if 3 <= month <= 6:
        temp, hum, desc = 36, 45, "Clear Sky"
        advisory = [
            "Hot and dry — irrigate wheat/vegetable crops in the evening.",
            "Avoid midday spraying — spray early morning for better efficacy.",
        ]
    elif 7 <= month <= 9:
        temp, hum, desc = 28, 82, "Partly Cloudy with Rain Likely"
        advisory = [
            "High humidity — scout Kharif crops for blast, blight, and rust.",
            "Avoid urea top-dressing before predicted rain to prevent run-off.",
        ]
    else:
        temp, hum, desc = 18, 60, "Cool and Partly Cloudy"
        advisory = [
            "Good conditions for Rabi crop sowing and transplanting.",
            "Watch for aphids on mustard — economic threshold 10 aphids/plant.",
        ]
    return {
        "city":       city,
        "temp":       temp,
        "humidity":   hum,
        "description":desc,
        "wind_speed": 8,
        "advisory":   advisory,
        "icon":       "01d",
        "demo":       True,
    }
