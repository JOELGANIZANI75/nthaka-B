
import logging
from .fertilizer_rates import (
    LEGUME_CROPS,
    CROP_BASE_RATES,
    RAINFALL_ADJUSTMENTS,
)
from .rainfall import get_rainfall_band
from .soil    import get_soil_factor

logger = logging.getLogger("NthakaGuide.fertilizer_plan")




def _select_n_product(preferred_n: str, ph: float, band: str) -> dict:
    
    if preferred_n == "none":
        return {
            "product": None,
            "n_pct":   0,
            "reason":  "Legume — fixes atmospheric nitrogen. No N fertilizer needed.",
        }

    if preferred_n == "ammonium_sulphate":
        return {
            "product": "Ammonium Sulphate (AS)",
            "n_pct":   21,
            "s_pct":   24,
            "reason":  (
                "Crop benefits from soil acidification and sulphur supply. "
                "Ammonium sulphate (21% N + 24% S) is the correct choice. "
                "201,000 tonnes/year imported in Malawi (FAO)."
            ),
        }

    if preferred_n == "can":
        return {
            "product": "CAN (Calcium Ammonium Nitrate)",
            "n_pct":   26,
            "reason":  (
                "Crop-specific recommendation. CAN (26% N) has slower release "
                "than Urea and avoids leaf tip burn risk. "
                "155,000 tonnes/year imported in Malawi (FAO)."
            ),
        }

    if ph < 5.5:
        return {
            "product": "CAN (Calcium Ammonium Nitrate)",
            "n_pct":   26,
            "reason":  (
                f"Soil pH is {ph:.1f} — acidic. Urea further acidifies soil "
                "during hydrolysis. CAN (26% N) has a near-neutral soil reaction "
                "and is the safer choice. Correct acidity with lime first."
            ),
        }

    if ph > 7.5 and preferred_n == "urea_or_can":
        return {
            "product": "Urea (46% N) or Ammonium Sulphate (21% N + 24% S)",
            "n_pct":   46,
            "reason":  (
                f"Soil pH is {ph:.1f} — alkaline. Ammonium sulphate can help "
                "acidify soil toward neutral while supplying N and S. "
                "Urea also acceptable. Avoid CAN on alkaline soils."
            ),
        }

    if band in ("High", "Very High"):
        return {
            "product": "CAN (Calcium Ammonium Nitrate) or Urea (split)",
            "n_pct":   26,
            "reason":  (
                "High rainfall increases nitrogen volatilisation from Urea. "
                "CAN (26% N) or split Urea applications reduce this risk. "
                "Never apply all Urea at once in high-rainfall areas."
            ),
        }

    return {
        "product": "Urea (46% N)",
        "n_pct":   46,
        "reason":  "Standard choice. Most available and cost-effective N source in Malawi.",
    }




