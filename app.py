# ============================================================
#  app.py  —  Smart Farming Advice Agent
#  IBM watsonx.ai + IBM Granite + Flask
# ============================================================
#
#  Quick-start:
#    1. Copy .env.example → .env and fill in your IBM credentials
#    2. pip install -r requirements.txt
#    3. python app.py
#
# ============================================================

import os
import sys
import json
import uuid
import logging
from pathlib import Path
from datetime import datetime
from flask import (
    Flask, render_template, request, jsonify,
    session, redirect, url_for
)
from flask_cors import CORS
from dotenv import load_dotenv

# ── Resolve paths relative to this file so app runs from any directory ────────
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# ── Load environment variables from smart_farming_agent/.env ─────────────────
load_dotenv(BASE_DIR / ".env")

# ── Local modules ─────────────────────────────────────────────────────────────
from modules.watsonx_client   import watsonx
from modules.agent_instructions import (
    build_system_prompt,
    get_agent_info,
    QUICK_TOPICS,
    AGENT_NAME,
)
from modules.market_data import (
    get_simulated_mandi_prices,
    get_weather_advisory,
    GOVERNMENT_SCHEMES,
    MSP_2024_25,
)

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("smart_farming")

# ── Flask app — template/static folders pinned to BASE_DIR ───────────────────
app = Flask(__name__,
            template_folder=str(BASE_DIR / "templates"),
            static_folder=str(BASE_DIR / "static"))
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev_secret_please_change")
CORS(app)

# ── In-memory conversation store  (use Redis/DB in production) ────────────────
conversation_store: dict[str, list] = {}

# ─────────────────────────────────────────────────────────────────────────────
#  Helper utilities
# ─────────────────────────────────────────────────────────────────────────────

def _get_session_id() -> str:
    """Return (or create) a unique session identifier."""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return session["session_id"]


def _get_history(session_id: str) -> list:
    return conversation_store.get(session_id, [])


def _save_history(session_id: str, history: list) -> None:
    conversation_store[session_id] = history[-30:]   # keep last 30 turns


def _check_quick_topic(message: str) -> str | None:
    """Return a quick answer for known scheme/keyword queries, or None."""
    msg_lower = message.lower()
    for keyword, answer in QUICK_TOPICS.items():
        if keyword.lower() in msg_lower:
            return answer
    return None


