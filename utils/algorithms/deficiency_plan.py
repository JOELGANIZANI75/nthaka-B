
from .fertilizer_rates import LEGUME_CROPS




def generate_fertilizer_plan(
    N:              float,
    P:              float,
    K:              float,
    ph:             float,
    organic_matter: float,
    rainfall_cat:   str,
    soil_type:      str = "loamy",
    crop:           str = "",
) -> list:
    
    plans    = []
    crop_key = crop.lower().strip()
    is_legume = crop_key in LEGUME_CROPS

    
    adj_note = {
        "High":     "Split application recommended — high rainfall will leach nutrients.",
        "Very High":"Split into small frequent doses — very high leaching risk.",
        "Low":      "Apply near root zone, not broadcast — dry conditions reduce uptake.",
        "Very Low": "Micro-dose only — place fertilizer in planting hole.",
    }.get(rainfall_cat, "")

    
    if is_legume:
        plans.append({
            "type":            "No nitrogen fertilizer",
            "alternative":     "Rhizobium inoculant (biological nitrogen fixation)",
            "applicationRate": "0 kg/ha",
            "timing":          "Not applicable",
            "notes": (
                f"{crop.title()} is a nitrogen-fixing legume. "
                "Do NOT apply Urea, CAN, or any NPK fertilizer. "
                "The crop obtains all its nitrogen through rhizobium bacteria "
                "in root nodules. Applying nitrogen suppresses nodule formation, "
                "causes excessive leaf growth, and reduces pod/seed yield. "
                "If nodulation is poor, treat seed with Rhizobium inoculant "
                "before planting — far more effective than N fertilizer."
            ),
            "confidence": "High — agronomic rule, not data-driven",
        })
    else:
        
        if N < 20:
            rate   = round((60 - N) * 2.2)
            n_prod = "CAN (26% N)" if ph < 5.5 else "Urea (46% N)"
            alt    = "Urea (46% N)" if ph < 5.5 else "CAN (26% N)"
            plans.append({
                "type":            n_prod,
                "alternative":     f"{alt} is equally effective",
                "applicationRate": f"{rate} kg/ha",
                "timing":          "Basal at planting + top-dress at 4–6 weeks",
                "notes": (
                    f"Severe nitrogen deficiency (N = {N:.0f} mg/kg, target ≥ 60). "
                    "Crops will yellow and stunt without correction. "
                    + (f"Using {n_prod} because soil pH is {ph:.1f} — acidic. "
                       if ph < 5.5 else "")
                    + adj_note
                ),
                "confidence": "High — severe deficiency, clear corrective action needed",
            })
        
        elif N < 40:
            rate   = round((60 - N) * 1.8)
            n_prod = "CAN (26% N)" if ph < 5.5 else "Urea (46% N)"
            plans.append({
                "type":            n_prod,
                "alternative":     "Ammonium sulphate (21% N + 24% S) if sulphur also needed",
                "applicationRate": f"{rate} kg/ha",
                "timing":          "Basal at planting + top-dress at 4–6 weeks",
                "notes": (
                    f"Moderate nitrogen deficiency (N = {N:.0f} mg/kg, target ≥ 60). "
                    + adj_note
                ),
                "confidence": "High",
            })

    
    if P < 10:
        rate = round((30 - P) * 2.5)
        if is_legume:
            plans.append({
                "type":            "SSP (Single Superphosphate, 9% P + 11% S)",
                "alternative":     "TSP (Triple Superphosphate, 46% P) — higher concentration, no N",
                "applicationRate": f"{rate} kg/ha",
                "timing":          "Basal at planting only",
                "notes": (
                    f"Severe phosphorus deficiency (P = {P:.0f} mg/kg, target ≥ 30). "
                    f"Using SSP for {crop.title()} — provides phosphorus and sulphur "
                    "without nitrogen. DAP contains 18% N which may suppress nodulation. "
                    + adj_note
                ),
                "confidence": "High",
            })
        else:
            p_prod = "MAP (52% P, 11% N)" if N >= 40 else "DAP (46% P, 18% N)"
            p_alt  = "DAP (46% P, 18% N)" if p_prod.startswith("MAP") else "MAP (52% P, 11% N)"
            plans.append({
                "type":            p_prod,
                "alternative":     p_alt,
                "applicationRate": f"{rate} kg/ha",
                "timing":          "Basal at planting only",
                "notes": (
                    f"Severe phosphorus deficiency (P = {P:.0f} mg/kg, target ≥ 30). "
                    "Root growth will be poor without correction. "
                    + (f"Using MAP — N is adequate so avoids over-applying N. "
                       if N >= 40 else
                       f"Using DAP — provides both P and N correction together. ")
                    + adj_note
                ),
                "confidence": "High",
            })

    elif P < 20:
        rate = round((30 - P) * 2.0)
        if is_legume:
            plans.append({
                "type":            "SSP (Single Superphosphate, 9% P + 11% S)",
                "alternative":     "TSP (Triple Superphosphate, 46% P)",
                "applicationRate": f"{rate} kg/ha",
                "timing":          "Basal at planting",
                "notes": (
                    f"Moderate phosphorus deficiency (P = {P:.0f} mg/kg, target ≥ 30). "
                    f"SSP recommended for {crop.title()} — no nitrogen content, safe for legumes. "
                    "Also provides sulphur. "
                    + adj_note
                ),
                "confidence": "High",
            })
        else:
            plans.append({
                "type":            "DAP (46% P, 18% N)",
                "alternative":     "MAP (52% P, 11% N) if N is already adequate",
                "applicationRate": f"{rate} kg/ha",
                "timing":          "Basal at planting",
                "notes": (
                    f"Moderate phosphorus deficiency (P = {P:.0f} mg/kg, target ≥ 30). "
                    + adj_note
                ),
                "confidence": "High",
            })

    
    _chloride_sensitive = {
        "tobacco", "potato", "sweet potato", "sweetpotato", "tomato",
    }

    if K < 50:
        rate   = round((80 - K) * 1.8)
        k_prod = (
            "SOP (Potassium Sulphate, 50% K)"
            if crop_key in _chloride_sensitive
            else "MOP (Muriate of Potash, 60% K)"
        )
        plans.append({
            "type":            k_prod,
            "alternative":     "SOP preferred for quality-sensitive crops (tobacco, potato, tomato)",
            "applicationRate": f"{rate} kg/ha",
            "timing":          "Basal at planting",
            "notes": (
                f"Severe potassium deficiency (K = {K:.0f} mg/kg, target ≥ 80). "
                "Crops will be weak and disease-prone. "
                + (f"Using SOP for {crop.title()} — chloride from MOP reduces quality. "
                   if k_prod.startswith("SOP") else "")
                + adj_note
            ),
            "confidence": "High",
        })

    elif K < 80:
        rate = round((80 - K) * 1.4)
        plans.append({
            "type":            "MOP (Muriate of Potash, 60% K)",
            "alternative":     "SOP (Potassium Sulphate) for tobacco or potato",
            "applicationRate": f"{rate} kg/ha",
            "timing":          "Basal at planting",
            "notes": (
                f"Moderate potassium deficiency (K = {K:.0f} mg/kg, target ≥ 80). "
                + adj_note
            ),
            "confidence": "High",
        })

    elif K > 300:
        plans.append({
            "type":            "No potassium fertilizer",
            "alternative":     "None needed",
            "applicationRate": "0 kg/ha",
            "timing":          "—",
            "notes": (
                f"Potassium is very high (K = {K:.0f} mg/kg). "
                "Do not add more — excess K blocks magnesium and calcium uptake."
            ),
            "confidence": "High",
        })

    if crop_key == "groundnuts":
        plans.append({
            "type":            "Gypsum (calcium sulphate)",
            "alternative":     "Dolomitic lime if soil pH also needs correcting",
            "applicationRate": "200 kg/ha",
            "timing":          "At early flowering (pegging stage) — broadcast",
            "notes": (
                "Calcium is essential for groundnut pod fill. "
                "Deficiency causes empty pod disorder — pods form but contain no seeds. "
                "Apply 200 kg/ha gypsum at early flowering (pegging stage). "
                "Broadcast evenly over the canopy — calcium must reach soil under the flowers. "
                "Gypsum does not affect soil pH and is safe for legumes. "
                "Also provides sulphur (17% S) which benefits protein content."
            ),
            "confidence": "High — standard Malawi groundnut production recommendation",
        })

    # ── MAINTENANCE DOSE ──────────────────────────────────────────────────
    # Skipped for legumes: NPK contains nitrogen which harms them.
    if N >= 60 and P >= 30 and K >= 80:
        if not is_legume:
            plans.append({
                "type":            "NPK 23:21:0 (Maintenance dose)",
                "alternative":     "NPK 17:17:17 if potassium also needed",
                "applicationRate": "100 kg/ha",
                "timing":          "Basal at planting",
                "notes": (
                    "Soil nutrients are at adequate levels. "
                    "Maintenance dose sustains productivity without over-fertilising. "
                    "Monitor crop response and adjust next season."
                ),
                "confidence": "High",
            })
        else:
            plans.append({
                "type":            "No maintenance fertilizer needed",
                "alternative":     "Rhizobium inoculant if nodulation is poor",
                "applicationRate": "0 kg/ha",
                "timing":          "Not applicable",
                "notes": (
                    f"Soil nutrients are adequate and {crop.title()} fixes its own nitrogen. "
                    "No fertilizer required — the crop will perform well with good nodulation "
                    "and available soil P and K. "
                    "Use inoculant if the crop has not been grown in this field in the last 3 years."
                ),
                "confidence": "High",
            })

   
    if organic_matter < 1.0:
        plans.append({
            "type":            "Compost or well-rotted manure",
            "alternative":     "Crop residue incorporation",
            "applicationRate": "10 t/ha",
            "timing":          "2–4 weeks before planting",
            "notes": (
                f"Organic matter is critically low ({organic_matter:.1f}%). "
                "Soil will have poor water retention and low microbial activity. "
                "10 t/ha compost is the single most impactful action you can take."
            ),
            "confidence": "High",
        })
    elif organic_matter < 2.0:
        plans.append({
            "type":            "Compost or manure",
            "alternative":     "Green manure crop (e.g. Tithonia)",
            "applicationRate": "5 t/ha",
            "timing":          "2–4 weeks before planting",
            "notes": (
                f"Organic matter is low ({organic_matter:.1f}%). "
                "Regular compost will improve soil health over 2–3 seasons."
            ),
            "confidence": "High",
        })

    
    if ph < 5.5:
        lime_rate = min(round((6.0 - ph) * 2000), 4000)   # cap at 4 t/ha
        plans.append({
            "type":            "Agricultural Lime (calcium carbonate)",
            "alternative":     "Dolomitic lime if magnesium is also low",
            "applicationRate": f"{lime_rate} kg/ha",
            "timing":          "4–6 weeks BEFORE any other fertilizer",
            "notes": (
                f"Soil pH is {ph:.1f} — too acidic for most crops. "
                "Apply lime FIRST and wait 4–6 weeks before planting or fertilizing. "
                "Fertilizer applied to uncorrected acidic soil is largely wasted."
            ),
            "confidence": "High",
        })
    elif ph > 8.0:
        plans.append({
            "type":            "Sulphur (elemental) or Ammonium Sulphate",
            "alternative":     "Organic matter incorporation (acidifies slowly)",
            "applicationRate": "200–500 kg/ha sulphur",
            "timing":          "4–6 weeks before planting",
            "notes": (
                f"Soil pH is {ph:.1f} — alkaline. "
                "Phosphorus, iron, and manganese become unavailable above pH 8. "
                "Elemental sulphur or ammonium sulphate will gradually lower pH."
            ),
            "confidence": "Moderate — degree of alkalinity correction varies by soil",
        })

    return plans
