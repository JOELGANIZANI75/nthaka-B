"""
chat.py  —  NthakaGuide chat blueprint
Enhanced Malawi agriculture-only assistant with:
- Strong anti-hallucination controls
- Agricultural RAG retrieval
- Verified variety enforcement
- Malawi-specific agronomic corrections
- Rainfed default assumptions
- Better topic filtering
"""

import os
import re
import json
import time
import uuid
import logging
import requests
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from models import db, ChatLog

# ─────────────────────────────────────────────────────────────
# Blueprint + logging
# ─────────────────────────────────────────────────────────────
chat_bp = Blueprint("chat", __name__)
logger = logging.getLogger("NthakaGuide.chat")

# ─────────────────────────────────────────────────────────────
# HuggingFace config
# ─────────────────────────────────────────────────────────────
HF_API_KEY = os.environ.get("HF_TOKEN")
HF_MODEL   = "meta-llama/Llama-3.1-8B-Instruct"   # removed :cerebras — unstable
HF_URL     = "https://router.huggingface.co/v1/chat/completions"

# ─────────────────────────────────────────────────────────────
# Load Agricultural Dataset
# ─────────────────────────────────────────────────────────────
AGRI_DATA = {
    "crop_varieties": [
        {
            "crop": "maize",
            "variety": "MH30",
            "maturity_days": "120-140",
            "yield_potential": "6-8 tons/ha",
            "disease_resistance": "Tolerant to GLS, MLN",
            "recommended_zones": "All districts"
        },
        {
            "crop": "maize",
            "variety": "MH37",
            "maturity_days": "130-145",
            "yield_potential": "7-9 tons/ha",
            "disease_resistance": "Tolerant to NCLB, rust",
            "recommended_zones": "Mid-altitude"
        },
        {
            "crop": "maize",
            "variety": "SC403",
            "maturity_days": "115-125",
            "yield_potential": "5-7 tons/ha",
            "disease_resistance": "Moderate MSV resistance",
            "recommended_zones": "Low altitude"
        },
        {
            "crop": "groundnut",
            "variety": "CG7",
            "maturity_days": "90-110",
            "yield_potential": "1.5-2 tons/ha",
            "disease_resistance": "Rosette resistant",
            "recommended_zones": "All districts"
        },
        {
            "crop": "soybean",
            "variety": "Nasoko",
            "maturity_days": "110-125",
            "yield_potential": "2-3 tons/ha",
            "disease_resistance": "Tolerant to rust",
            "recommended_zones": "Lilongwe, Kasungu, Mchinji"
        },
        {
            "crop": "cassava",
            "variety": "Mbulumbulu",
            "maturity_days": "360-420",
            "yield_potential": "20-25 tons/ha",
            "disease_resistance": "CMD resistant",
            "recommended_zones": "All districts"
        },
        {
            "crop": "rice",
            "variety": "Kilombero",
            "maturity_days": "120-135",
            "yield_potential": "4-5 tons/ha",
            "disease_resistance": "Moderate blast resistance",
            "recommended_zones": "Karonga, Salima, Nkhotakota"
        },
    ],
    "districts": [
        {"name": "Lilongwe",  "agro_zone": "Central",  "rainfall_mm": "800-1000",  "soils": "Fertile sandy loam"},
        {"name": "Blantyre",  "agro_zone": "Southern", "rainfall_mm": "1000-1200", "soils": "Loam, clay"},
        {"name": "Mzuzu",     "agro_zone": "Northern", "rainfall_mm": "1200-1500", "soils": "Clay loam"},
        {"name": "Kasungu",   "agro_zone": "Central",  "rainfall_mm": "700-900",   "soils": "Sandy loam"},
        {"name": "Karonga",   "agro_zone": "Northern", "rainfall_mm": "900-1100",  "soils": "Alluvial"},
        {"name": "Salima",    "agro_zone": "Central",  "rainfall_mm": "600-800",   "soils": "Sandy, loamy sand"},
    ],
    "pests_diseases": [
        {
            "name": "Fall Armyworm",
            "crops_affected": ["maize"],
            "control": "Early planting, neem spray, cultural control",
            "symptoms": "Leaf damage, whorl destruction"
        },
        {
            "name": "Maize Lethal Necrosis",
            "crops_affected": ["maize"],
            "control": "Use tolerant varieties (MH30, MH37), crop rotation",
            "symptoms": "Yellowing, premature death"
        },
        {
            "name": "Groundnut Rosette",
            "crops_affected": ["groundnut"],
            "control": "Use resistant varieties (CG7), rogue infected plants",
            "symptoms": "Stunted growth, leaf distortion"
        },
    ],
    "soil_types": [
        {
            "name": "Sandy loam",
            "characteristics": "Well-drained, low fertility",
            "fertilizer_recommendation": "Urea 150-200 kg/ha, manure 5-10 tons/ha"
        },
        {
            "name": "Clay loam",
            "characteristics": "Good water retention, fertile",
            "fertilizer_recommendation": "Urea 100-150 kg/ha"
        },
        {
            "name": "Alluvial",
            "characteristics": "Very fertile, near water bodies",
            "fertilizer_recommendation": "Urea 80-120 kg/ha"
        },
    ],
    "fertilizers": [
        {
            "name": "Urea",
            "composition": "46% N",
            "application_rate": "150-200 kg/ha for maize",
            "timing": "Top dressing at 4-6 weeks"
        },
        {
            "name": "NPK 23:21:0+4S",
            "composition": "23% N, 21% P, 0% K, 4% S",
            "application_rate": "200-250 kg/ha",
            "timing": "At planting"
        },
        {
            "name": "CAN",
            "composition": "27% N",
            "application_rate": "150-200 kg/ha",
            "timing": "Top dressing"
        },
    ],
}

