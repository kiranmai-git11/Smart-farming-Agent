# 🌾 Kiranmai Kandhari — AI-Powered Smart Farming Advisor

> Powered by **IBM watsonx.ai** · **IBM Granite** · **Flask**

A full-stack AI-powered Smart Farming Advice Agent that helps Indian farmers with **crop recommendations, soil & fertilizer guidance, pest & disease diagnosis, weather advisories, mandi market prices, and government schemes** — available in 10 Indian languages.

---

## ✨ Features

| Module | Description |
|--------|-------------|
| 🤖 **AI Chat** | Natural language Q&A with IBM Granite in English + 9 regional languages |
| 🌾 **Crop Recommendations** | Personalised crop suggestions by soil, season, state, and water availability |
| 🧪 **Soil & Fertilizer** | Complete NPK schedules, organic options, soil pH management |
| 🐛 **Pest & Disease Diagnosis** | Symptom-based IPM diagnosis with chemical + biological treatment |
| 🌦️ **Weather Advisory** | Real-time weather data → farming-specific action tips |
| 📊 **Market Prices** | Simulated mandi prices with MSP comparison and trend indicators |
| 🏛️ **Government Schemes** | PM-KISAN, PMFBY, KCC, Soil Health Card, e-NAM, PM-KUSUM and more |
| ⚙️ **Settings & Config** | View agent config, customisation guide, and setup instructions |
| 🌙 **Dark Mode** | One-click toggle, respects system preference |
| 📱 **Mobile Responsive** | Bootstrap 5 — works on all screen sizes |

---

## 🏗️ Project Structure

```
smart_farming_agent/
│
├── app.py                          # Flask application entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── .env                            # Your local credentials (DO NOT COMMIT)
│
├── modules/
│   ├── __init__.py
│   ├── agent_instructions.py       # ★ CUSTOMISE AGENT BEHAVIOUR HERE ★
│   ├── watsonx_client.py           # IBM watsonx.ai + Granite integration
│   └── market_data.py              # Market prices, schemes, weather data
│
├── templates/
│   ├── base.html                   # Base layout (navbar, footer)
│   ├── index.html                  # Landing page
│   ├── dashboard.html              # Farmer dashboard
│   ├── chat.html                   # AI Chat interface
│   ├── crop.html                   # Crop recommendation module
│   ├── soil.html                   # Soil & fertilizer advisor
│   ├── pest.html                   # Pest & disease diagnosis
│   ├── weather.html                # Weather advisory
│   ├── market.html                 # Mandi price dashboard
│   ├── schemes.html                # Government schemes
│   ├── settings.html               # Agent configuration & setup guide
│   ├── 404.html
│   └── 500.html
│
└── static/
    ├── css/
    │   └── main.css                # Full stylesheet with dark mode
    └── js/
        ├── main.js                 # Global JS (dark mode, toast, utils)
        ├── chat.js                 # Chat interface logic
        └── modules.js              # Shared AJAX helpers
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- IBM Cloud account (free tier works)
- IBM watsonx.ai instance

### 1. Clone / Download the project

Open a terminal in the `Smart Farming` root folder (where `venv\` lives).

### 2. Create a virtual environment

```powershell
python -m venv venv
```

**Activate the virtual environment:**

```powershell
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (Command Prompt)
venv\Scripts\activate.bat

# Linux / macOS
source venv/bin/activate
```

### 3. Install dependencies

```powershell
pip install -r smart_farming_agent\requirements.txt
```

### 4. Configure environment variables

```powershell
# Windows — copy the template
copy smart_farming_agent\.env.example smart_farming_agent\.env

