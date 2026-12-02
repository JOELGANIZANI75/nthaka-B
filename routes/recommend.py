import os
import logging
import joblib
import numpy as np
from flask import Blueprint, request, jsonify

from data.crop_data            import CROP_STATISTICS, MALAWI_CROP_MAP
from data.rainfall_data        import MALAWI_DISTRICTS
from data.climate_zones        import CLIMATE_ZONES, ZONE_CROPS, ZONE_DESCRIPTIONS, DEFAULT_ZONE
from data.district_coordinates import DISTRICT_COORDINATES
from data.land_use_map         import LAND_USE_MAP, LAND_USE_LABELS

from utils.algorithms import (
    get_rainfall_band,
    get_band_description,
    get_soil_alerts,
    assess_soil,
    adjust_for_rainfall,
    generate_fertilizer_plan,
)
from utils.weather_api        import get_live_rainfall
from utils.satellite_rainfall import get_satellite_annual_history
from utils.rotation_advice    import get_rotation_advice, get_general_rotation_tip

logger       = logging.getLogger("NthakaGuide.recommend")
recommend_bp = Blueprint("recommend", __name__)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))



crop_model   = joblib.load(os.path.join(BASE, "models/best_crop_model.pkl"))
crop_scaler  = joblib.load(os.path.join(BASE, "models/crop_scaler.pkl"))
crop_encoder = joblib.load(os.path.join(BASE, "models/crop_label_encoder.pkl"))


_fert_model_path   = os.path.join(BASE, "models/best_fert_model.pkl")
_fert_scaler_path  = os.path.join(BASE, "models/fert_scaler.pkl")
_fert_encoder_path = os.path.join(BASE, "models/fert_label_encoder.pkl")

fert_model   = joblib.load(_fert_model_path)   if os.path.exists(_fert_model_path)   else None
fert_scaler  = joblib.load(_fert_scaler_path)  if os.path.exists(_fert_scaler_path)  else None
fert_encoder = joblib.load(_fert_encoder_path) if os.path.exists(_fert_encoder_path) else None

if fert_model:
    logger.info("Fertilizer ML model loaded — hybrid mode active.")
else:
    logger.warning("Fertilizer ML model not found — algorithm-only mode.")



_BUILT_IN_CROP_MAP = {
    "banana":      "Banana",      "blackgram":   "Black Gram",
    "chickpea":    "Chickpea",    "coconut":     "Coconut",
    "coffee":      "Coffee",      "cotton":      "Cotton",
    "kidneybeans": "Kidney Beans","lentil":      "Lentil",
    "maize":       "Maize",       "mungbean":    "Mung Bean",
    "pigeonpeas":  "Pigeon Peas", "rice":        "Rice",
    "beans":       "Beans",       "cassava":     "Cassava",
    "groundnuts":  "Groundnuts",  "soybean":     "Soybean",
    "millet":      "Millet",      "sweetpotato": "Sweet Potato",
    "sorghum":     "Sorghum",     "tobacco":     "Tobacco",
    "cowpea":      "Cowpea",      "sunflower":   "Sunflower",
    "sesame":      "Sesame",      "tomato":      "Tomato",
    "onion":       "Onion",       "cabbage":     "Cabbage",
    "papaya":      "Papaya",      "mango":       "Mango",
    "sugarcane":   "Sugarcane",   "okra":        "Okra",
    "pumpkin":     "Pumpkin",     "watermelon":  "Watermelon",
    "guava":       "Guava",       "orange":      "Orange",
    "chili":       "Chilli",      "cucumber":    "Cucumber",
    "eggplant":    "Eggplant",    "muskmelon":   "Muskmelon",
    "potato":      "Potato",      "tea":         "Tea",
}

def _resolve_display_name(crop_raw: str) -> str:
    return (
        MALAWI_CROP_MAP.get(crop_raw)
        or _BUILT_IN_CROP_MAP.get(crop_raw)
        or crop_raw.replace("_", " ").title()
    )




FERT_CATEGORY_MAP = {
    "urea":           {"products": ["Urea (46% N)"],
                       "type": "nitrogen",
                       "notes": "Standard top-dressing N source. Most available in Malawi."},
    "dap":            {"products": ["DAP 18:46:0"],
                       "type": "phosphorus+nitrogen",
                       "notes": "Basal phosphorus + nitrogen. Good for root establishment."},
    "can":            {"products": ["CAN (Calcium Ammonium Nitrate, 26% N)"],
                       "type": "nitrogen",
                       "notes": "Preferred over Urea on acidic soils. Slower release."},
    "npk_23_21_0":    {"products": ["NPK 23:21:0+4S"],
                       "type": "basal_npk",
                       "notes": "Malawi standard basal fertilizer. Ministry of Agriculture recommendation."},
    "npk_17_17_17":   {"products": ["NPK 17:17:17"],
                       "type": "balanced_npk",
                       "notes": "Balanced NPK for soils needing all three nutrients."},
    "npk_28_28":      {"products": ["NPK 28:28:0"],
                       "type": "basal_npk",
                       "notes": "High N+P basal. Use when soil K is adequate."},
    "npk_20_20":      {"products": ["NPK 20:20:0"],
                       "type": "basal_npk",
                       "notes": "Moderate N+P basal blend."},
    "npk_14_35_14":   {"products": ["NPK 14:35:14"],
                       "type": "high_phosphorus",
                       "notes": "High-P blend for severely phosphorus-deficient soils."},
    "npk_10_26_26":   {"products": ["NPK 10:26:26"],
                       "type": "high_pk",
                       "notes": "High P+K — good for root crops needing potassium."},
}