# ─────────────────────────────────────────────────────────────────────────────
#  Routes — Pages
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Landing / home page."""
    weather = get_weather_advisory()
    prices  = get_simulated_mandi_prices(top_n=8)
    return render_template("index.html",
                           agent_name=AGENT_NAME,
                           weather=weather,
                           prices=prices,
                           year=datetime.now().year)


@app.route("/dashboard")
def dashboard():
    """Farmer dashboard — overview of all modules."""
    weather = get_weather_advisory()
    prices  = get_simulated_mandi_prices(top_n=6)
    schemes = GOVERNMENT_SCHEMES[:4]
    return render_template("dashboard.html",
                           agent_name=AGENT_NAME,
                           weather=weather,
                           prices=prices,
                           schemes=schemes,
                           year=datetime.now().year)


@app.route("/chat")
def chat():
    """AI Chat Interface page."""
    session_id = _get_session_id()
    history    = _get_history(session_id)
    return render_template("chat.html",
                           agent_name=AGENT_NAME,
                           history=history,
                           session_id=session_id,
                           year=datetime.now().year)


@app.route("/crop")
def crop():
    """Crop Recommendation page."""
    return render_template("crop.html",
                           agent_name=AGENT_NAME,
                           year=datetime.now().year)


@app.route("/soil")
def soil():
    """Soil & Fertilizer Recommendation page."""
    return render_template("soil.html",
                           agent_name=AGENT_NAME,
                           year=datetime.now().year)


@app.route("/pest")
def pest():
    """Pest & Disease Assistant page."""
    return render_template("pest.html",
                           agent_name=AGENT_NAME,
                           year=datetime.now().year)


@app.route("/weather")
def weather_page():
    """Weather Advisory page."""
    city    = request.args.get("city", os.getenv("WEATHER_DEFAULT_CITY", "New Delhi"))
    weather = get_weather_advisory(city)
    return render_template("weather.html",
                           agent_name=AGENT_NAME,
                           weather=weather,
                           year=datetime.now().year)


@app.route("/market")
def market():
    """Market Prices Dashboard page."""
    crop_filter = request.args.get("crop")
    prices      = get_simulated_mandi_prices(crop=crop_filter, top_n=20)
    all_crops   = list(MSP_2024_25.keys())
    return render_template("market.html",
                           agent_name=AGENT_NAME,
                           prices=prices,
                           all_crops=all_crops,
                           selected_crop=crop_filter,
                           year=datetime.now().year)


@app.route("/schemes")
def schemes():
    """Government Agricultural Schemes page."""
    category    = request.args.get("category")
    all_schemes = GOVERNMENT_SCHEMES
    categories  = sorted({s["category"] for s in all_schemes})
    if category:
        filtered = [s for s in all_schemes if s["category"] == category]
    else:
        filtered = all_schemes
    return render_template("schemes.html",
                           agent_name=AGENT_NAME,
                           schemes=filtered,
                           categories=categories,
                           selected_category=category,
                           year=datetime.now().year)


@app.route("/settings")
def settings():
    """Agent Settings & Configuration page."""
    info = get_agent_info()
    return render_template("settings.html",
                           agent_name=AGENT_NAME,
                           agent_info=info,
                           model_id=os.getenv("GRANITE_MODEL_ID", "ibm/granite-13b-chat-v2"),
                           watsonx_url=os.getenv("IBM_WATSONX_URL", ""),
                           project_configured=bool(os.getenv("IBM_PROJECT_ID")),
                           api_key_configured=bool(os.getenv("IBM_API_KEY")),
                           year=datetime.now().year)


# ─────────────────────────────────────────────────────────────────────────────
#  API Routes — JSON endpoints
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/chat", methods=["POST"])
def api_chat():
    """
    POST /api/chat
    Body (JSON): { "message": "...", "context": {...optional extra context...} }
    Returns:     { "reply": "...", "session_id": "..." }
    """
    data       = request.get_json(force=True) or {}
    user_msg   = (data.get("message") or "").strip()
    extra_ctx  = data.get("context", {})          # optional dict from frontend

    if not user_msg:
        return jsonify({"error": "Empty message"}), 400

    session_id = _get_session_id()
    history    = _get_history(session_id)

    # 1. Check quick-topic shortcuts first (saves API tokens)
    quick = _check_quick_topic(user_msg)
    if quick:
        reply = quick
    else:
        # 2. Build dynamic context string (weather, location, etc.)
        dynamic_ctx = ""
        if extra_ctx.get("city"):
            w = get_weather_advisory(extra_ctx["city"])
            dynamic_ctx += (
                f"Current weather in {w['city']}: {w['temp']}°C, "
                f"{w['description']}, Humidity {w['humidity']}%.\n"
            )
        if extra_ctx.get("crop"):
            dynamic_ctx += f"Farmer is asking about crop: {extra_ctx['crop']}.\n"
        if extra_ctx.get("state"):
            dynamic_ctx += f"Farmer's state/region: {extra_ctx['state']}.\n"

        system_prompt = build_system_prompt(extra_context=dynamic_ctx)

        # 3. Call Granite model
        reply = watsonx.generate(
            system_prompt=system_prompt,
            user_message=user_msg,
            conversation_history=history,
        )

    # 4. Save to history
    history.append({"role": "user",      "content": user_msg})
    history.append({"role": "assistant", "content": reply})
    _save_history(session_id, history)

    logger.info("Chat [%s]: Q=%r | A=%r", session_id[:8], user_msg[:80], reply[:80])
    return jsonify({"reply": reply, "session_id": session_id})


@app.route("/api/crop-recommend", methods=["POST"])
def api_crop_recommend():
    """
    POST /api/crop-recommend
    Body: { "state": "...", "soil_type": "...", "season": "...",
            "water_availability": "...", "previous_crop": "..." }
    """
    data  = request.get_json(force=True) or {}
    state = data.get("state", "")
    soil  = data.get("soil_type", "")
    season= data.get("season", "")
    water = data.get("water_availability", "")
    prev  = data.get("previous_crop", "")

    prompt = (
        f"Recommend the top 5 suitable crops for a farmer in {state or 'India'} "
        f"with {soil or 'mixed'} soil, {season or 'Kharif'} season, "
        f"{water or 'moderate'} water availability"
        + (f", previously grown {prev}" if prev else "")
        + ". For each crop provide: name, variety, expected yield per acre, "
          "water requirement, key input cost, and one important tip."
    )
    system_prompt = build_system_prompt()
    reply = watsonx.generate(system_prompt=system_prompt, user_message=prompt)
    return jsonify({"recommendations": reply})


@app.route("/api/soil-advice", methods=["POST"])
def api_soil_advice():
    """
    POST /api/soil-advice
    Body: { "soil_type": "...", "ph": "...", "crop": "...", "state": "...",
            "deficiency_symptoms": "..." }
    """
    data  = request.get_json(force=True) or {}
    prompt = (
        f"Provide a complete fertilizer and soil management plan for "
        f"{data.get('crop','general crops')} grown in "
        f"{data.get('soil_type','unknown')} soil with pH {data.get('ph','unknown')} "
        f"in {data.get('state','India')}. "
        + (f"Observed deficiency symptoms: {data['deficiency_symptoms']}. " if data.get("deficiency_symptoms") else "")
        + "Include organic and inorganic options, application schedule, and safety precautions."
    )
    system_prompt = build_system_prompt()
    reply = watsonx.generate(system_prompt=system_prompt, user_message=prompt)
    return jsonify({"advice": reply})


@app.route("/api/pest-diagnose", methods=["POST"])
def api_pest_diagnose():
    """
    POST /api/pest-diagnose
    Body: { "crop": "...", "symptoms": "...", "affected_part": "...", "state": "..." }
    """
    data  = request.get_json(force=True) or {}
    prompt = (
        f"Diagnose the pest or disease problem on {data.get('crop','crop')} "
        f"in {data.get('state','India')}. "
        f"Symptoms described: {data.get('symptoms','unspecified')}. "
        f"Affected plant part: {data.get('affected_part','general')}. "
        "Provide: likely cause, identification tips, immediate action, "
        "IPM treatment (biological + chemical with dose), prevention, and safety warnings."
    )
    system_prompt = build_system_prompt()
    reply = watsonx.generate(system_prompt=system_prompt, user_message=prompt)
    return jsonify({"diagnosis": reply})


@app.route("/api/weather-advice", methods=["GET"])
def api_weather_advice():
    """GET /api/weather-advice?city=Nagpur"""
    city    = request.args.get("city", os.getenv("WEATHER_DEFAULT_CITY", "New Delhi"))
    weather = get_weather_advisory(city)
    return jsonify(weather)


@app.route("/api/market-prices", methods=["GET"])
def api_market_prices():
    """GET /api/market-prices?crop=Wheat&n=15"""
    crop  = request.args.get("crop")
    top_n = int(request.args.get("n", 15))
    data  = get_simulated_mandi_prices(crop=crop, top_n=top_n)
    return jsonify(data)


@app.route("/api/schemes", methods=["GET"])
def api_schemes():
    """GET /api/schemes?category=Credit"""
    category = request.args.get("category")
    if category:
        result = [s for s in GOVERNMENT_SCHEMES if s["category"] == category]
    else:
        result = GOVERNMENT_SCHEMES
    return jsonify(result)


@app.route("/api/clear-chat", methods=["POST"])
def api_clear_chat():
    """POST /api/clear-chat — resets conversation history for the current session."""
    session_id = _get_session_id()
    conversation_store.pop(session_id, None)
    return jsonify({"status": "ok", "message": "Conversation cleared."})


@app.route("/api/health", methods=["GET"])
def api_health():
    """Health-check endpoint for monitoring / deployment."""
    return jsonify({
        "status":    "ok",
        "agent":     AGENT_NAME,
        "model":     os.getenv("GRANITE_MODEL_ID", "ibm/granite-13b-chat-v2"),
        "api_ready": bool(os.getenv("IBM_API_KEY") and os.getenv("IBM_PROJECT_ID")),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    })


# ─────────────────────────────────────────────────────────────────────────────
#  Error handlers
# ─────────────────────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html", agent_name=AGENT_NAME, year=datetime.now().year), 404


@app.errorhandler(500)
def server_error(e):
    logger.error("Server error: %s", e)
    return render_template("500.html", agent_name=AGENT_NAME, year=datetime.now().year), 500


# ─────────────────────────────────────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    host  = os.getenv("FLASK_HOST", "0.0.0.0")
    port  = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    logger.info("Starting %s on http://%s:%d  (debug=%s)", AGENT_NAME, host, port, debug)
    app.run(host=host, port=port, debug=debug)
