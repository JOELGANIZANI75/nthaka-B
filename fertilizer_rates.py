
LEGUME_CROPS = {
    "beans", "kidney beans", "kidneybeans",
    "soybean", "soybeans",
    "groundnuts",
    "pigeon peas", "pigeonpeas",
    "cowpea",
    "chickpea",
    "lentil",
    "mungbean", "mung bean",
    "blackgram",
}




CROP_BASE_RATES = {

    "maize": {
        "basal_npk": 200, "urea": 100, "dap_extra": 0,   "k_extra": 0,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Malawi's primary staple. High N demand at V6 stage. "
                "NPK 23:21:0 basal standard per MoA recommendation."
    },
    "rice": {
        "basal_npk": 150, "urea": 100, "dap_extra": 0,   "k_extra": 20,
        "preferred_n": "urea",
        "fertilizer_strategy": "standard",
        "note": "Flooded paddies fix some N but still need top-dress. "
                "K important for stem strength."
    },
    "sorghum": {
        "basal_npk": 100, "urea": 60,  "dap_extra": 0,   "k_extra": 0,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Drought-tolerant. Lower rates needed. Responds well to split N."
    },
    "millet": {
        "basal_npk": 80,  "urea": 50,  "dap_extra": 0,   "k_extra": 0,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Efficient N user. Lower basal still gives good yield."
    },
    "wheat": {
        "basal_npk": 150, "urea": 100, "dap_extra": 0,   "k_extra": 0,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Mainly grown in Malawi highlands. CAN preferred on acidic highland soils."
    },

    
    "beans": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 30,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Nitrogen-fixing legume. Apply DAP (phosphorus only) at planting "
                "to boost root nodule formation. Never apply Urea or NPK blends."
    },
    "kidney beans": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 30,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Nitrogen-fixing legume. DAP at planting boosts nodulation. No Urea or NPK."
    },
    "kidneybeans": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 30,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Same as kidney beans."
    },
    "soybean": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 40,  "k_extra": 20,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Nitrogen-fixing legume. High P demand for seed fill. "
                "K important for oil quality. "
                "Bradyrhizobium japonicum inoculant strongly recommended alongside DAP."
    },
    "soybeans": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 40,  "k_extra": 20,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Same as soybean."
    },
    "groundnuts": {
        "basal_npk":  0,   "urea": 0,   "dap_extra": 50,  "k_extra": 30,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "gypsum_kg_ha": 200,   # calcium for pod fill at early flowering
        "note": "Nitrogen-fixing legume. Do NOT apply NPK or Urea. "
                "Apply DAP (50 kg/ha) for phosphorus at planting. "
                "Apply MOP or SOP (30 kg/ha) for potassium at planting. "
                "Apply gypsum (200 kg/ha) at early flowering for calcium — "
                "prevents empty pod disorder."
    },
    "pigeon peas": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 30,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Deep-rooted nitrogen-fixing legume. DAP at planting only. "
                "Very efficient N fixer — minimal input needed."
    },
    "pigeonpeas": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 30,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Same as pigeon peas."
    },
    "cowpea": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 25,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Drought-tolerant nitrogen-fixing legume. Starter DAP only. Low input."
    },
    "chickpea": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 30,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Nitrogen-fixing legume. Starter phosphorus (DAP) only."
    },
    "lentil": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 25,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Nitrogen-fixing legume. Minimal fertilizer. DAP at planting only."
    },
    "mungbean": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 25,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Nitrogen-fixing legume. Excellent rotation crop — "
                "leaves nitrogen in soil for following cereal."
    },
    "mung bean": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 25,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Same as mungbean."
    },
    "blackgram": {
        "basal_npk": 0,   "urea": 0,   "dap_extra": 25,  "k_extra": 0,
        "preferred_n": "none",
        "fertilizer_strategy": "legume",
        "note": "Nitrogen-fixing legume. Low fertilizer input. DAP only."
    },

    "cassava": {
        "basal_npk": 100, "urea": 40,  "dap_extra": 0,   "k_extra": 50,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "root_crop",
        "note": "High K demand for tuber starch. Low N — excess N causes "
                "leafy growth at expense of roots."
    },
    "sweet potato": {
        "basal_npk": 100, "urea": 40,  "dap_extra": 0,   "k_extra": 60,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "root_crop",
        "note": "Very high K demand. Excess N reduces tuber yield. "
                "SOP preferred over MOP to avoid chloride."
    },
    "sweetpotato": {
        "basal_npk": 100, "urea": 40,  "dap_extra": 0,   "k_extra": 60,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "root_crop",
        "note": "Same as sweet potato."
    },
    "potato": {
        "basal_npk": 200, "urea": 80,  "dap_extra": 0,   "k_extra": 80,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "root_crop",
        "note": "High NPK demand. K critical for tuber quality. "
                "SOP preferred — chloride from MOP reduces starch content."
    },

    "tobacco": {
        "basal_npk": 150, "urea": 60,  "dap_extra": 0,   "k_extra": 120,
        "preferred_n": "can",
        "fertilizer_strategy": "standard",
        "note": "Very high K demand for leaf quality. CAN preferred over Urea "
                "— Urea causes leaf tip burn on flue-cured tobacco."
    },
    "cotton": {
        "basal_npk": 150, "urea": 120, "dap_extra": 0,   "k_extra": 40,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High N demand during boll formation. K for fibre quality."
    },
    "sugarcane": {
        "basal_npk": 200, "urea": 150, "dap_extra": 0,   "k_extra": 80,
        "preferred_n": "urea",
        "fertilizer_strategy": "perennial",
        "note": "Very high N and K demand over long growing season. "
                "Multiple split applications essential."
    },
    "tea": {
        "basal_npk": 200, "urea": 130, "dap_extra": 0,   "k_extra": 50,
        "preferred_n": "ammonium_sulphate",
        "fertilizer_strategy": "perennial",
        "note": "Tea prefers acid soils (pH 4.5–5.5). Ammonium sulphate "
                "recommended — maintains acidity and provides sulphur."
    },
    "coffee": {
        "basal_npk": 200, "urea": 120, "dap_extra": 0,   "k_extra": 60,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "perennial",
        "note": "Perennial. High K for fruit quality."
    },

    "sunflower": {
        "basal_npk": 120, "urea": 60,  "dap_extra": 0,   "k_extra": 20,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Moderate NPK. Boron micronutrient important for seed set."
    },
    "sesame": {
        "basal_npk": 80,  "urea": 40,  "dap_extra": 0,   "k_extra": 0,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Low input crop. Over-fertilisation causes excessive leafy growth."
    },

    "tomato": {
        "basal_npk": 150, "urea": 80,  "dap_extra": 30,  "k_extra": 60,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High P at transplanting for root establishment. "
                "High K for fruit quality and disease resistance."
    },
    "onion": {
        "basal_npk": 150, "urea": 80,  "dap_extra": 20,  "k_extra": 40,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High N demand early. Reduce N at bulbing stage. "
                "Sulphur important for flavour."
    },
    "cabbage": {
        "basal_npk": 150, "urea": 100, "dap_extra": 20,  "k_extra": 30,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High N demand for leaf production. Split N into 3 applications."
    },
    "okra": {
        "basal_npk": 120, "urea": 60,  "dap_extra": 0,   "k_extra": 20,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Moderate NPK. Responds well to compost."
    },
    "pumpkin": {
        "basal_npk": 120, "urea": 60,  "dap_extra": 0,   "k_extra": 30,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High K for fruit development. Compost improves yield."
    },
    "cucumber": {
        "basal_npk": 120, "urea": 70,  "dap_extra": 20,  "k_extra": 40,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "Frequent small applications better than one large dose."
    },
    "eggplant": {
        "basal_npk": 140, "urea": 80,  "dap_extra": 20,  "k_extra": 40,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High K for fruit quality."
    },
    "chili": {
        "basal_npk": 130, "urea": 70,  "dap_extra": 20,  "k_extra": 40,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High K for fruit quality and capsaicin development."
    },
    "watermelon": {
        "basal_npk": 150, "urea": 80,  "dap_extra": 20,  "k_extra": 50,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High K for fruit sweetness. Reduce N after vine establishment."
    },
    "muskmelon": {
        "basal_npk": 140, "urea": 70,  "dap_extra": 20,  "k_extra": 50,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "High K for sweetness. Reduce N at fruit set."
    },

    "banana": {
        "basal_npk": 180, "urea": 100, "dap_extra": 0,   "k_extra": 100,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "perennial",
        "note": "Very high K demand — banana removes 400+ kg K/ha/year. "
                "Apply K in multiple small doses."
    },
    "mango": {
        "basal_npk": 120, "urea": 60,  "dap_extra": 0,   "k_extra": 40,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "perennial",
        "note": "Perennial tree. Fertilize twice yearly: before rains and after harvest."
    },
    "papaya": {
        "basal_npk": 150, "urea": 80,  "dap_extra": 0,   "k_extra": 50,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "perennial",
        "note": "Heavy feeder. Monthly small applications better than one large dose."
    },
    "guava": {
        "basal_npk": 100, "urea": 50,  "dap_extra": 0,   "k_extra": 30,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "perennial",
        "note": "Perennial tree. Light annual application after harvest."
    },
    "orange": {
        "basal_npk": 150, "urea": 80,  "dap_extra": 0,   "k_extra": 60,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "perennial",
        "note": "High K for juice quality. Magnesium important — dolomitic lime on acidic soils."
    },
    "coconut": {
        "basal_npk": 150, "urea": 80,  "dap_extra": 0,   "k_extra": 80,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "perennial",
        "note": "Very high K demand. Chloride from MOP is tolerated."
    },

    
    "_default": {
        "basal_npk": 150, "urea": 80,  "dap_extra": 0,   "k_extra": 0,
        "preferred_n": "urea_or_can",
        "fertilizer_strategy": "standard",
        "note": "General recommendation. Add this crop to CROP_BASE_RATES for precision."
    },
}



RAINFALL_ADJUSTMENTS = {
    "Very Low":  {"npk": 0.60, "urea": 0.50, "k": 1.00, "split": 1, "method": "micro-dosing"},
    "Low":       {"npk": 0.80, "urea": 0.70, "k": 1.00, "split": 1, "method": "standard"},
    "Moderate":  {"npk": 1.00, "urea": 1.00, "k": 1.00, "split": 2, "method": "standard"},
    "High":      {"npk": 1.00, "urea": 1.00, "k": 1.10, "split": 3, "method": "split"},
    "Very High": {"npk": 1.00, "urea": 0.80, "k": 1.20, "split": 3, "method": "slow-release"},
}
