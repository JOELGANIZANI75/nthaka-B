
_CROP_RAINFALL_RANGES = [
    {"crop": "Sorghum",      "min": 300,  "max": 900,  "emoji": "🌾"},
    {"crop": "Millet",       "min": 300,  "max": 800,  "emoji": "🌾"},
    {"crop": "Groundnuts",   "min": 500,  "max": 1200, "emoji": "🥜"},
    {"crop": "Cassava",      "min": 600,  "max": 1500, "emoji": "🍠"},
    {"crop": "Maize",        "min": 600,  "max": 1200, "emoji": "🌽"},
    {"crop": "Beans",        "min": 650,  "max": 1100, "emoji": "🫘"},
    {"crop": "Sweet Potato", "min": 700,  "max": 1300, "emoji": "🍠"},
    {"crop": "Tobacco",      "min": 700,  "max": 1200, "emoji": "🌿"},
    {"crop": "Soybean",      "min": 700,  "max": 1100, "emoji": "🌱"},
    {"crop": "Cotton",       "min": 700,  "max": 1300, "emoji": "🌿"},
    {"crop": "Pigeonpeas",   "min": 600,  "max": 1200, "emoji": "🫘"},
    {"crop": "Cowpea",       "min": 400,  "max": 1000, "emoji": "🫘"},
    {"crop": "Sunflower",    "min": 500,  "max": 1000, "emoji": "🌻"},
    {"crop": "Rice",         "min": 1000, "max": 2500, "emoji": "🍚"},
    {"crop": "Sugarcane",    "min": 1200, "max": 2500, "emoji": "🎋"},
    {"crop": "Tea",          "min": 1200, "max": 2500, "emoji": "🍵"},
    {"crop": "Coffee",       "min": 1000, "max": 2000, "emoji": "☕"},
    {"crop": "Banana",       "min": 900,  "max": 2000, "emoji": "🍌"},
]


def get_crop_suitability_by_rainfall(annual_mm: float) -> list:
    """
    Return up to 8 crops that are suitable for the given annual rainfall,
    scored and sorted by how close the rainfall is to each crop's ideal centre.

    Returns:
        [{"crop": str, "emoji": str, "suitability": int (10–100)}, ...]
    """
    result = []
    for c in _CROP_RAINFALL_RANGES:
        if c["min"] <= annual_mm <= c["max"]:
            centre     = (c["min"] + c["max"]) / 2
            half_range = (c["max"] - c["min"]) / 2
            distance   = abs(annual_mm - centre)
            score      = max(10, 100 - round((distance / half_range) * 30))
            result.append({
                "crop":        c["crop"],
                "emoji":       c["emoji"],
                "suitability": score,
            })
    return sorted(result, key=lambda x: -x["suitability"])[:8]




def get_fertilizer_calendar(annual_mm: float) -> list:
    """
    Return a month-by-month fertilizer action plan based on rainfall band.
    Covers October–March (Malawi's main growing season).

    Returns:
        [{"month": str, "action": str}, ...]
    """
    if annual_mm < 650:
        return [
            {
                "month":  "November",
                "action": "Prepare soil. Apply 5–10 t/ha compost or manure, "
                          "2–3 weeks before planting.",
            },
            {
                "month":  "December",
                "action": "Plant seeds. Use micro-dosing: 1–2 g NPK per planting hole. "
                          "Do not broadcast.",
            },
            {
                "month":  "January",
                "action": "Weed carefully. Apply Urea or CAN top-dressing only after "
                          "rainfall (max 30 kg/ha).",
            },
            {
                "month":  "February",
                "action": "Second top-dressing if rains are steady. "
                          "Skip if soil is dry — wait for rain first.",
            },
            {
                "month":  "March",
                "action": "Final monitoring. No more fertilizer — dry season approaching.",
            },
        ]

    if annual_mm < 950:
        return [
            {
                "month":  "November",
                "action": "Prepare soil. Add lime if pH below 6.0 (2 t/ha). "
                          "Apply 5 t/ha compost.",
            },
            {
                "month":  "December",
                "action": "Plant with basal NPK 23:21:0 at 200 kg/ha. "
                          "Place 5 cm from seed in planting row.",
            },
            {
                "month":  "January",
                "action": "Weed. First Urea or CAN top-dressing at 4–6 weeks: "
                          "50 kg/ha after rainfall.",
            },
            {
                "month":  "February",
                "action": "Second top-dressing: 50 kg/ha Urea or CAN. "
                          "Check for pests and diseases weekly.",
            },
            {
                "month":  "March",
                "action": "Final pest and disease check. "
                          "No fertilizer — focus on crop protection.",
            },
        ]

    
    return [
        {
            "month":  "November",
            "action": "Prepare soil. Apply lime if pH below 6.0. "
                      "Make ridges or raised beds to prevent waterlogging.",
        },
        {
            "month":  "December",
            "action": "Plant with basal NPK 23:21:0 at 200 kg/ha. "
                      "In very high rainfall, split into 2 × 100 kg/ha.",
        },
        {
            "month":  "January",
            "action": "First Urea or CAN top-dressing: 40 kg/ha only. "
                      "Heavy rain will leach more if you apply too much.",
        },
        {
            "month":  "February",
            "action": "Second top-dressing: 40 kg/ha. "
                      "Watch for fungal diseases — wet conditions spread them fast.",
        },
        {
            "month":  "March",
            "action": "Third top-dressing if crop is pale: 20 kg/ha maximum. "
                      "Stop all fertilizer by end of March.",
        },
    ]
