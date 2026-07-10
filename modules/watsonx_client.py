# ============================================================
#  watsonx_client.py  —  IBM watsonx.ai Granite Integration
#  Smart Farming Advice Agent
# ============================================================

import os
import logging
from typing import Optional
from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

logger = logging.getLogger(__name__)


class WatsonxClient:
    """
    Thin wrapper around IBM watsonx.ai ModelInference for the Granite model.
    Handles authentication, prompt construction, and inference calls.
    """

    def __init__(self):
        self.api_key    = os.getenv("IBM_API_KEY", "")
        self.url        = self._normalise_url(
                              os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
                          )
        self.project_id = os.getenv("IBM_PROJECT_ID", "")
        self.model_id   = os.getenv("GRANITE_MODEL_ID", "ibm/granite-8b-code-instruct")

        # Generation hyper-parameters (overridable from .env)
        self.max_tokens          = int(os.getenv("AGENT_MAX_TOKENS", "512"))
        self.temperature         = float(os.getenv("AGENT_TEMPERATURE", "0.7"))
        self.top_p               = float(os.getenv("AGENT_TOP_P", "0.9"))
        self.repetition_penalty  = float(os.getenv("AGENT_REPETITION_PENALTY", "1.1"))

        self._model: Optional[ModelInference] = None
        self._initialised = False

    @staticmethod
    def _normalise_url(url: str) -> str:
        """
        Convert Cloud Pak for Data / Dallas-style URLs to the correct
        public IBM Cloud ml endpoint for the same region.
        Examples:
          https://au-syd.dai.cloud.ibm.com  → https://au-syd.ml.cloud.ibm.com
          https://us-south.dai.cloud.ibm.com → https://us-south.ml.cloud.ibm.com
          https://eu-de.dai.cloud.ibm.com    → https://eu-de.ml.cloud.ibm.com
        Already-correct URLs are returned unchanged.
        """
        import re
        url = url.rstrip("/")
        # Replace .dai.cloud.ibm.com with .ml.cloud.ibm.com
        fixed = re.sub(r'(https?://[a-z0-9-]+)\.dai\.cloud\.ibm\.com.*',
                       r'\1.ml.cloud.ibm.com', url)
        if fixed != url:
            logger.info("IBM_WATSONX_URL normalised: %s → %s", url, fixed)
        return fixed

    # ------------------------------------------------------------------
    # Initialisation
    # ------------------------------------------------------------------
    def initialise(self) -> bool:
        """Authenticate and create the ModelInference object. Returns True on success."""
        if self._initialised:
            return True
        try:
            if not self.api_key or not self.project_id:
                logger.warning(
                    "IBM_API_KEY or IBM_PROJECT_ID not set — running in DEMO mode."
                )
                return False

            credentials = Credentials(url=self.url, api_key=self.api_key)
            client = APIClient(credentials=credentials)

            self._model = ModelInference(
                model_id=self.model_id,
                api_client=client,
                project_id=self.project_id,
                params={
                    GenParams.MAX_NEW_TOKENS:       self.max_tokens,
                    GenParams.TEMPERATURE:          self.temperature,
                    GenParams.TOP_P:                self.top_p,
                    GenParams.REPETITION_PENALTY:   self.repetition_penalty,
                },
            )
            self._initialised = True
            logger.info("WatsonxClient initialised with model: %s", self.model_id)
            return True

        except Exception as exc:
            logger.error("Failed to initialise WatsonxClient: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Core generation
    # ------------------------------------------------------------------
    def generate(self, system_prompt: str, user_message: str,
                 conversation_history: list | None = None) -> str:
        """
        Send a prompt to IBM Granite and return the generated text.

        Args:
            system_prompt:        Full system instructions (from agent_instructions).
            user_message:         The latest user query.
            conversation_history: List of {"role": "user"|"assistant", "content": str}
                                  representing previous turns (max last 10 kept).
        Returns:
            Generated text as a string.
        """
        if not self._initialised:
            ok = self.initialise()
            if not ok:
                return self._demo_response(user_message)

        # ---- Build messages list for chat API --------------------------
        messages = [{"role": "system", "content": system_prompt}]

        history = (conversation_history or [])[-6:]    # last 6 turns (3 exchanges)
        for turn in history:
            messages.append({
                "role":    turn.get("role", "user"),
                "content": turn.get("content", ""),
            })

        messages.append({"role": "user", "content": user_message})

        try:
            response = self._model.chat(messages=messages)
            # Extract text from chat response
            if isinstance(response, dict):
                choices = response.get("choices", [])
                if choices:
                    return choices[0].get("message", {}).get("content", "").strip()
            return str(response).strip()

        except Exception as exc:
            logger.error("Granite generation error: %s", exc)
            return (
                "I encountered an error while processing your request. "
                "Please check your IBM watsonx credentials and try again. "
                f"Error: {exc}"
            )

    # ------------------------------------------------------------------
    # Demo / fallback responses (no API key configured)
    # ------------------------------------------------------------------
    @staticmethod
    def _demo_response(user_message: str) -> str:
        """
        Returns a canned response when IBM credentials are not configured.
        This lets you demo the UI without an active watsonx account.
        """
        msg = user_message.lower()

        if any(w in msg for w in ["wheat", "gehu", "गेहूँ"]):
            return (
                "**Demo Mode — Wheat Advice**\n\n"
                "🌾 **Wheat (Triticum aestivum)** is best sown in North India between "
                "**October 15 – November 15** (Rabi season).\n\n"
                "**Key tips:**\n"
                "- Use certified seed of HD-3086 or PBW-343 varieties.\n"
                "- Apply 120:60:40 kg/ha NPK as basal dose.\n"
                "- First irrigation (crown root initiation) at 20–25 DAS.\n"
                "- Watch for yellow rust — spray Propiconazole 25 EC @ 0.1%.\n\n"
                "> ⚠️ *Demo mode — configure IBM_API_KEY in .env for live AI responses.*"
            )
        if any(w in msg for w in ["rice", "paddy", "dhan", "धान"]):
            return (
                "**Demo Mode — Rice Advice**\n\n"
                "🌾 **Rice (Oryza sativa)** transplanting in Kharif season starts "
                "**June–July** after adequate monsoon rains.\n\n"
                "**Key tips:**\n"
                "- Use 25-day-old seedlings for transplanting.\n"
                "- Maintain 2–3 cm standing water during vegetative stage.\n"
                "- Apply Urea in 3 splits: basal, tillering, and panicle initiation.\n"
                "- Scout for brown plant hopper — use Buprofezin if threshold reached.\n\n"
                "> ⚠️ *Demo mode — configure IBM_API_KEY in .env for live AI responses.*"
            )
        if any(w in msg for w in ["soil", "mitti", "मिट्टी"]):
            return (
                "**Demo Mode — Soil Health**\n\n"
                "Healthy soil is the foundation of good farming. Here's a quick guide:\n\n"
                "| pH Range | Soil Condition | Suitable Crops |\n"
                "|----------|---------------|----------------|\n"
                "| 5.5–6.5  | Slightly acidic | Rice, Tea, Potato |\n"
                "| 6.5–7.5  | Neutral (ideal) | Wheat, Maize, Vegetables |\n"
                "| 7.5–8.5  | Alkaline | Barley, Mustard, Cotton |\n\n"
                "**Improving soil health:**\n"
                "- Add organic matter (FYM, compost, green manure).\n"
                "- Lime application for acidic soils (pH < 6).\n"
                "- Gypsum for alkaline/saline soils.\n\n"
                "> ⚠️ *Demo mode — configure IBM_API_KEY in .env for live AI responses.*"
            )
        if any(w in msg for w in ["pest", "keet", "disease", "rog", "रोग"]):
            return (
                "**Demo Mode — Pest & Disease Management**\n\n"
                "**Integrated Pest Management (IPM) approach:**\n\n"
                "1. **Monitor** your crops twice a week for pest/disease signs.\n"
                "2. **Cultural control** — crop rotation, resistant varieties, field sanitation.\n"
                "3. **Biological control** — encourage natural predators (ladybird beetles, "
                "parasitic wasps).\n"
                "4. **Chemical control** — use only when Economic Threshold Level (ETL) is "
                "crossed. Prefer selective insecticides.\n\n"
                "**Common pests and quick fixes:**\n"
                "- Aphids → Imidacloprid 17.8 SL @ 0.3 ml/L water\n"
                "- Caterpillars → Bt (Bacillus thuringiensis) spray\n"
                "- Fungal disease → Mancozeb 75 WP @ 2.5 g/L water\n\n"
                "> ⚠️ *Demo mode — configure IBM_API_KEY in .env for live AI responses.*"
            )
        # Default
        return (
            "**Welcome to Kiranmai Kandhari — Smart Farming Advisor**\n\n"
            "I'm your AI-powered farming assistant. Ask me about:\n\n"
            "- 🌾 Crop recommendations and sowing calendars\n"
            "- 🌱 Soil health and fertilizer advice\n"
            "- 🐛 Pest and disease identification\n"
            "- 💧 Irrigation scheduling\n"
            "- 🌦️ Weather-based farming advice\n"
            "- 💰 Market prices and government schemes\n\n"
            "**Type your farming question to get started!**\n\n"
            "> ⚠️ *Demo mode — configure IBM_API_KEY in .env for live AI responses.*"
        )


# Singleton instance
watsonx = WatsonxClient()