# Then open smart_farming_agent\.env and fill in your credentials
```

Required values in `smart_farming_agent\.env`:

```
IBM_API_KEY=your_ibm_cloud_api_key
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
IBM_PROJECT_ID=your_watsonx_project_id
GRANITE_MODEL_ID=ibm/granite-13b-chat-v2
FLASK_SECRET_KEY=your_long_random_secret
```

### 5. Run the application

```powershell
python smart_farming_agent\app.py
```

Open your browser at **http://localhost:5000**

> **Demo Mode**: If IBM credentials are not configured, the app runs in demo mode with canned responses — great for testing the UI.

---

## 🔑 IBM watsonx.ai Setup

### Step 1 — Create IBM Cloud Account
Visit [cloud.ibm.com](https://cloud.ibm.com) → Sign up (Lite tier is free)

### Step 2 — Create watsonx.ai Studio Instance
1. IBM Cloud Catalog → AI/ML → **watsonx.ai Studio**
2. Select region: **us-south** (recommended)
3. Click **Create**

### Step 3 — Create a Project
1. Open watsonx.ai → **New Project** → Create an empty project
2. Copy the **Project ID** from Project Settings → General

### Step 4 — Generate API Key
1. IBM Cloud → Manage → **Access (IAM)**
2. **API Keys** → **Create an IBM Cloud API key**
3. Copy the key immediately (shown only once)

### Step 5 — Add to .env
```
IBM_API_KEY=<AEMxp8UN_ce_q_ZMmYyy-dcQjg4siTjIggjCqcL0JZa6>
IBM_PROJECT_ID=<cbd34cbb-55f0-4e0b-afdc-f65855ae6a6e>
```

### Available Granite Models
| Model ID | Description |
|----------|-------------|
| `ibm/granite-13b-chat-v2` | Best for farming chat (recommended) |
| `ibm/granite-8b-code-instruct` | Code-focused tasks |
| `ibm/granite-7b-lab` | Lighter/faster model |

---

## 🎛️ Customising the AI Agent

The entire agent behaviour is controlled by **`modules/agent_instructions.py`**.
You can edit any of the 9 sections without touching `app.py`:

| Section | Variable | What to Change |
|---------|----------|----------------|
| Identity | `AGENT_NAME`, `AGENT_PERSONA` | Agent name, background, role |
| Communication | `COMMUNICATION_STYLE` | Tone, verbosity, answer length |
| Languages | `SUPPORTED_LANGUAGES` | Add/remove regional languages |
| Expertise | `EXPERTISE_DOMAINS` | Enable/disable farming modules |
| Regional | `REGIONAL_KNOWLEDGE` | Add new states with local crop data |
| Safety | `SAFETY_GUIDELINES` | Pesticide/financial safety rules |
| Format | `RESPONSE_FORMAT` | Markdown structure templates |
| Fallback | `FALLBACK_INSTRUCTIONS` | Uncertainty handling |
| Quick Topics | `QUICK_TOPICS` dict | Keyword → canned response (saves tokens) |

### Example: Change agent language to Bengali

In `modules/agent_instructions.py`:
```python
COMMUNICATION_STYLE = """
Always respond in Bengali (বাংলা) unless explicitly asked otherwise.
Use familiar farming terms understood by Bengali farmers in West Bengal.
"""
```

### Example: Add a new state

```python
REGIONAL_KNOWLEDGE += """
HIMACHAL PRADESH:
- Major crops: Apple, Potato, Wheat, Maize, Off-season vegetables
- Key issues: Hailstorm damage to apple orchards, codling moth, scab disease
- Key seasons: March–June (summer), Oct–Nov (rabi sowing)
- Mandi hubs: Shimla, Solan
"""
```

---

## 🌐 Adding Live Market Prices (Production)

Replace the `get_simulated_mandi_prices()` function in `modules/market_data.py` with a real API call:

### Option 1 — data.gov.in (free, official)
```python
import requests

def get_live_prices(state, commodity, limit=20):
    url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": limit,
        "filters[State.keyword]": state,
        "filters[Commodity]": commodity,
    }
    r = requests.get(url, params=params, timeout=10)
    return r.json()["records"]
```

### Option 2 — Agmarknet Portal
Register at [agmarknet.gov.in](https://agmarknet.gov.in) for the official API.

---

## 🌦️ Weather API Setup

1. Sign up at [openweathermap.org](https://openweathermap.org) (free 1000 calls/day)
2. Get your API key
3. Add to `.env`: `WEATHER_API_KEY=your_key`

---

## 🐳 Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
```

```bash
docker build -t krishimitra .
docker run -p 5000:5000 --env-file .env krishimitra
```

