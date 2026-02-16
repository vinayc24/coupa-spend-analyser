def summarize_spend(data):
    total = sum(row["total_spend"] for row in data)
    top_vendor = data[0]["vendor"] if data else None

    return {
        "total_spend": total,
        "top_vendor": top_vendor,
        "breakdown": data
    }

def compute_trend(time_series):
    """
    time_series: list of dicts [{date, total_spend}]
    """

    if len(time_series) < 2:
        return {
            "trend": "insufficient_data",
            "change_percent": 0.0
        }

    start = time_series[0]["total_spend"]
    end = time_series[-1]["total_spend"]

    change_pct = ((end - start) / start) * 100 if start else 0

    trend = "increase" if change_pct > 5 else "decrease" if change_pct < -5 else "stable"

    return {
        "trend": trend,
        "change_percent": round(change_pct, 2)
    }