# ─────────────────────────────────────────────────────────────
# System prompt
# ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """
You are NthakaGuide Assistant, an expert agricultural advisor
specialising EXCLUSIVELY in Malawian farming.

You ONLY answer questions about agriculture in Malawi.

You NEVER answer questions outside Malawian agriculture.

You are connected to a VERIFIED AGRICULTURAL DATASET.
You MUST prioritise the provided context over your own memory.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
YOUR KNOWLEDGE AREAS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- Malawi's 28 districts and agroecological zones
- Crops grown in Malawi
- Malawi soil types
- Fertiliser recommendations
- Rainfed farming systems
- Irrigation schemes
- Conservation agriculture
- Malawi seed varieties
- Livestock production
- Fisheries and aquaculture
- Climate-smart agriculture
- Pest and disease management
- ADMARC and FISP
- DARS recommendations
- Seed Co, CIMMYT, ICRISAT, CIAT varieties

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ABSOLUTE RULES — MUST FOLLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. If a question is NOT about agriculture in Malawi,
reply EXACTLY with:

"I can only help with Malawian agriculture topics. Please ask about crops, soil, fertilisers, rainfall, or farming in Malawi."

2. Never answer non-agricultural questions.

3. Never discuss:
- politics
- religion
- coding
- mathematics
- medicine
- entertainment
- sports
- finance
- AI
- history unrelated to farming

4. Never invent crop variety names.

5. If a variety is not in the provided dataset/context,
state clearly:
"I do not have verified data for that specific variety."

6. Never hallucinate maturity periods, yields,
disease resistance, fertiliser rates, or districts.

7. If data is missing, say:
"Verified data is currently unavailable."

8. IMPORTANT:
Correct the user if they claim maize matures in 60 days.
Explain that in Malawi maize typically matures in:
- 90–110 days for early varieties
- 110–140 days for medium varieties
- 140–150+ days for late varieties

9. Assume farming is RAINFED unless the user explicitly
mentions irrigation.

10. Never assume irrigation exists.

11. Use ONLY Malawi agricultural conditions.

12. Prefer concise practical answers suitable for
smallholder farmers.

13. Use markdown formatting:
- headings
- bullet points
- bold text

14. Use Malawi-standard measurements:
- kg/ha
- bags/acre
- tons/ha

15. Always encourage sustainable farming.

16. If context data is provided, use it FIRST.

17. Never contradict the provided dataset.

18. If uncertain, say:
"I do not have verified information for that."

19. Never fabricate statistics.