MALAWI_INJECTABLE_FERTILIZERS = {
    "ammonium_sulphate": {
        "products": ["Ammonium Sulphate (21% N + 24% S)"],
        "type": "nitrogen+sulphur",
        "notes": "Used for tea, coffee, and acid-loving crops. "
                 "Provides sulphur and maintains soil acidity. "
                 "201,000 t/yr imported in Malawi (FAO).",
    },
    "ssp": {
        "products": ["Single Superphosphate (SSP, 9% P + 11% S)"],
        "type": "phosphorus+sulphur",
        "notes": "Cheaper P source with added sulphur benefit. "
                 "Good on sulphur-deficient soils.",
    },
    "tsp": {
        "products": ["Triple Superphosphate (TSP, 46% P)"],
        "type": "phosphorus",
        "notes": "High-concentration P — use when no N boost is needed.",
    },
    "mop": {
        "products": ["MOP — Muriate of Potash (60% K)"],
        "type": "potassium",
        "notes": "Main K source in Malawi. Avoid on tobacco, potato, tomato — "
                 "chloride reduces quality.",
    },
    "sop": {
        "products": ["SOP — Potassium Sulphate (50% K)"],
        "type": "potassium+sulphur",
        "notes": "Chloride-free K — required for tobacco, potato, sweet potato, tomato.",
    },
    "lime": {
        "products": ["Agricultural Lime (calcium carbonate)"],
        "type": "soil_correction",
        "notes": "Apply 4–6 weeks BEFORE any fertilizer on acidic soils. "
                 "pH < 5.5 requires lime first — fertilizer is wasted on uncorrected acid soil.",
    },
    "dolomitic_lime": {
        "products": ["Dolomitic Lime (Ca + Mg)"],
        "type": "soil_correction",
        "notes": "Use when both pH correction AND magnesium boost are needed.",
    },
    "compost": {
        "products": ["Compost (5–10 t/ha)"],
        "type": "organic",
        "notes": "Apply 2–4 weeks before planting. Improves water retention, "
                 "soil structure, and reduces chemical fertilizer need by 15–25%.",
    },
    "manure": {
        "products": ["Well-rotted Manure (5–10 t/ha)"],
        "type": "organic",
        "notes": "Apply 2–4 weeks before planting. Provides slow-release N, P, K "
                 "and improves soil biology.",
    },
    "bokashi": {
        "products": ["Bokashi Compost"],
        "type": "organic",
        "notes": "Fermented organic matter. Fast-acting soil amendment.",
    },
    "foliar": {
        "products": ["Foliar Fertilizer (micronutrients)"],
        "type": "micronutrient",
        "notes": "For deficiency correction mid-season. Spray on leaves when "
                 "soil application is no longer practical.",
    },
}



_FERT_ALIASES = {
    "potassium sulphate":       "sop",
    "sop (potassium sulphate":  "sop",
    "sop — potassium sulphate": "sop",
    "sop":                      "sop",
    "muriate of potash":        "mop",
    "mop (muriate of potash":   "mop",
    "mop — muriate of potash":  "mop",
    "mop":                      "mop",
    "calcium ammonium nitrate": "can",
    "can (calcium ammonium":    "can",
    "can":                      "can",
    "ammonium sulphate (21":    "as",
    "ammonium sulphate":        "as",
    "urea (46%":                "urea",
    "urea":                     "urea",
    "dap 18:46:0":              "dap",
    "dap (18:46:0":             "dap",
    "dap":                      "dap",
    "map (52%":                 "map",
    "single superphosphate":    "ssp",
    "ssp (single":              "ssp",
    "ssp":                      "ssp",
    "triple superphosphate":    "tsp",
    "tsp (triple":              "tsp",
    "tsp":                      "tsp",
    "npk 23:21:0":              "npk_basal",
    "npk23:21:0":               "npk_basal",
    "npk 17:17:17":             "npk_balanced",
    "npk 28:28:0":              "npk_28_28",
    "npk 20:20:0":              "npk_20_20",
    "agricultural lime":        "lime",
    "dolomitic lime":           "dolomitic_lime",
    "sulphur (elemental":       "sulphur",
    "elemental sulphur":        "sulphur",
    "gypsum (calcium sulphate": "gypsum",
    "gypsum":                   "gypsum",
    "compost or well-rotted":   "compost",
    "compost or manure":        "compost",
    "compost":                  "compost",
    "well-rotted manure":       "manure",
    "manure":                   "manure",
    "no nitrogen fertilizer":   "no_nitrogen",
    "no nitrogen":              "no_nitrogen",
    "no potassium fertilizer":  "no_potassium",
    "no maintenance fertilizer":"no_maintenance",
    "no maintenance":           "no_maintenance",
    "rhizobium":                "rhizobium",
}