def _build_application_plan(
    npk_rate:            int,
    urea_rate:           int,
    dap_extra:           int,
    k_extra:             int,
    splits:              int,
    method:              str,
    n_product:           dict,
    crop:                str,
    fertilizer_strategy: str = "standard",
    gypsum_kg_ha:        int = 0,
) -> list:
    
    plan      = []
    crop_lower = crop.lower().strip()
    is_legume  = fertilizer_strategy == "legume"

    # ── LEGUME OPENING NOTE ───────────────────────────────────────────────
    if is_legume:
        plan.append({
            "timing":   "Before planting — important note",
            "action":   (
                f"{crop.title()} is a nitrogen-fixing legume. "
                "Do NOT apply NPK fertilizer or Urea. "
                "Apply phosphorus and potassium sources only."
            ),
            "note": (
                "Legumes host rhizobium bacteria in root nodules that fix "
                "atmospheric nitrogen directly. Applying nitrogen fertilizer "
                "suppresses nodulation, causes excessive leaf growth, and "
                "reduces pod/seed yield."
            ),
            "products": [],
        })

    
    
    if npk_rate > 0 and not is_legume:
        if method == "micro-dosing":
            plan.append({
                "timing":   "At planting",
                "action":   (
                    f"Apply {npk_rate} kg/ha NPK 23:21:0 — place 1–2 g per "
                    "planting hole near the seed, not broadcast."
                ),
                "note": (
                    "Micro-dosing conserves fertilizer in dry conditions. "
                    "A small precise dose at the root is more effective than "
                    "a large broadcast application on dry soil."
                ),
                "products": [f"NPK 23:21:0 — {npk_rate} kg/ha"],
            })
        elif method == "slow-release" and npk_rate > 100:
            half = npk_rate // 2
            plan.append({
                "timing":   "At planting",
                "action":   (
                    f"Apply {half} kg/ha NPK 23:21:0 basal (half rate — "
                    "split due to very high rainfall)."
                ),
                "note": (
                    "Split basal prevents phosphorus run-off in very high rainfall. "
                    "Apply second half at 3 weeks."
                ),
                "products": [f"NPK 23:21:0 — {half} kg/ha"],
            })
            plan.append({
                "timing":   "3 weeks after planting",
                "action":   f"Apply remaining {npk_rate - half} kg/ha NPK 23:21:0.",
                "note":     "Second half of basal application.",
                "products": [f"NPK 23:21:0 — {npk_rate - half} kg/ha"],
            })
        else:
            plan.append({
                "timing":   "At planting",
                "action":   f"Apply {npk_rate} kg/ha NPK 23:21:0 basal fertilizer.",
                "note":     "Place in planting row or hole, 5 cm from seed, covered with soil.",
                "products": [f"NPK 23:21:0 — {npk_rate} kg/ha"],
            })

    
    if dap_extra > 0:
        if is_legume:
            plan.append({
                "timing": "At planting — phosphorus application",
                "action": f"Apply {dap_extra} kg/ha DAP (18:46:0) for phosphorus.",
                "note": (
                    "DAP is the correct basal fertilizer for legumes — it provides "
                    "phosphorus for nodule formation and root development without "
                    "excess nitrogen. Place 5 cm from seed in the planting row."
                ),
                "products": [f"DAP 18:46:0 — {dap_extra} kg/ha"],
            })
        else:
            plan.append({
                "timing": "At planting (with basal)",
                "action": f"Apply additional {dap_extra} kg/ha DAP (18:46:0) for phosphorus.",
                "note":   "Supplemental phosphorus for root establishment.",
                "products": [f"DAP 18:46:0 — {dap_extra} kg/ha"],
            })

    
    if k_extra > 0:
        _chloride_sensitive = {
            "sweet potato", "sweetpotato", "potato", "tobacco", "tomato",
        }
        k_product    = (
            "SOP (Potassium Sulphate)"
            if crop_lower in _chloride_sensitive
            else "MOP (Muriate of Potash) or SOP"
        )
        timing_label = (
            "At planting — potassium application"
            if is_legume
            else "At planting (with basal)"
        )
        plan.append({
            "timing":   timing_label,
            "action":   f"Apply {k_extra} kg/ha {k_product} for potassium.",
            "note": (
                f"{crop.title()} has high potassium demand. "
                "SOP (50% K) preferred over MOP (60% K) for quality-sensitive crops."
            ),
            "products": [f"{k_product} — {k_extra} kg/ha"],
        })

    
    if gypsum_kg_ha > 0:
        plan.append({
            "timing": "At early flowering (pegging stage)",
            "action": f"Apply {gypsum_kg_ha} kg/ha gypsum (calcium sulphate) by broadcast.",
            "note": (
                "Gypsum provides calcium for pod/seed fill. Prevents empty pod disorder. "
                "Apply at early flowering when pods begin developing underground. "
                "Gypsum does NOT affect soil pH and is safe for legumes."
            ),
            "products": [f"Gypsum (calcium sulphate) — {gypsum_kg_ha} kg/ha"],
        })

   
    if is_legume:
        plan.append({
            "timing":   "Throughout the season — nitrogen note",
            "action":   "Do NOT apply any nitrogen fertilizer (Urea, CAN, or NPK) at any stage.",
            "note": (
                "This crop fixes all nitrogen it needs from the atmosphere. "
                "Adding nitrogen suppresses nodulation, increases costs, and reduces yield. "
                "Healthy nodules are pink/red inside when cut open."
            ),
            "products": [],
        })
        return plan   

    if urea_rate > 0 and n_product.get("product"):
        n_prod    = n_product["product"]
        per_split = round(urea_rate / splits)

        if method == "micro-dosing":
            plan.append({
                "timing": "4–5 weeks after planting",
                "action": (
                    f"Apply {urea_rate} kg/ha {n_prod} — "
                    "only if rain has fallen within the past 3 days."
                ),
                "note": (
                    "Never apply nitrogen to dry soil — it volatilises and is wasted. "
                    "Wait for rain, then apply within 24 hours."
                ),
                "products": [f"{n_prod} — {urea_rate} kg/ha"],
            })
        else:
            
            timing_map = {
                "maize":    ["4–6 weeks (knee-high stage)",
                             "8–10 weeks (tasseling stage)", "11–12 weeks"],
                "tobacco":  ["3–4 weeks after transplanting", "6–7 weeks", "9–10 weeks"],
                "sugarcane":["4 weeks after planting", "3 months", "6 months"],
                "rice":     ["Tillering stage (3–4 weeks)",
                             "Panicle initiation (7–8 weeks)", "10 weeks"],
                "cotton":   ["4 weeks", "First squaring (7 weeks)", "First flower (10 weeks)"],
                "onion":    ["2–3 weeks after transplanting", "5–6 weeks", "8 weeks"],
                "cabbage":  ["2–3 weeks after transplanting", "5–6 weeks", "8 weeks"],
                "tomato":   ["2 weeks after transplanting",
                             "First flower (5 weeks)", "Fruit set (8 weeks)"],
                "banana":   ["1 month after planting", "3 months", "6 months"],
            }
            timings = timing_map.get(
                crop_lower,
                [f"{4 + i * 3} weeks after planting" for i in range(splits)],
            )
            for i in range(splits):
                label = timings[i] if i < len(timings) else f"{4 + i * 3} weeks"
                plan.append({
                    "timing": f"Top-dressing {i + 1} — {label}",
                    "action": f"Apply {per_split} kg/ha {n_prod}.",
                    "note": (
                        "Apply after rainfall when soil is moist. "
                        "Do not apply if dry weather is forecast for the next 5 days."
                    ),
                    "products": [f"{n_prod} — {per_split} kg/ha"],
                })

    return plan




