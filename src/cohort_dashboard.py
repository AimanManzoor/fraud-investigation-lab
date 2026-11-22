"""Descriptive cohort analytics; labels are not predictions or fraud verdicts."""
import json


def cohort_data(result):
    total = result["total"]
    return {
        "total_records": total,
        "fraud_labeled_share": result["fraud_labels"] / total if total else None,
        "legacy_flagged_share": result["legacy_flags"] / total if total else None,
        "by_type": [
            {
                **group,
                "fraud_labeled_percent": 100 * group["fraud_labels"] / group["records"],
                "legacy_flagged_percent": 100 * group["legacy_flags"] / group["records"],
            }
            for group in result["groups"]
        ],
        "timeline": result.get("timeline", []),
    }


def render_cohort_dashboard(result, *, source_kind):
    import streamlit as st

    data = cohort_data(result)
    st.subheader("Filtered cohort dashboard")
    st.caption(
        "Descriptive label analysis across ALL matching records. "
        "This is not a risk score, fraud verdict, or held-out rule evaluation."
    )
    a, b = st.columns(2)
    for column, label, key in [
        (a, "Fraud-labeled share of cohort", "fraud_labeled_share"),
        (b, "Legacy-flagged share of cohort", "legacy_flagged_share"),
    ]:
        value = data[key]
        column.metric(label, "N/A" if value is None else f"{value:.2%}")

    left, right = st.columns(2)
    with left:
        st.markdown("**Activity over simulation time**")
        measures = {
            "Transaction volume": "records",
            "Fraud-labeled records": "fraud_labels",
            "Legacy-flagged records": "legacy_flags",
        }
        choice = st.radio(
            "Timeline measure", list(measures), horizontal=True, key="cohort_trend_measure"
        )
        if data["timeline"]:
            chart = st.bar_chart if len(data["timeline"]) == 1 else st.line_chart
            chart(data["timeline"], x="step_start", y=measures[choice])
        st.caption(
            "Up to 24 equal-width simulation-step buckets; x is bucket start. "
            "Zero-count gaps are included. Bucket boundaries adapt to the cohort; "
            "steps are simulation hours, not calendar dates."
        )
    with right:
        st.markdown("**Fraud-labeled share within transaction type (%)**")
        st.bar_chart(data["by_type"], x="transaction_type", y="fraud_labeled_percent")
        st.caption(
            "Denominator: matching records of that type. Label filters change this "
            "share; selecting label 1 makes every nonempty type 100%."
        )

    with st.expander("Cohort counts and time-bucket details"):
        st.dataframe(data["by_type"], hide_index=True)
        st.dataframe(data["timeline"], hide_index=True)

    summary = {
        "source_kind": source_kind,
        "scope": "All matches of the last submitted explorer filters; not the 200-row table",
        "synthetic_data": True,
        "notice": (
            "Curated demo is enriched and nonrepresentative. Do not infer population rates."
            if source_kind == "demo" else
            "Descriptive synthetic data; labels are not real-world fraud determinations."
        ),
        **data,
    }
    st.download_button(
        "Download cohort summary (JSON)", json.dumps(summary, indent=2, allow_nan=False),
        file_name=f"cohort_summary_{source_kind}.json", mime="application/json",
        key="download_cohort_summary",
    )