---

## ☁️ Cloud Deployment

### IBM Code Engine (Recommended)
```bash
# Install IBM Cloud CLI
ibmcloud login
ibmcloud target -r us-south -g default

# Create Code Engine project
ibmcloud ce project create --name kiranmai Kandhari

# Deploy
ibmcloud ce app create \
  --name krishimitra \
  --image docker.io/yourhub/kiranmai Kandhari
:latest \
  --env-from-secret krishimitra-secrets \
  --port 5000
```

### Heroku
```bash
# Procfile
echo "web: gunicorn app:app --bind 0.0.0.0:\$PORT" > Procfile
heroku create kiranmai kandhari-app
heroku config:set IBM_API_KEY=xxx IBM_PROJECT_ID=xxx FLASK_SECRET_KEY=xxx
git push heroku main
```

### Render.com
1. Connect GitHub repo
2. Build command: `pip install -r requirements.txt`
3. Start command: `gunicorn app:app`
4. Add environment variables in Render dashboard

---

## 🔒 Security Checklist

- [x] IBM credentials stored in `.env` (never hardcoded)
- [x] `.env` is in `.gitignore`
- [x] `FLASK_SECRET_KEY` set to a long random string in production
- [x] `FLASK_DEBUG=False` in production
- [x] User messages HTML-escaped before display (XSS protection)
- [x] No harmful commands in agent safety guidelines
- [ ] Add rate limiting with `flask-limiter` for production
- [ ] Add HTTPS (SSL) via nginx or cloud load balancer in production
- [ ] Use Redis for conversation storage in multi-worker deployments

---

## 📦 Requirements

```
flask>=3.0.0
python-dotenv>=1.0.0
ibm-watsonx-ai>=0.2.6
requests>=2.31.0
gunicorn>=21.2.0
Werkzeug>=3.0.0
flask-cors>=4.0.0
```

---

## 🗺️ API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home page |
| GET | `/dashboard` | Farmer dashboard |
| GET | `/chat` | AI Chat interface |
| GET | `/crop` | Crop recommendations page |
| GET | `/soil` | Soil & fertilizer page |
| GET | `/pest` | Pest & disease page |
| GET | `/weather?city=Nagpur` | Weather advisory |
| GET | `/market?crop=Wheat` | Market prices |
| GET | `/schemes?category=Credit` | Government schemes |
| GET | `/settings` | Agent settings |
| **POST** | `/api/chat` | **AI chat endpoint** |
| POST | `/api/crop-recommend` | Crop recommendations |
| POST | `/api/soil-advice` | Soil/fertilizer plan |
| POST | `/api/pest-diagnose` | Pest/disease diagnosis |
| GET | `/api/weather-advice?city=X` | Weather JSON |
| GET | `/api/market-prices?crop=X` | Market prices JSON |
| GET | `/api/schemes?category=X` | Schemes JSON |
| POST | `/api/clear-chat` | Clear conversation |
| GET | `/api/health` | Health check |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-module`
3. Commit changes: `git commit -am 'Add new module'`
4. Push: `git push origin feature/new-module`
5. Open a Pull Request

---

## 📞 Farmer Helplines

| Service | Contact |
|---------|---------|
| Kisan Call Centre | **1800-180-1551** (Free, 24/7) |
| PM-KISAN Helpline | **155261 / 011-24300606** |
| Farmer Portal | [farmer.gov.in](https://farmer.gov.in) |
| PM-KISAN | [pmkisan.gov.in](https://pmkisan.gov.in) |
| PMFBY Insurance | [pmfby.gov.in](https://pmfby.gov.in) |
| e-NAM Market | [enam.gov.in](https://enam.gov.in) |

---

## ⚠️ Disclaimer

This application is built for **educational purposes**. Always verify critical farming decisions — especially chemical doses, pesticide applications, and financial commitments — with your local **Krishi Vigyan Kendra (KVK)** or licensed agricultural extension officer.

---

## 🏷️ License

MIT License — Free to use, modify, and distribute.

---

*Built with ❤️ for Indian farmers · Powered by IBM watsonx.ai & IBM Granite*