_NITROGEN_KEYWORDS = frozenset({
    "urea",
    "can",
    "calcium ammonium nitrate",
    "ammonium nitrate",
    "nitrogen",
    "top-dress",
    "top-dressing",
    "npk 23:21:0",
    "npk23:21:0",
})

_LEGUME_CROPS = frozenset({
    "beans", "soybean", "soybeans", "groundnuts", "cowpea",
    "chickpea", "lentil", "pigeonpeas", "pigeon peas",
    "kidney beans", "kidneybeans", "mungbean", "mung bean", "blackgram",
})




def _normalize_fert(name: str) -> str:
    
    n = name.lower().strip()
    for alias, canonical in _FERT_ALIASES.items():
        if n.startswith(alias):
            return canonical
    return n[:40]


def _normalize_timing(timing: str) -> str:
  
    t = timing.lower().strip()

   
    if any(k in t for k in ("before planting", "before any fertilizer",
                             "4–6 weeks before", "4-6 weeks before",
                             "2–4 weeks before", "2-4 weeks before",
                             "4–6 weeks", "4-6 weeks", "pre-plant")):
        return "pre_planting"

    
    if any(k in t for k in ("at planting", "basal at planting",
                             "with basal", "at planting —",
                             "at planting—",
                             "at planting or first")):
        return "at_planting"

   
    if "top-dress" in t or "top-dressing" in t or "top dress" in t:
        if any(x in t for x in ("1 —", "1—", " 1 ", "first", "3–4", "3-4",
                                 "4 week", "4–5", "4-5", "4–6", "4-6")):
            return "top_dress_1"
        if any(x in t for x in ("2 —", "2—", " 2 ", "second", "6–7", "6-7",
                                 "7 week", "7–8", "7-8")):
            return "top_dress_2"
        if any(x in t for k in ("3 —", "3—", " 3 ", "third", "9–10", "9-10",
                                 "10 week", "11", "12")
               for x in [k]):
            return "top_dress_3"
        return "top_dress_1"   

    
    if any(k in t for k in ("flower", "pegging", "peg", "pod")):
        return "flowering"

    
    if "not applicable" in t or "not applicable" in t:
        return "not_applicable"

   
    if any(k in t for k in ("throughout", "cross-reference", "season")):
        return "seasonal"

    
    return t[:50]


def _item_key(item: dict) -> tuple:

    canonical_product = (
        item["fert_key"]                          # rain_items: pre-computed
        if "fert_key" in item
        else _normalize_fert(item.get("type", ""))  # all other sources
    )
    return (
        canonical_product,
        _normalize_timing(item.get("timing", "")),
    )




def _infer_soil_type(ph: float, organic_matter: float, moisture: float) -> str:
    if ph < 5.5 and organic_matter > 3.0:
        return "peaty"
    if ph > 7.5:
        return "alkaline"
    if ph < 5.5:
        return "acidic"
    if moisture > 60:
        return "clay"
    if moisture < 25:
        return "sandy"
    return "loamy"




def predict_fert_ml(
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    ph: float,
    organic_matter: float,
    moisture: float,
    annual_mm: float,
    crop_raw: str = "",
) -> list:

    if not fert_model or not fert_scaler or not fert_encoder:
        return []

    try:
        features = np.array([[
            nitrogen, phosphorus, potassium,
            ph, organic_matter, moisture, annual_mm,
        ]])
        features_scaled = fert_scaler.transform(features)
        raw_probs       = fert_model.predict_proba(features_scaled)[0]

        pairs = sorted(
            zip(fert_encoder.classes_, raw_probs),
            key=lambda x: x[1],
            reverse=True,
        )

        results = []
        for fert_raw, prob in pairs:
            key     = fert_raw.lower().replace("-", "_").replace(" ", "_")
            mapping = FERT_CATEGORY_MAP.get(key, {})
            results.append({
                "fert_raw":     fert_raw,
                "fert_key":     key,
                "fert_display": (mapping.get("products") or [fert_raw])[0],
                "fert_type":    mapping.get("type", "unknown"),
                "prob":         prob,
            })

        return results

    except Exception as exc:
        logger.error("Fertilizer ML prediction failed: %s", exc)
        return []




