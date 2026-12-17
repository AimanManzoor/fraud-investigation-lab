"""Illustrative historical scenario in whole dataset units, with integer percentages."""


def economics(snapshot, review_cost, loss, recovery_pct, false_cost):
    values = (review_cost, loss, recovery_pct, false_cost)
    if any(type(x) is not int or x < 0 for x in values) or recovery_pct > 100:
        raise ValueError("Check costs and recovery percentage")
    results = []
    for name, counts in snapshot["policies"].items():
        reviewed, hits = counts["reviewed"], counts["hits"]
        missed = snapshot["labels"] - hits
        false = reviewed - hits
        cost = reviewed * review_cost + false * false_cost
        recovered_minor = hits * loss * recovery_pct
        net_minor = recovered_minor - cost * 100
        results.append({
            "Policy": name,
            "Net value": net_minor / 100,
            "ROI (%)": round(net_minor / cost, 2) if cost else None,
            "Reviews": reviewed,
            "Overflow": counts["alerts"] - reviewed,
            "Days over cap": counts["overflow_days"],
            "Labels reviewed": hits,
            "False reviews": false,
            "Labels missed": missed,
            "Missed exposure": missed * loss,
            "Recovered": recovered_minor / 100,
            "Total cost": cost,
        })
    return results
