
LEGUMES = {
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

HEAVY_FEEDERS = {
    "maize", "tobacco", "cotton", "sugarcane", "rice", "wheat",
}

CEREALS = {
    "maize", "rice", "sorghum", "millet", "wheat",
}

ROOT_CROPS = {
    "cassava", "sweet potato", "sweetpotato", "potato",
}

CASH_CROPS = {
    "tobacco", "cotton", "sugarcane", "tea", "coffee",
}




GOOD_ROTATIONS = {
    "maize":        ["beans", "groundnuts", "soybean", "pigeonpeas", "cowpea",
                     "sweet potato", "cassava"],
    "rice":         ["pigeonpeas", "beans", "groundnuts", "soybean"],
    "sorghum":      ["beans", "groundnuts", "cowpea", "soybean"],
    "millet":       ["beans", "groundnuts", "soybean", "cowpea"],
    "wheat":        ["beans", "groundnuts", "soybean"],

    "beans":        ["maize", "sorghum", "millet", "cassava", "rice", "cotton"],
    "groundnuts":   ["maize", "sorghum", "millet", "cassava", "cotton"],
    "soybean":      ["maize", "sorghum", "millet", "rice", "cotton"],
    "soybeans":     ["maize", "sorghum", "millet", "rice", "cotton"],
    "pigeonpeas":   ["maize", "sorghum", "millet", "cotton"],
    "cowpea":       ["maize", "sorghum", "millet", "cotton"],
    "chickpea":     ["maize", "sorghum", "wheat"],
    "lentil":       ["maize", "sorghum", "wheat"],
    "mungbean":     ["maize", "sorghum", "millet"],
    "mung bean":    ["maize", "sorghum", "millet"],
    "blackgram":    ["maize", "sorghum", "millet"],
    "kidneybeans":  ["maize", "sorghum", "cassava"],
    "kidney beans": ["maize", "sorghum", "cassava"],

    "cassava":      ["maize", "groundnuts", "beans", "sorghum"],
    "sweet potato": ["maize", "beans", "soybean"],
    "sweetpotato":  ["maize", "beans", "soybean"],
    "potato":       ["maize", "beans", "soybean", "sorghum"],

    "tobacco":   ["maize", "beans", "groundnuts", "sorghum"],
    "cotton":    ["maize", "beans", "soybean", "groundnuts"],
    "sunflower": ["maize", "beans", "soybean"],
}


_N_REDUCTION = {
    "groundnuts":   "30–50 kg/ha",
    "soybean":      "30–50 kg/ha",
    "soybeans":     "30–50 kg/ha",
    "beans":        "20–30 kg/ha",
    "cowpea":       "20–30 kg/ha",
    "pigeonpeas":   "20–30 kg/ha",
    "pigeon peas":  "20–30 kg/ha",
    "mungbean":     "15–25 kg/ha",
    "mung bean":    "15–25 kg/ha",
    "blackgram":    "15–25 kg/ha",
    "lentil":       "15–25 kg/ha",
    "chickpea":     "15–25 kg/ha",
    "kidneybeans":  "20–30 kg/ha",
    "kidney beans": "20–30 kg/ha",
}



def _cereal_options(crop_key: str) -> str:
    """Return a comma-separated string of cereal options after a given crop."""
    good_next   = GOOD_ROTATIONS.get(crop_key, [])
    cereals     = [c.title() for c in good_next if c in CEREALS]
    return ", ".join(cereals[:3]) if cereals else "Maize, Sorghum, or Millet"


def _legume_options(crop_key: str) -> str:
    """Return a comma-separated string of legume options after a given crop."""
    good_next = GOOD_ROTATIONS.get(crop_key, [])
    legumes   = [c.title() for c in good_next if c in LEGUMES]
    return ", ".join(legumes[:3]) if legumes else "Beans, Groundnuts, or Cowpea"



def get_rotation_advice(previous_crop: str, current_crop: str):
   
    prev = (previous_crop or "").strip().lower()
    curr = (current_crop  or "").strip().lower()

    if not prev or prev in ("none", "unknown", ""):
        return None

    prev_is_legume = prev in LEGUMES
    curr_is_legume = curr in LEGUMES
    n_reduction    = _N_REDUCTION.get(prev) if prev_is_legume else None

    
    if prev == "tobacco" and curr == "tobacco":
        return {
            "type":    "avoid",
            "message": "Avoid: Tobacco after Tobacco — TMV, nematodes, lease rules.",
            "recommendation": (
                "Tobacco monoculture rapidly builds tobacco mosaic virus (TMV), "
                "root-knot nematodes, and Phytophthora. "
                "Many Malawi estate lease agreements explicitly prohibit "
                "back-to-back tobacco on the same land. "
                "Rotate with Maize, Beans, or Groundnuts for at least 2 seasons "
                "before returning to tobacco."
            ),
            "nitrogenBenefit":   False,
            "reduceNFertilizer": None,
        }

    if prev == curr:
        if curr_is_legume:
            cereal_opts = _cereal_options(curr)
            return {
                "type":    "avoid",
                "message": f"Avoid: {curr.title()} after {curr.title()} — legume monoculture.",
                "recommendation": (
                    f"Repeating {curr.title()} builds up Sclerotinia, Fusarium, "
                    "and root-knot nematodes in the soil. There is also no nitrogen "
                    "benefit — legumes do not use nitrogen fixed by other legumes; "
                    "only cereals benefit from residual N. "
                    f"Rotate with a nitrogen-demanding cereal ({cereal_opts}) "
                    "to utilise the soil nitrogen and break the disease cycle."
                ),
                "nitrogenBenefit":   False,
                "reduceNFertilizer": None,
            }

        extra = ""
        if curr in HEAVY_FEEDERS:
            extra = (
                f" {curr.title()} is a heavy feeder — "
                "repeating it depletes soil nitrogen and increases disease pressure."
            )
        return {
            "type":    "avoid",
            "message": f"Avoid: {curr.title()} after {curr.title()} — monoculture.",
            "recommendation": (
                f"You grew {curr.title()} last season and are repeating it.{extra} "
                "Rotate with a legume (Beans, Groundnuts, Soybean, or Cowpea) "
                "to restore nitrogen and break pest cycles. "
                "If you must repeat, increase fertilizer rates by 20% "
                "and scout for pests and diseases from week 2 onwards."
            ),
            "nitrogenBenefit":   False,
            "reduceNFertilizer": None,
        }

    if prev_is_legume and curr_is_legume:
        cereal_opts = _cereal_options(prev)
        return {
            "type":    "poor",
            "message": (
                f"Poor rotation: {curr.title()} after {prev.title()} — "
                "two legumes in a row."
            ),
            "recommendation": (
                f"Planting {curr.title()} after {prev.title()} shares the same "
                "soil pathogens (Sclerotinia, Fusarium, root-knot nematodes). "
                "There is also no nitrogen benefit — legumes do not use N fixed "
                "by other legumes; only cereals benefit from that residual nitrogen. "
                f"After {prev.title()}, plant a nitrogen-demanding cereal "
                f"({cereal_opts}) to capture the soil nitrogen "
                "and break the disease cycle."
            ),
            "nitrogenBenefit":   False,
            "reduceNFertilizer": None,
        }

    if prev_is_legume and not curr_is_legume:
        return {
            "type":    "positive",
            "message": (
                f"Good sequence — {prev.title()} last season enriched the soil "
                f"with nitrogen, benefiting {curr.title()} this season."
            ),
            "recommendation": (
                f"You may reduce your nitrogen fertilizer rate by approximately "
                f"{n_reduction} compared to continuous cereal cropping. "
                "Monitor crop colour at 4 weeks — if pale yellow, apply a small "
                "top-dressing of CAN or Urea and adjust the next season. "
                "Apply full phosphorus and potassium as normal — "
                "the nitrogen benefit does not extend to other nutrients."
            ),
            "nitrogenBenefit":   True,
            "reduceNFertilizer": n_reduction,
        }

    if curr_is_legume and not prev_is_legume:
        return {
            "type":    "positive",
            "message": (
                f"Excellent rotation — growing {curr.title()} after {prev.title()}."
            ),
            "recommendation": (
                f"{curr.title()} will fix atmospheric nitrogen into the soil, "
                "reducing fertilizer costs for the next season. "
                "Leave crop residues to decompose and further enrich the soil. "
                "Important: do NOT apply nitrogen fertilizer (Urea, CAN, NPK) "
                f"to {curr.title()} — it suppresses nodule formation and reduces yield."
            ),
            "nitrogenBenefit":   False,
            "reduceNFertilizer": None,
        }

    good_after_prev = GOOD_ROTATIONS.get(prev, [])
    if curr in good_after_prev:
        return {
            "type":    "positive",
            "message": f"Good rotation — {curr.title()} after {prev.title()}.",
            "recommendation": (
                "This rotation breaks pest and disease cycles and maintains "
                "soil health. Apply recommended fertilizer rates as normal."
            ),
            "nitrogenBenefit":   False,
            "reduceNFertilizer": None,
        }

    return {
        "type":    "info",
        "message": (
            f"{curr.title()} can follow {prev.title()} without major concerns."
        ),
        "recommendation": (
            "Ensure proper soil preparation and use the recommended fertilizer "
            "rates. Scout for pests and diseases from week 2 onwards."
        ),
        "nitrogenBenefit":   False,
        "reduceNFertilizer": None,
    }



def get_general_rotation_tip(previous_crop: str) -> str | None:
    
    prev = (previous_crop or "").strip().lower()
    if not prev or prev in ("none", "unknown"):
        return None

    prev_is_legume = prev in LEGUMES

    
    if prev_is_legume:
        cereal_opts = _cereal_options(prev)
        reduction   = _N_REDUCTION.get(prev, "15–30 kg/ha")
        return (
            f"After {prev.title()} (a legume), plant a nitrogen-demanding cereal: "
            f"{cereal_opts}. You can reduce nitrogen fertilizer by ~{reduction}. "
            "Do NOT plant another legume — shared pathogens reduce yield for both crops."
        )

    
    good_next = GOOD_ROTATIONS.get(prev, [])
    if good_next:
        legume_suggestions = [c.title() for c in good_next if c in LEGUMES][:3]
        if legume_suggestions:
            names = ", ".join(legume_suggestions)
            return (
                f"After {prev.title()}, consider planting: {names}. "
                "Legumes restore soil nitrogen and break disease cycles, "
                "reducing fertilizer costs next season."
            )
        names = ", ".join(c.title() for c in good_next[:3])
        return f"After {prev.title()}, consider: {names} for best soil health."

    return (
        "Rotate between legumes and cereals each season. "
        "Legumes fix nitrogen; cereals use it — together they cut fertilizer costs."
    )