def _build_warnings(
    annual_mm: float,
    band:      str,
    crop:      str,
    ph:        float,
    soil_type: str,
) -> list:
    """Return a list of agronomic warning strings for the given conditions."""
    warnings = []

    if annual_mm < 400:
        warnings += [
            "Very low rainfall — irrigation strongly recommended before applying any fertilizer.",
            "Do not broadcast fertilizer on dry soil — use micro-dosing only (place near root).",
        ]
    if annual_mm > 1400:
        warnings += [
            "High rainfall causes nitrogen leaching. Never apply full Urea dose at once.",
            "Watch for fungal diseases — wet conditions spread disease quickly.",
            "Make ridges or raised beds before planting to prevent waterlogging.",
        ]
    if band in ("High", "Very High") and crop in ("maize", "wheat", "sorghum", "rice"):
        warnings.append(
            "Split all Urea/CAN into at least 3 applications — a single large dose "
            "will wash away before the crop can absorb it."
        )
    if annual_mm < 600 and crop in ("rice", "sugarcane", "banana", "tea"):
        warnings.append(
            f"Warning: {crop.title()} normally requires more rainfall than forecast. "
            "Consider switching to a drought-tolerant crop or installing irrigation."
        )
    if ph < 5.0:
        warnings.append(
            f"Soil pH is very low ({ph:.1f}). Apply 2–3 t/ha agricultural lime "
            "4–6 weeks BEFORE any fertilizer. Fertilizer is ineffective on very acidic soil."
        )
    elif ph < 5.5:
        warnings.append(
            f"Soil pH is acidic ({ph:.1f}). Apply 1–2 t/ha lime before planting. "
            "Use CAN instead of Urea to avoid further acidification."
        )
    if soil_type.lower() == "sandy" and band in ("High", "Very High"):
        warnings.append(
            "Sandy soil in high-rainfall area — very high leaching risk. "
            "Use more frequent, smaller fertilizer applications. "
            "Adding compost will significantly improve nutrient retention."
        )
    if crop == "tobacco" and ph > 6.5:
        warnings.append(
            "Tobacco on alkaline soil (pH > 6.5) risks manganese and iron deficiency. "
            "Consider acidification with ammonium sulphate."
        )
    if crop in ("tea", "coffee") and ph > 6.0:
        warnings.append(
            f"{crop.title()} prefers acidic soil (pH 4.5–5.5). "
            "Current pH is too high — apply ammonium sulphate to gradually lower pH."
        )
    return warnings




def _get_organic_advice(band: str, soil_type: str) -> str:
    """Return organic matter/compost advice tailored to rainfall band and soil type."""
    base_rate = "5–10 t/ha"
    timing    = "2–4 weeks before planting"

    if band == "Very Low":
        return (
            f"Apply {base_rate} compost or well-rotted manure {timing}. "
            "Organic matter is critical in dry areas — it holds up to 20x its weight "
            "in water and dramatically reduces fertilizer need."
        )
    if band in ("High", "Very High"):
        if soil_type.lower() == "sandy":
            return (
                f"Apply 10 t/ha compost {timing}. Sandy soil in high rainfall loses "
                "nutrients very fast — compost binds nutrients and slows leaching. "
                "This is the single most important improvement you can make."
            )
        return (
            f"Apply {base_rate} compost {timing}. "
            "Organic matter improves soil structure and binds nutrients that "
            "would otherwise wash away in heavy rain."
        )
    return (
        f"Apply {base_rate} compost or manure {timing}. "
        "Organic matter improves water retention and reduces chemical fertilizer "
        "requirement by 15–25%. Incorporate crop residues after harvest."
    )




