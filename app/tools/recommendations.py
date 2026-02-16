def generate_recommendations(trend, anomalies, top_vendor):
    recs = []

    if trend == "increase":
        recs.append("Review recent spend increases to confirm alignment with business goals.")

    if anomalies:
        for a in anomalies:
            recs.append(
                f"Investigate unusually high spend with {a['vendor']} (z-score {a['z_score']})."
            )

    if top_vendor:
        recs.append(
            f"Assess vendor concentration risk associated with {top_vendor}."
        )

    return recs