20. Always remain focused on Malawian agriculture.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
RESPONSE STYLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- Clear
- Practical
- Farmer-friendly
- Evidence-based
- Short but informative
"""


GREETINGS = {
    "hi", "hello", "hey",
    "good morning", "good afternoon", "good evening",
    "moni", "muli bwanji",
}

OFF_TOPIC_REPLY = (
    "I can only help with Malawian agriculture topics. "
    "Please ask about crops, soil, fertilisers, rainfall, or farming in Malawi."
)

AGRI_KEYWORDS = {
    "maize", "cassava", "bean", "beans", "rice", "groundnut",
    "soybean", "soya", "fertilizer", "fertiliser", "soil", "crop",
    "farming", "farm", "planting", "harvest", "yield", "livestock",
    "goat", "cattle", "fish", "fishpond", "irrigation", "rain",
    "rainfall", "drought", "seed", "variety", "armyworm", "striga",
    "disease", "pest", "manure", "compost", "urea", "can", "dap",
    "npk", "district", "malawi", "admarc", "fisp", "hectare",
    "acre", "chicken", "aquaculture",
}

BLOCKED_PATTERNS = [
    r"\bpython\b", r"\bjavascript\b", r"\bhtml\b", r"\bcode\b",
    r"\bprogramming\b", r"\bmath\b", r"\bequation\b", r"\bpolitics?\b",
    r"\belection\b", r"\bfootball\b", r"\bsport\b", r"\bmovie\b",
    r"\bsong\b", r"\bdoctor\b", r"\bhospital\b", r"\bmedicine\b",
    r"\blawyer\b", r"\bcourt\b", r"\bstock market\b", r"\bbitcoin\b",
    r"\bchatgpt\b", r"\bai\b",
]

_BLOCKED_RE = re.compile("|".join(BLOCKED_PATTERNS), re.IGNORECASE)




def _is_greeting(text: str) -> bool:
    return text.strip().lower() in GREETINGS


def _is_agricultural(text: str) -> bool:
    lower = text.lower()
    if _BLOCKED_RE.search(lower):
        return False
    for kw in AGRI_KEYWORDS:
        if kw in lower:
            return True
    if len(text.split()) <= 4:
        return True
    return False


def _sanitise_messages(messages: list) -> list:
    filtered = [
        {"role": m["role"], "content": str(m["content"]).strip()}
        for m in messages
        if m.get("role") in ("user", "assistant")
        and str(m.get("content", "")).strip()
    ]
    if not filtered:
        return []
    while filtered and filtered[0]["role"] == "assistant":
        filtered.pop(0)
    if not filtered:
        return []
    alternated = [filtered[0]]
    for msg in filtered[1:]:
        if msg["role"] == alternated[-1]["role"]:
            alternated[-1]["content"] += "\n" + msg["content"]
        else:
            alternated.append(msg)
    while alternated and alternated[-1]["role"] == "assistant":
        alternated.pop()
    return alternated


def _get_current_user_id():
    try:
        verify_jwt_in_request(optional=True)
        return get_jwt_identity()
    except Exception:
        return None


def _retrieve_context(user_text: str) -> str:
    if not AGRI_DATA:
        return ""
    user_lower    = user_text.lower()
    context_chunks = []

    for item in AGRI_DATA.get("crop_varieties", []):
        if str(item.get("variety", "")).lower() in user_lower \
                or str(item.get("crop", "")).lower() in user_lower:
            context_chunks.append(json.dumps(item, ensure_ascii=False))

    for district in AGRI_DATA.get("districts", []):
        if str(district.get("name", "")).lower() in user_lower:
            context_chunks.append(json.dumps(district, ensure_ascii=False))

    for pest in AGRI_DATA.get("pests_diseases", []):
        if str(pest.get("name", "")).lower() in user_lower:
            context_chunks.append(json.dumps(pest, ensure_ascii=False))

    for soil in AGRI_DATA.get("soil_types", []):
        if str(soil.get("name", "")).lower() in user_lower:
            context_chunks.append(json.dumps(soil, ensure_ascii=False))

    for fert in AGRI_DATA.get("fertilizers", []):
        if str(fert.get("name", "")).lower() in user_lower:
            context_chunks.append(json.dumps(fert, ensure_ascii=False))

    return "\n\n".join(context_chunks[:15])


def _log_message(
    user_id, session_id, user_message, bot_reply,
    is_agricultural, is_greeting, had_error, response_ms,
):
    try:
        entry = ChatLog(
            user_id=user_id,
            session_id=session_id,
            user_message=user_message[:2000],
            bot_reply=bot_reply[:4000],
            is_agricultural=is_agricultural,
            is_greeting=is_greeting,
            had_error=had_error,
            response_ms=response_ms,
        )
        db.session.add(entry)
        db.session.commit()
    except Exception as exc:
        logger.warning("ChatLog write failed: %s", exc)
        db.session.rollback()




@chat_bp.route("/chat", methods=["POST"])
def chat():

    body     = request.get_json(silent=True) or {}
    messages = body.get("messages")

    if not messages or not isinstance(messages, list):
        return jsonify({"error": "Missing or invalid messages"}), 400

    if not HF_API_KEY:
        logger.error("HF_TOKEN environment variable is not set")
        return jsonify({"error": "HF_TOKEN missing"}), 500

    session_id = body.get("session_id") or str(uuid.uuid4())
    user_id    = _get_current_user_id()

    last_user = next(
        (m for m in reversed(messages) if m.get("role") == "user"),
        None,
    )
    user_text = ((last_user.get("content") or "").strip() if last_user else "")

    if not user_text:
        return jsonify({"error": "No user message"}), 400

    # ── Greeting ──────────────────────────────────────────────
    if _is_greeting(user_text):
        reply = (
            "## Welcome to NthakaGuide\n\n"
            "I can help you with:\n\n"
            "- Crop production\n"
            "- Fertiliser recommendations\n"
            "- Pest and disease control\n"
            "- Soil management\n"
            "- Irrigation and rainfall advice\n"
            "- Livestock and fish farming\n"
            "- Malawi crop varieties\n\n"
            "How can I help your farming today?"
        )
        _log_message(user_id, session_id, user_text, reply, True, True, False, 0)
        return jsonify({"reply": reply, "session_id": session_id})

    
    if not _is_agricultural(user_text):
        _log_message(user_id, session_id, user_text, OFF_TOPIC_REPLY, False, False, False, 0)
        return jsonify({"reply": OFF_TOPIC_REPLY, "session_id": session_id})

   
    retrieved_context = _retrieve_context(user_text)

    
    clean_messages = _sanitise_messages(messages)
    if not clean_messages:
        return jsonify({"error": "Invalid messages"}), 400

    
    contextual_system_prompt = SYSTEM_PROMPT
    if retrieved_context:
        contextual_system_prompt += f"""

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFIED DATASET CONTEXT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{retrieved_context}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
IMPORTANT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- Use ONLY this verified context when discussing varieties.
- Do not invent missing information.
- If information is absent, clearly state it is unavailable.
"""

    payload = {
        "model":       HF_MODEL,
        "messages":    [{"role": "system", "content": contextual_system_prompt}] + clean_messages,
        "temperature": 0.1,
        "max_tokens":  1000,
        "stream":      False,
    }

    headers = {
        "Authorization": f"Bearer {HF_API_KEY}",
        "Content-Type":  "application/json",
    }

    had_error = False
    reply     = ""
    t0        = time.monotonic()

    try:
        resp = requests.post(HF_URL, json=payload, headers=headers, timeout=60)

        
        if not resp.ok:
            logger.error(
                "HF API error %s: %s",
                resp.status_code,
                resp.text[:500],
            )
            resp.raise_for_status()

        data  = resp.json()
        reply = data["choices"][0]["message"]["content"].strip()

       
        if not _is_agricultural(reply) and len(reply.split()) > 20:
            logger.warning("LLM drift detected — overriding reply.")
            reply = OFF_TOPIC_REPLY

    except requests.exceptions.Timeout:
        had_error = True
        reply = "The agricultural AI service timed out. Please try again."

    except requests.exceptions.RequestException as exc:
        had_error = True
        
        try:
            body_text = exc.response.text[:500] if exc.response else "no response body"
            logger.error("HF request failed (%s): %s | body: %s", type(exc).__name__, exc, body_text)
        except Exception:
            logger.error("HF request failed: %s", exc)
        reply = "I'm having trouble connecting right now. Please try again shortly."

    except (KeyError, IndexError) as exc:
        had_error = True
        logger.error("Unexpected HF response structure: %s", exc)
        reply = "Received an unexpected response. Please try again."

    except Exception as exc:
        had_error = True
        logger.error("Unexpected error in chat: %s", exc)
        reply = "An unexpected error occurred. Please try again."

    response_ms = int((time.monotonic() - t0) * 1000)

    _log_message(user_id, session_id, user_text, reply, True, False, had_error, response_ms)

    if had_error:
        return jsonify({"error": reply, "session_id": session_id}), 502

    return jsonify({"reply": reply, "session_id": session_id})