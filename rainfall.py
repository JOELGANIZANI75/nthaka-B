

import math




def forecast_ewma(historical_values: list, alpha: float = 0.3) -> dict:

    if not historical_values:
        return {"predicted": 900, "confidence": 50}
    if len(historical_values) < 3:
        avg = sum(historical_values) / len(historical_values)
        return {"predicted": round(avg), "confidence": 55}

    ewma = float(historical_values[0])
    for v in historical_values[1:]:
        ewma = alpha * float(v) + (1 - alpha) * ewma

    if len(historical_values) >= 6:
        raw_last3 = sum(historical_values[-3:]) / 3
        raw_prev3 = sum(historical_values[-6:-3]) / 3
        raw_trend = raw_last3 - raw_prev3
    elif len(historical_values) >= 3:
        n   = len(historical_values)
        mid = n // 2
        raw_trend = (sum(historical_values[mid:]) / (n - mid)) - \
                    (sum(historical_values[:mid]) / mid)
    else:
        raw_trend = 0.0

    forecast = max(200, round(ewma + raw_trend * 0.3))

    mean       = sum(historical_values) / len(historical_values)
    variance   = sum((v - mean) ** 2 for v in historical_values) / len(historical_values)
    cv         = math.sqrt(variance) / mean if mean > 0 else 0
    confidence = max(50, round(100 - cv * 100))

    return {"predicted": forecast, "confidence": confidence}




def get_rainfall_band(annual_mm: float) -> str:
    """Classify annual rainfall into a named band."""
    if annual_mm < 400:  return "Very Low"
    if annual_mm < 650:  return "Low"
    if annual_mm < 950:  return "Moderate"
    if annual_mm < 1400: return "High"
    return "Very High"


def get_band_description(annual_mm: float) -> str:
    """Return a plain-language farming description of the rainfall band."""
    if annual_mm < 600:
        return (
            "Very dry area (less than 600 mm/year). "
            "Only grow drought-resistant crops like sorghum or millet. "
            "Consider irrigation."
        )
    if annual_mm < 850:
        return (
            "Dry conditions (600–850 mm/year). "
            "Use drought-tolerant crops. Apply fertilizer near the root only."
        )
    if annual_mm < 1050:
        return (
            "Average rainfall (850–1050 mm/year). "
            "Good for maize, beans and groundnuts. Standard NPK fertilizer applies."
        )
    if annual_mm < 2500:
        return (
            "Good rainfall (1050–2500 mm/year). "
            "Maize and rice do well. "
            "Split nitrogen into 2–3 applications to prevent leaching."
        )
    return (
        "Very high rainfall (above 2500 mm/year). "
        "Use raised beds or ridges to prevent waterlogging. "
        "Split ALL fertilizer applications — including basal."
    )




def get_monthly_distribution(annual_mm: float) -> list:
   
    percentages = {
        "Oct": 0.02, "Nov": 0.08, "Dec": 0.14,
        "Jan": 0.20, "Feb": 0.22, "Mar": 0.18,
        "Apr": 0.09, "May": 0.04, "Jun": 0.01,
        "Jul": 0.01, "Aug": 0.00, "Sep": 0.01,
    }
    return [
        {"month": m, "mm": round(annual_mm * f, 1)}
        for m, f in percentages.items()
    ]