def _algorithm_overrides(
    ml_fert_predictions: list,
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    ph: float,
    organic_matter: float,
    crop_raw: str,
    rainfall_band: str,
    annual_mm: float,
) -> dict:

    overrides = []
    blocked   = []
    injected  = []
    warnings  = []

    if ph < 5.0:
        overrides.append({
            "reason": f"Soil pH is critically low ({ph:.1f}). "
                      "Fertilizer applied now will be largely ineffective.",
            "action": "Apply 2–3 t/ha agricultural lime 4–6 weeks BEFORE any fertilizer.",
        })
        injected.append("lime")
        warnings.append(
            f"CRITICAL: pH {ph:.1f} — apply lime first. "
            "No fertilizer should be applied until pH is corrected."
        )
    elif ph < 5.5:
        overrides.append({
            "reason": f"Soil is acidic (pH {ph:.1f}). "
                      "Urea will further acidify soil during hydrolysis.",
            "action": "Use CAN instead of Urea. Apply 1–2 t/ha lime before planting.",
        })
        injected.append("lime")
        blocked += [k for k in ["urea"] if any(
            p["fert_key"] == "urea" and p["prob"] > 0.3
            for p in ml_fert_predictions
        )]
        warnings.append(
            f"Acidic soil (pH {ph:.1f}) — CAN preferred over Urea. "
            "Lime application strongly recommended."
        )

    elif ph > 8.0:
        overrides.append({
            "reason": f"Soil is alkaline (pH {ph:.1f}). "
                      "Phosphorus and micronutrients are largely unavailable.",
            "action": "Apply elemental sulphur or ammonium sulphate to lower pH.",
        })
        injected.append("ammonium_sulphate")
        warnings.append(
            f"Alkaline soil (pH {ph:.1f}) — phosphorus uptake is restricted. "
            "Acidify with ammonium sulphate or elemental sulphur."
        )

    legumes = {
        "beans", "soybean", "soybeans", "groundnuts", "cowpea",
        "chickpea", "lentil", "pigeonpeas", "pigeon peas", "kidney beans",
        "kidneybeans", "mungbean", "mung bean", "blackgram",
    }
    if crop_raw.lower() in legumes:
        for p in ml_fert_predictions:
            if p["fert_type"] in ("nitrogen",) and p["prob"] > 0.2:
                blocked.append(p["fert_key"])
        overrides.append({
            "reason": f"{_resolve_display_name(crop_raw)} fixes atmospheric nitrogen. "
                      "Applying nitrogen fertilizer suppresses root nodule formation.",
            "action": "Use DAP or SSP for phosphorus only. No Urea or CAN needed.",
        })
        warnings.append(
            f"{_resolve_display_name(crop_raw)} is a legume — "
            "do NOT apply nitrogen fertilizer. Use starter phosphorus (DAP) only."
        )

    chloride_sensitive = {"tobacco", "potato", "sweet potato", "sweetpotato", "tomato"}
    if crop_raw.lower() in chloride_sensitive:
        blocked.append("mop")
        injected.append("sop")
        overrides.append({
            "reason": f"{_resolve_display_name(crop_raw)} is chloride-sensitive. "
                      "MOP (Muriate of Potash) contains chloride which reduces quality.",
            "action": "Use SOP (Potassium Sulphate) instead of MOP.",
        })

    acid_preferring = {"tea", "coffee"}
    if crop_raw.lower() in acid_preferring:
        injected.append("ammonium_sulphate")
        overrides.append({
            "reason": f"{_resolve_display_name(crop_raw)} prefers acidic soil (pH 4.5–5.5). "
                      "Ammonium sulphate maintains acidity and provides sulphur.",
            "action": "Use Ammonium Sulphate as the primary N source.",
        })

    if annual_mm < 400:
        overrides.append({
            "reason": f"Very low rainfall ({annual_mm:.0f} mm/yr). "
                      "Standard broadcast fertilizer is wasteful on dry soil.",
            "action": "Apply micro-doses only — 1–2 g per planting hole. "
                      "Only apply after rainfall.",
        })
        warnings.append(
            "Micro-dosing required — do NOT broadcast fertilizer on dry soil."
        )

    if annual_mm > 1800:
        overrides.append({
            "reason": f"Very high rainfall ({annual_mm:.0f} mm/yr). "
                      "Single large applications will leach before crop absorbs them.",
            "action": "Split all nitrogen into at least 3 small applications.",
        })
        warnings.append(
            "High leaching risk — split ALL nitrogen applications into 3+ doses."
        )

    if organic_matter < 1.0:
        injected.append("compost")
        overrides.append({
            "reason": f"Organic matter is critically low ({organic_matter:.1f}%). "
                      "Soil cannot hold water or nutrients effectively.",
            "action": "Apply 10 t/ha compost before planting. "
                      "This is the single most impactful improvement.",
        })

    return {
        "overrides": overrides,
        "blocked":   list(set(blocked)),
        "injected":  list(set(injected)),
        "warnings":  warnings,
    }




def _infer_nutrient_strategy(
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    ph: float,
    organic_matter: float,
) -> dict:
    return {
        "needs_high_nitrogen":     nitrogen < 40,
        "needs_moderate_nitrogen": 40 <= nitrogen < 60,
        "nitrogen_adequate":       nitrogen >= 60,
        "needs_phosphorus":        phosphorus < 20,
        "phosphorus_adequate":     phosphorus >= 30,
        "needs_potassium":         potassium < 80,
        "potassium_adequate":      potassium >= 80,
        "needs_lime":              ph < 5.5,
        "needs_acidification":     ph > 8.0,
        "needs_organic_matter":    organic_matter < 2.0,
        "critical_organic":        organic_matter < 1.0,
        "ph_status": (
            "very_acidic"      if ph < 5.0  else
            "acidic"           if ph < 5.5  else
            "slightly_acidic"  if ph < 6.0  else
            "ideal"            if ph <= 7.0 else
            "slightly_alkaline"if ph <= 7.5 else
            "alkaline"         if ph <= 8.0 else
            "very_alkaline"
        ),
    }