def _score_confidence(
    crop:      str,
    ph:        float,
    soil_type: str,
    annual_mm: float,
    band:      str,
) -> dict:
    
    score  = 100
    issues = []

    if crop not in CROP_BASE_RATES:
        score  -= 20
        issues.append(f"'{crop}' not in crop database — using generic rates")

    if ph < 5.0 or ph > 8.5:
        score  -= 15
        issues.append(f"Extreme soil pH ({ph:.1f}) — soil correction needed first")
    elif ph < 5.5 or ph > 7.5:
        score  -= 8
        issues.append(f"pH ({ph:.1f}) outside ideal range — recommendations adjusted")

    from .soil import SOIL_LEACHING_FACTOR
    if soil_type.lower() not in SOIL_LEACHING_FACTOR:
        score  -= 10
        issues.append(f"Soil type '{soil_type}' not recognised — using default factor")

    if band in ("Very Low", "Very High"):
        score  -= 10
        issues.append(f"{band} rainfall — edge condition, needs field validation")

    score = max(30, min(100, score))
    label = (
        "High confidence"                   if score >= 85 else
        "Good confidence"                   if score >= 70 else
        "Moderate confidence"               if score >= 55 else
        "Low confidence — review carefully"
    )
    return {
        "score":   score,
        "label":   label,
        "issues":  issues,
        "message": (
            f"{label} ({score}/100). " +
            (" ".join(issues) if issues else
             "All inputs are within well-tested ranges for Malawi conditions.")
        ),
    }




def adjust_for_rainfall(
    annual_mm: float,
    crop:      str,
    ph:        float = 6.5,
    soil_type: str   = "loamy",
) -> dict:
    
    crop_key = crop.lower().strip()
    band     = get_rainfall_band(annual_mm)
    adj      = RAINFALL_ADJUSTMENTS[band]
    rates    = CROP_BASE_RATES.get(crop_key, CROP_BASE_RATES["_default"])
    sf       = get_soil_factor(soil_type)

    if crop_key not in CROP_BASE_RATES:
        logger.warning(
            "adjust_for_rainfall: '%s' not in CROP_BASE_RATES — using default. "
            "Add crop for precision.",
            crop_key,
        )

    fertilizer_strategy = rates.get("fertilizer_strategy", "standard")
    gypsum_kg_ha        = rates.get("gypsum_kg_ha", 0)

    # Compute rates
    npk_rate  = round(rates["basal_npk"] * adj["npk"]  * sf)
    urea_rate = round(rates["urea"]      * adj["urea"] * sf)
    k_extra   = round(rates.get("k_extra", 0) * adj["k"] * sf)
    dap_extra = rates.get("dap_extra", 0)

    # Layer 1 safety: force to 0 for legumes regardless of rounding
    if fertilizer_strategy == "legume":
        npk_rate  = 0
        urea_rate = 0

    n_product = _select_n_product(
        rates.get("preferred_n", "urea_or_can"), ph, band
    )

    plan = _build_application_plan(
        npk_rate, urea_rate, dap_extra, k_extra,
        adj["split"], adj["method"], n_product, crop,
        fertilizer_strategy=fertilizer_strategy,
        gypsum_kg_ha=gypsum_kg_ha,
    )

    warnings       = _build_warnings(annual_mm, band, crop_key, ph, soil_type)
    organic_advice = _get_organic_advice(band, soil_type)
    confidence     = _score_confidence(crop_key, ph, soil_type, annual_mm, band)

    return {
        "rainfallBand":      band,
        "rainfallMm":        round(annual_mm),
        "basalNpkKgHa":      npk_rate,
        "ureaKgHa":          urea_rate,
        "dapExtraKgHa":      dap_extra,
        "kExtraKgHa":        k_extra,
        "applicationMethod": adj["method"],
        "splits":            adj["split"],
        "nProductChoice":    n_product,
        "cropNote":          rates.get("note", ""),
        "soilFactor":        round(sf, 2),
        "plan":              plan,
        "warnings":          warnings,
        "organicAdvice":     organic_advice,
        "confidence":        confidence,
    }
