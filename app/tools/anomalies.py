import statistics

def detect_vendor_anomalies(spend_rows, z_threshold=2.0):
    """
    spend_rows: [{vendor, total_spend}]
    """

    amounts = [row["total_spend"] for row in spend_rows]

    if len(amounts) < 2:
        return []

    mean = statistics.mean(amounts)
    stdev = statistics.stdev(amounts)

    anomalies = []

    for row in spend_rows:
        if stdev == 0:
            z = 0
        else:
            z = (row["total_spend"] - mean) / stdev

        if abs(z) >= z_threshold:
            anomalies.append({
                "vendor": row["vendor"],
                "z_score": round(z, 2),
                "spend": row["total_spend"]
            })

    return anomalies