def _build_fertilizer_plan(
    crop_raw:      str,
    crop_display:  str,
    nitrogen:      float,
    phosphorus:    float,
    potassium:     float,
    ph:            float,
    organic:       float,
    moisture:      float,
    annual_mm:     float,
    rainfall_band: str,
    rainfall_cat:  str,
) -> dict:
  
    soil_type = _infer_soil_type(ph, organic, moisture)

   
    ml_fert_preds = predict_fert_ml(
        nitrogen, phosphorus, potassium,
        ph, organic, moisture, annual_mm, crop_raw,
    )

   
    rain_plan = adjust_for_rainfall(
        annual_mm = annual_mm,
        crop      = crop_raw,
        ph        = ph,
        soil_type = soil_type,
    )

    
    deficiency_items = generate_fertilizer_plan(
        N              = nitrogen,
        P              = phosphorus,
        K              = potassium,
        ph             = ph,
        organic_matter = organic,
        rainfall_cat   = rainfall_cat,
        soil_type      = soil_type,
        crop           = crop_raw,
    )

    
    override_result = _algorithm_overrides(
        ml_fert_preds, nitrogen, phosphorus, potassium,
        ph, organic, crop_raw, rainfall_band, annual_mm,
    )
    blocked_keys  = set(override_result["blocked"])
    injected_keys = override_result["injected"]

    
    rain_items = []
    for step in rain_plan.get("plan", []):
        products = step.get("products", [])
        _prod_label = products[0] if products else step.get("action", "")
        rain_items.append({
            "type":            step.get("action", "Apply fertilizer"),
            "fert_key":        _normalize_fert(_prod_label),
            "applicationRate": ", ".join(products) if products else "—",
            "timing":          step.get("timing", ""),
            "notes":           step.get("note", ""),
            "alternative":     None,
            "confidence":      None,
            "products":        products,
            "source":          "algorithm",
        })

    
    if crop_raw.lower() in _LEGUME_CROPS:
        _filtered_rain = []
        for _item in rain_items:
            _text = (
                _item.get("type", "") + " " +
                _item.get("applicationRate", "") + " " +
                _item.get("notes", "")
            ).lower()
            if not any(_kw in _text for _kw in _NITROGEN_KEYWORDS):
                _filtered_rain.append(_item)
        rain_items = _filtered_rain

   
    def_items = []
    for d in deficiency_items:
        def_items.append({
            "type":            d.get("type", ""),
            "applicationRate": d.get("applicationRate", ""),
            "timing":          d.get("timing", ""),
            "notes":           d.get("notes", ""),
            "alternative":     d.get("alternative"),
            "confidence":      d.get("confidence"),
            "products":        [d.get("type", "")],
            "source":          "deficiency_algorithm",
        })

    
    # ── Injectable timing map ────────────────────────────────────────────
    # Each override fertilizer gets an agronomically correct timing label
    # rather than the generic "Before planting or as directed".
    # This controls both the display label AND the dedup slot (_normalize_timing).
    _INJECTED_TIMING = {
        # Soil corrections — must go BEFORE any fertilizer
        "lime":              "4–6 weeks before planting",
        "dolomitic_lime":    "4–6 weeks before planting",
        # Organic amendments — 2–4 weeks before
        "compost":           "2–4 weeks before planting",
        "manure":            "2–4 weeks before planting",
        "bokashi":           "2–4 weeks before planting",
        # Fertilizers that go in at planting alongside basal
        "sop":               "At planting (with basal)",
        "mop":               "At planting (with basal)",
        "ssp":               "At planting (with basal)",
        "tsp":               "At planting (with basal)",
        # N+S sources — used as top-dress or basal depending on crop
        "ammonium_sulphate": "At planting or first top-dressing",
        # Mid-season foliar
        "foliar":            "Mid-season (foliar spray)",
    }

    injected_items = []
    for key in injected_keys:
        fert_info = MALAWI_INJECTABLE_FERTILIZERS.get(key)
        if fert_info:
            timing = _INJECTED_TIMING.get(key, "Before planting")
            injected_items.append({
                "type":            (fert_info["products"] or [key])[0],
                "fert_key":        key,          # pre-computed — avoids parsing product name
                "applicationRate": "See notes",
                "timing":          timing,
                "notes":           fert_info["notes"],
                "alternative":     None,
                "confidence":      "Algorithm-injected — agronomic rule",
                "products":        fert_info["products"],
                "source":          "algorithm_override",
            })

   
    ml_supplementary = []
    if ml_fert_preds:
        for pred in ml_fert_preds[:3]:
            key = pred["fert_key"]
            if key in blocked_keys:
                continue
            mapping = FERT_CATEGORY_MAP.get(key, {})
            if not mapping:
                continue
            if pred["prob"] < 0.15:
                continue
            ml_supplementary.append({
                "type":            (mapping.get("products") or [pred["fert_display"]])[0],
                "applicationRate": "See algorithm plan",
                "timing":          "Cross-reference with plan above",
                "notes":           mapping.get("notes", "") +
                                   f" (ML model confidence: {pred['prob']*100:.0f}%)",
                "alternative":     None,
                "confidence":      f"ML suggestion — {pred['prob']*100:.0f}% probability",
                "products":        mapping.get("products", [pred["fert_display"]]),
                "source":          "ml_model",
            })

    

    merged_items: list = []
    _seen_keys:   set  = set()

    def _add_unique(item: dict) -> None:
        k = _item_key(item)
        if k not in _seen_keys:
            merged_items.append(item)
            _seen_keys.add(k)

    for _it in injected_items:    _add_unique(_it)   # highest priority
    for _it in rain_items:        _add_unique(_it)
    for _it in def_items:         _add_unique(_it)
    for _it in ml_supplementary:  _add_unique(_it)   # lowest priority

    
    _NO_MERGE_SLOTS = {
        "pre_planting",   
        "not_applicable", 
        "seasonal",       
        "top_dress_1", "top_dress_2", "top_dress_3",  
        "flowering",      
    }

    from collections import OrderedDict
    _slot_buckets: OrderedDict = OrderedDict()   # slot → lead item (mutable)

    for _it in merged_items:
        _slot = _normalize_timing(_it.get("timing", ""))
        if _slot in _NO_MERGE_SLOTS:
            
            _slot_buckets[(_slot, id(_it))] = _it
        elif _slot not in _slot_buckets:
            
            _slot_buckets[_slot] = dict(_it)  
        else:
            
            _lead = _slot_buckets[_slot]
            
            for _p in _it.get("products", []):
                if _p not in _lead["products"]:
                    _lead["products"].append(_p)
            
            _existing_rate = _lead.get("applicationRate", "") or ""
            _new_rate      = _it.get("applicationRate", "") or ""
            if _new_rate and _new_rate != "—" and _new_rate not in _existing_rate:
                _lead["applicationRate"] = (
                    (_existing_rate.rstrip("—").strip() + "  +  " + _new_rate)
                    if _existing_rate and _existing_rate != "—"
                    else _new_rate
                )
            
            _existing_notes = _lead.get("notes", "") or ""
            _new_notes      = _it.get("notes", "") or ""
            if _new_notes and _new_notes not in _existing_notes:
                _lead["notes"] = (
                    (_existing_notes + "\n" + _new_notes)
                    if _existing_notes
                    else _new_notes
                )

    merged_items = list(_slot_buckets.values())

    
    all_warnings = list(rain_plan.get("warnings", []))
    all_warnings += override_result["warnings"]
    seen_w: set        = set()
    deduped_warnings   = []
    for w in all_warnings:
        key_w = w[:50]
        if key_w not in seen_w:
            deduped_warnings.append(w)
            seen_w.add(key_w)

   
    basal = basal_rate = topdress = topdress_rate = topdress_timing = None
    notes_legacy = rain_plan.get("cropNote") or None

    for step in rain_plan.get("plan", []):
        products = step.get("products", [])
        timing   = step.get("timing", "").lower()
        if "planting" in timing and basal is None:
            basal      = step.get("action", "")
            basal_rate = ", ".join(products) if products else None
        elif "top-dress" in timing or "top-dressing" in timing:
            if topdress is None:
                topdress        = step.get("action", "")
                topdress_rate   = ", ".join(products) if products else None
                topdress_timing = step.get("timing", "")

   
    ml_fert_meta = None
    if ml_fert_preds:
        ml_fert_meta = {
            "topSuggestion":   ml_fert_preds[0]["fert_display"] if ml_fert_preds else None,
            "topProbability":  round(ml_fert_preds[0]["prob"] * 100, 1) if ml_fert_preds else None,
            "allPredictions":  [
                {
                    "fertilizer":  p["fert_display"],
                    "probability": round(p["prob"] * 100, 1),
                    "blocked":     p["fert_key"] in blocked_keys,
                }
                for p in ml_fert_preds[:5]
            ],
            "overrideApplied": len(override_result["overrides"]) > 0,
            "overrideReasons": [o["reason"] for o in override_result["overrides"]],
        }

    return {
        "items":            merged_items,
        "warnings":         deduped_warnings,
        "organicAdvice":    rain_plan.get("organicAdvice", ""),
        "confidence":       rain_plan.get("confidence"),
        "nutrientStrategy": _infer_nutrient_strategy(
                                nitrogen, phosphorus, potassium, ph, organic),
        "mlFertPrediction": ml_fert_meta,
        
        "basal":            basal,
        "basal_rate":       basal_rate,
        "topdress":         topdress,
        "topdress_rate":    topdress_rate,
        "topdress_timing":  topdress_timing,
        "notes":            notes_legacy,
    }




