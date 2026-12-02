

SOIL_LEACHING_FACTOR = {
    "sandy":    1.25,   
    "loamy":    1.00,  
    "clay":     0.90,   
    "clayey":   0.90,
    "silt":     0.95,
    "peaty":    0.85,   
    "black":    0.90,  
    "red":      1.10,   
    "neutral":  1.00,
    "acidic":   1.05,   
    "alkaline": 0.95,
}


def get_soil_factor(soil_type: str) -> float:
    """Return the leaching correction factor for the given soil type."""
    return SOIL_LEACHING_FACTOR.get(soil_type.lower().strip(), 1.00)



def get_soil_alerts(
    N: float,
    P: float,
    K: float,
    ph: float,
    annual_mm: float,
) -> list:
    
    alerts = []

   
    if ph < 5.0:
        alerts.append({
            "type":    "danger",
            
            "message": (
                f"Soil is very acidic (pH {ph:.1f}). Apply 2–3 t/ha lime immediately. "
                "No fertilizer will work properly until pH is corrected."
            ),
        })
    elif ph < 5.5:
        alerts.append({
            "type":    "danger",
            
            "message": (
                f"Soil is acidic (pH {ph:.1f}). Apply 1–2 t/ha agricultural lime "
                "4–6 weeks before planting. Use CAN instead of Urea."
            ),
        })
    elif ph < 6.0:
        alerts.append({
            "type":    "warning",
           
            "message": (
                f"Soil is slightly acidic (pH {ph:.1f}). "
                "A small lime application (0.5–1 t/ha) will improve crop response."
            ),
        })
    elif ph > 8.5:
        alerts.append({
            "type":    "danger",
            
            "message": (
                f"Soil is very alkaline (pH {ph:.1f}). "
                "Apply elemental sulphur to lower pH. "
                "Most nutrients unavailable above pH 8."
            ),
        })
    elif ph > 8.0:
        alerts.append({
            "type":    "warning",
            
            "message": (
                f"Soil is alkaline (pH {ph:.1f}). "
                "Phosphorus and micronutrients are less available. "
                "Apply sulphur or ammonium sulphate to gradually lower pH."
            ),
        })

  
    if N < 20:
        alerts.append({
            "type":    "danger",
            
            "message": (
                f"Nitrogen is very low ({N:.0f} mg/kg). "
                "Crops will turn yellow and grow slowly. "
                "Apply Urea or CAN urgently."
            ),
        })
    elif N < 40:
        alerts.append({
            "type":    "warning",
            
            "message": (
                f"Nitrogen is low ({N:.0f} mg/kg). "
                "Apply nitrogen fertilizer before planting."
            ),
        })

    
    if P < 10:
        alerts.append({
            "type":    "danger",
            
            "message": (
                f"Phosphorus is very low ({P:.0f} mg/kg). "
                "Root growth will be severely restricted. "
                "Apply DAP or MAP at planting."
            ),
        })
    elif P < 20:
        alerts.append({
            "type":    "warning",
            
            "message": (
                f"Phosphorus is low ({P:.0f} mg/kg). "
                "Apply DAP or NPK basal fertilizer at planting."
            ),
        })

   
    if K < 50:
        alerts.append({
            "type":    "danger",
            "icon":    "⚠️",
            "message": (
                f"Potassium is very low ({K:.0f} mg/kg). "
                "Crops will be weak and disease-prone. "
                "Apply MOP or SOP urgently."
            ),
        })
    elif K < 80:
        alerts.append({
            "type":    "warning",
            "icon":    "🟡",
            "message": (
                f"Potassium is low ({K:.0f} mg/kg). "
                "Apply MOP (60% K) or SOP (50% K) before planting."
            ),
        })
    elif K > 300:
        alerts.append({
            "type":    "warning",
            "icon":    "🟡",
            "message": (
                f"Potassium is very high ({K:.0f} mg/kg). "
                "Do not add more potassium — excess blocks magnesium uptake."
            ),
        })

    
    if annual_mm < 400:
        alerts.append({
            "type":    "danger",
            "icon":    "🌵",
            "message": (
                "Very low rainfall. Only grow sorghum or millet. "
                "Consider irrigation before applying any fertilizer."
            ),
        })
    elif annual_mm > 1800:
        alerts.append({
            "type":    "warning",
            "icon":    "🌊",
            "message": (
                "Very high rainfall. Split all fertilizer into small applications. "
                "Build raised beds or ridges to prevent waterlogging."
            ),
        })

    if not alerts:
        alerts.append({
            "type":    "ok",
            "icon":    "✅",
            "message": (
                "Soil nutrients are at adequate levels. "
                "Follow the recommended maintenance fertilizer plan."
            ),
        })

    return alerts



def assess_soil(
    N: float,
    P: float,
    K: float,
    ph: float,
    organic_matter: float,
    moisture: float,
) -> str:
   
    critical = []
    moderate = []

    if N < 20:
        critical.append(f"very low nitrogen ({N:.0f} mg/kg — crops will yellow)")
    elif N < 40:
        moderate.append(f"low nitrogen ({N:.0f} mg/kg)")

    if P < 10:
        critical.append(f"very low phosphorus ({P:.0f} mg/kg — roots will be weak)")
    elif P < 20:
        moderate.append(f"low phosphorus ({P:.0f} mg/kg)")

    if K < 50:
        critical.append(f"very low potassium ({K:.0f} mg/kg — disease risk)")
    elif K < 80:
        moderate.append(f"low potassium ({K:.0f} mg/kg)")

    if ph < 5.0:
        critical.append(
            f"very acidic soil (pH {ph:.1f} — correct with lime before anything else)"
        )
    elif ph < 5.5:
        critical.append(f"acidic soil (pH {ph:.1f})")
    elif ph > 8.5:
        critical.append(f"very alkaline soil (pH {ph:.1f})")
    elif ph > 8.0:
        moderate.append(f"alkaline soil (pH {ph:.1f})")

    if organic_matter < 1.0:
        critical.append(f"critically low organic matter ({organic_matter:.1f}%)")
    elif organic_matter < 2.0:
        moderate.append(f"low organic matter ({organic_matter:.1f}%)")

    if moisture < 20:
        moderate.append("very dry soil")
    elif moisture > 80:
        moderate.append("waterlogged soil")

    if not critical and not moderate:
        return (
            "Your soil is in good condition for farming. "
            "Follow the recommended maintenance fertilizer plan."
        )

    parts = []
    if critical:
        parts.append(
            f"{len(critical)} critical issue(s) needing urgent attention: "
            f"{'; '.join(critical)}"
        )
    if moderate:
        parts.append(f"{len(moderate)} moderate issue(s): {'; '.join(moderate)}")

    return (
        "Soil assessment: " + ". ".join(parts) + ". "
        "Address critical issues before planting."
    )