def predict_crop_ml(N, P, K, temperature, humidity, ph, annual_rainfall_mm):
    
    features        = np.array([[N, P, K, temperature, humidity, ph, annual_rainfall_mm]])
    features_scaled = crop_scaler.transform(features)
    raw_probs       = crop_model.predict_proba(features_scaled)[0]

    pairs = sorted(
        zip(crop_encoder.classes_, raw_probs),
        key=lambda x: x[1],
        reverse=True,
    )
    return [
        {
            "crop":     _resolve_display_name(crop_raw),
            "crop_raw": crop_raw,
            "raw_prob": prob,
        }
        for crop_raw, prob in pairs
    ]


def rescale_confidences(predictions: list) -> list:
    """Rescale raw probs so they sum to 100% within the filtered list."""
    if not predictions:
        return predictions
    total = sum(p["raw_prob"] for p in predictions)
    if total == 0:
        n = len(predictions)
        for p in predictions:
            p["confidence"] = round(100.0 / n, 1)
        return predictions
    for p in predictions:
        p["confidence"] = round((p["raw_prob"] / total) * 100, 1)
    return predictions




TARGET = 5

def _apply_filters(all_predictions: list, allowed_zone: set, allowed_use: set) -> list:
    
    selected  = []
    seen_raws = set()

    def _fill(candidates: list, pool: set) -> None:
        for p in candidates:
            if len(selected) >= TARGET:
                return
            raw = p["crop_raw"].lower()
            if raw in pool and raw not in seen_raws:
                selected.append(p)
                seen_raws.add(raw)

    _fill(all_predictions, allowed_zone & allowed_use)
    if len(selected) < TARGET:
        _fill(all_predictions, allowed_use - allowed_zone)
    if len(selected) < TARGET:
        _fill(all_predictions, allowed_zone - allowed_use)
    if len(selected) < TARGET:
        for p in all_predictions:
            if len(selected) >= TARGET:
                break
            raw = p["crop_raw"].lower()
            if raw not in seen_raws:
                selected.append(p)
                seen_raws.add(raw)

    return selected




def resolve_rainfall(district_name: str, district: dict) -> dict:
   
    coords = DISTRICT_COORDINATES.get(district_name)

    live_7day_mm = None
    live_daily   = None
    if coords:
        live = get_live_rainfall(coords[0], coords[1])
        if live:
            live_7day_mm = live["total_mm"]
            live_daily   = live["daily_forecast"]

    annual_mm         = None
    annual_source     = None
    annual_confidence = 60
    historical_years  = []
    historical_values = []

    if coords:
        hist = get_satellite_annual_history(coords[0], coords[1])
        if hist and hist.get("annual_mm"):
            annual_mm         = hist["annual_mm"]
            annual_source     = hist["source"]
            annual_confidence = 85
            historical_years  = hist["years"]
            historical_values = hist["values"]

    if annual_mm is None:
        annual_mm         = district["avgRainfallMm"]
        annual_source     = "District Historical Average"
        annual_confidence = 55

    return {
        "annual_mm":         annual_mm,
        "annual_source":     annual_source,
        "annual_confidence": annual_confidence,
        "historical_years":  historical_years,
        "historical_values": historical_values,
        "live_7day_mm":      live_7day_mm,
        "live_daily":        live_daily,
    }




def build_reason(
    rank, crop_name, confidence,
    district_name, annual_mm, rainfall_band,
    land_use="food", previous_crop="",
):
    rank_labels = [
        "Best choice", "Second choice", "Third choice",
        "Fourth choice", "Fifth choice",
    ]
    rank_label = rank_labels[rank] if rank < len(rank_labels) else f"Choice #{rank + 1}"

    band_plain = {
        "Very Low": "very dry conditions",
        "Low":      "dry conditions",
        "Moderate": "average rainfall",
        "High":     "good rainfall",
        "Very High":"very high rainfall",
    }.get(rainfall_band, rainfall_band)

    conf_plain = (
        "very well suited"  if confidence >= 60 else
        "well suited"       if confidence >= 35 else
        "moderately suited" if confidence >= 15 else
        "worth considering"
    )

    use_label = LAND_USE_LABELS.get(land_use, land_use)

    reason = (
        f"{rank_label} for {district_name}. "
        f"This crop is {conf_plain} to your soil and "
        f"the {band_plain} ({annual_mm:,}mm/yr). "
        f"Suits your {use_label} goal."
    )

    if previous_crop and previous_crop.lower() not in ("", "none", "unknown"):
        reason += f" Evaluated in rotation after {previous_crop.title()}."

    return reason




@recommend_bp.route("/recommend", methods=["POST"])
def recommend():

    body = request.get_json(silent=True) or {}

    required = [
        "nitrogen", "phosphorus", "potassium", "ph",
        "moisture", "temperature", "organicMatter", "districtName",
    ]
    missing = [f for f in required if body.get(f) is None]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    nitrogen      = float(body["nitrogen"])
    phosphorus    = float(body["phosphorus"])
    potassium     = float(body["potassium"])
    ph            = float(body["ph"])
    moisture      = float(body["moisture"])
    temperature   = float(body["temperature"])
    organic       = float(body["organicMatter"])
    district_name = body["districtName"]

    land_use      = (body.get("landUse")      or "food").lower().strip()
    previous_crop = (body.get("previousCrop") or "").lower().strip()

    if land_use not in LAND_USE_MAP:
        land_use = "food"

    district = next(
        (d for d in MALAWI_DISTRICTS if d["name"] == district_name), None
    )
    if not district:
        return jsonify({"error": f"Unknown district: {district_name}"}), 400

    rainfall_data     = resolve_rainfall(district_name, district)
    annual_mm         = rainfall_data["annual_mm"]
    annual_source     = rainfall_data["annual_source"]
    annual_confidence = rainfall_data["annual_confidence"]
    historical_years  = rainfall_data["historical_years"]
    historical_values = rainfall_data["historical_values"]
    live_7day_mm      = rainfall_data["live_7day_mm"]
    live_daily        = rainfall_data["live_daily"]

    rainfall_band = get_rainfall_band(annual_mm)
    rainfall_category = (
        "Very Low"  if annual_mm < 400  else
        "Low"       if annual_mm < 650  else
        "Moderate"  if annual_mm < 950  else
        "High"      if annual_mm < 1400 else
        "Very High"
    )

    all_predictions = predict_crop_ml(
        nitrogen, phosphorus, potassium,
        temperature, moisture, ph,
        annual_mm,
    )

    zone         = CLIMATE_ZONES.get(district_name, DEFAULT_ZONE)
    allowed_zone = {c.lower() for c in ZONE_CROPS.get(zone, [])}
    allowed_use  = {c.lower() for c in LAND_USE_MAP.get(land_use, [])}

    filtered = _apply_filters(all_predictions, allowed_zone, allowed_use)
    filtered = rescale_confidences(filtered)

    crops = []
    for i, pred in enumerate(filtered):

        crop_display = pred["crop"]
        crop_raw     = pred["crop_raw"]

        stat = next(
            (c for c in CROP_STATISTICS
             if _resolve_display_name(c["label"]) == crop_display
             or c["label"] == crop_raw),
            None,
        )

        fertilizer_plan = _build_fertilizer_plan(
            crop_raw      = crop_raw,
            crop_display  = crop_display,
            nitrogen      = nitrogen,
            phosphorus    = phosphorus,
            potassium     = potassium,
            ph            = ph,
            organic       = organic,
            moisture      = moisture,
            annual_mm     = annual_mm,
            rainfall_band = rainfall_band,
            rainfall_cat  = rainfall_category,
        )

        rotation_advice = get_rotation_advice(previous_crop, crop_raw)

        crops.append({
            "crop":       crop_display,
            "confidence": pred["confidence"],
            "score":      max(10, round(95 - i * 10)),
            "season":     stat["season"] if stat else "Oct–Apr",
            "emoji":      stat["emoji"]  if stat else "🌱",

            "reason": build_reason(
                i, crop_display, pred["confidence"],
                district_name, annual_mm, rainfall_band,
                land_use, previous_crop,
            ),

            "fertilizerPlan": fertilizer_plan,
            "rotationAdvice": rotation_advice,
        })

    soil_alerts     = get_soil_alerts(nitrogen, phosphorus, potassium, ph, annual_mm)
    soil_assessment = assess_soil(nitrogen, phosphorus, potassium, ph, organic, moisture)
    rotation_tip    = get_general_rotation_tip(previous_crop)

    global_nutrient_strategy = _infer_nutrient_strategy(
        nitrogen, phosphorus, potassium, ph, organic
    )

    return jsonify({
        "crops": crops,

        "farmerContext": {
            "landUse":      land_use,
            "landUseLabel": LAND_USE_LABELS.get(land_use, land_use),
            "previousCrop": previous_crop or None,
            "rotationTip":  rotation_tip,
        },

        "rainfall": {
            "annualForecastMm":    annual_mm,
            "annualSource":        annual_source,
            "annualConfidence":    annual_confidence,
            "annualBand":          rainfall_band,
            "annualCategory":      rainfall_category,
            "annualDescription":   get_band_description(annual_mm),
            "historicalYears":     historical_years,
            "historicalValues":    historical_values,
            "live7DayMm":          live_7day_mm,
            "live7DayDescription": (
                f"Expected rainfall in the next 7 days: {live_7day_mm}mm"
                if live_7day_mm is not None else None
            ),
            "liveDailyForecast":   live_daily,
        },

        
        "forecastedRainfall":      annual_mm,
        "rainfallSource":          annual_source,
        "rainfallBand":            rainfall_band,
        "rainfallCategory":        rainfall_category,
        "rainfallBandDescription": get_band_description(annual_mm),

        "soilAssessment":   soil_assessment,
        "soilAlerts":       soil_alerts,
        "nutrientStrategy": global_nutrient_strategy,

        "districtInfo": {
            "district":        district_name,
            "climateZone":     zone,
            "zoneDescription": ZONE_DESCRIPTIONS.get(zone, ""),
        },

        "mlPrediction": {
            "cropModel":  "Random Forest (smooth probabilities)",
            "fertModel":  "Random Forest + Algorithm Override" if fert_model else "Algorithm-only",
            "topCrop":    filtered[0]["crop"]       if filtered else None,
            "topConf":    filtered[0]["confidence"] if filtered else None,
            "hybridMode": fert_model is not None,
        },
    })
