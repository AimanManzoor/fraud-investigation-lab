"""Local transaction exploration; no prediction or review writes."""
import sqlite3
import json
from pathlib import Path

import streamlit as st

from src.fraud_economics import economics
from src.investigation_priority import replay
from src.review_challenge import render_challenge
from src.explorer import TYPES, explore
from src.cohort_dashboard import render_cohort_dashboard
from src.demo import NOTICE, explore_demo
from src.alert_evaluation import evaluate_source
from src.candidate_rule import DEFAULT_THRESHOLD, compare_source

DEFAULT_DATABASE = Path(__file__).resolve().parent / "data/fraud_typed.db"


def render_simulator(database, source_kind, source_key, threshold):
    st.caption("End-of-day simulation across the entire source using the candidate threshold above. "
               "Every 24 steps, review the largest alerts first. Excess alerts expire. "
               "Labels score outcomes only. All costs are hypothetical dataset units.")
    cap, review, loss, recovery, extra = st.columns(5)
    capacity = cap.number_input("Reviews per day", 0, 10000000, 100, key="daily_capacity")
    review_cost = review.number_input("Cost per review", 0, 1000000, 15)
    average_loss = loss.number_input("Loss per fraud", 0, 100000000, 2000)
    rate = recovery.slider("Recovery (%)", 0, 100, 70, key="recovery_pct")
    false_cost = extra.number_input("Extra false review cost", 0, 1000000, 25)
    key = (source_key, threshold, capacity)
    if st.button("Simulate review queues", key="simulate"):
        st.session_state.pop("queue_snapshot", None)
        try:
            snapshot = replay(database, source_kind, threshold, capacity)
        except (OSError, sqlite3.Error, ValueError):
            st.error("Simulation unavailable. Check the source, transaction fields and candidate threshold.")
            return
        st.session_state.queue_snapshot = (key, snapshot)
    stored = st.session_state.get("queue_snapshot")
    if not stored or stored[0] != key:
        st.caption("Run again after changing capacity, threshold or source. Cost changes update instantly.")
        return
    snapshot = stored[1]
    results = economics(snapshot, review_cost, average_loss, rate, false_cost)
    st.write(f"{snapshot['records']:,} transactions · {snapshot['labels']:,} synthetic fraud labels · "
             f"TRANSFER threshold {threshold} · {capacity:,} slots per day")
    for column, row in zip(st.columns(3), results):
        delta = row["Net value"] - results[0]["Net value"]
        column.metric(row["Policy"] + " net value", f"{row['Net value']:,.2f}",
                      None if row is results[0] else f"{delta:+,.2f} vs legacy")
    st.dataframe(results, hide_index=True)
    st.caption("Replace uses the candidate alone. Combine takes either rule once. "
               "Net value = simulated recovery − review costs − extra false review costs. "
               "ROI divides net value by total cost and is blank at zero cost. "
               "Missed exposure covers unreviewed labels. These figures are illustrative.")
    report = dict(snapshot, review_cost=review_cost, loss_per_fraud=average_loss,
                  recovery_pct=rate, extra_false_cost=false_cost, results=results,
                  policy="Synthetic 24-step batches, largest amount first, then step and ID, no carryover")
    st.download_button("Download simulated impact", json.dumps(report, indent=2),
                       file_name="simulated_review_impact.json", mime="application/json")


def main(database=None):
    st.set_page_config(page_title="Fraud Investigation Lab", layout="wide")
    st.title("Fraud Investigation Lab")
    st.caption("Transaction explorer · synthetic PaySim data")

    query = explore
    if database is None:
        mode = st.radio(
            "Data source",
            ("Demo sample", "Full local database"),
            index=1 if DEFAULT_DATABASE.is_file() else 0,
        )
        if mode == "Demo sample":
            database = DEFAULT_DATABASE.parents[1] / "demo/transactions.json"
            query = explore_demo
            st.warning(NOTICE)
        else:
            database = DEFAULT_DATABASE
            st.caption("Full local database selected; the demo sample is not used.")

    database = Path(database)
    source_key = (
        str(database.resolve()),
        database.stat().st_mtime_ns if database.is_file() else None,
    )
    if st.session_state.get("explorer_source") != source_key:
        st.session_state.pop("explorer_result", None)
        st.session_state.pop("legacy_evaluation", None)
        st.session_state.pop("candidate_comparison", None)
        for key in ("exercise", "first_pick", "locked_forecast", "review_result"):
            st.session_state.pop(key, None)
        st.session_state.pop("queue_snapshot", None)
        st.session_state["explorer_source"] = source_key


    st.info(
        "Dataset fraud labels and legacy rule flags are separate historical fields. "
        "Experimental rules create review alerts, not fraud verdicts or trained risk scores."
    )
    st.caption(
        "Amounts use dataset units, with exact scale-100 storage. "
        "Time steps are simulation hours, not calendar dates."
    )

    with st.form("filters"):
        left, right = st.columns(2)

        with left:
            kind = st.selectbox("Transaction type", ("All",) + TYPES)
            step_min = st.number_input(
                "Minimum time step", min_value=1, value=1, step=1
            )
            maximum_step = st.text_input("Maximum time step (optional)")
            minimum_amount = st.text_input("Minimum amount", value="0")

        with right:
            maximum_amount = st.text_input("Maximum amount (optional)")
            fraud = st.selectbox("Dataset fraud label", ("All", "0", "1"))
            legacy = st.selectbox("Legacy rule flag", ("All", "0", "1"))
            account_id = st.text_input(
                "Account ID (optional)", max_chars=128,
                help="Exact, case-sensitive ID; matches sender or recipient.",
            )

        submitted = st.form_submit_button("Apply filters")

    with st.expander("Evaluate the recorded legacy alert flag", expanded=False):
        st.caption('Compare legacy_flag with the synthetic is_fraud label across the ENTIRE selected source. Transaction filters, account search, and the 200-row display limit do not apply.')
        st.caption('This measures an existing recorded flag; it does not train a model, produce new alerts, or establish causation.')
        if st.button('Evaluate selected source', key='evaluate_legacy'):
            st.session_state.pop('legacy_evaluation', None)
            try:
                st.session_state['legacy_evaluation'] = evaluate_source(
                    database, source_kind='demo' if query is explore_demo else 'full')
            except (ValueError, FileNotFoundError, sqlite3.Error):
                st.error('Evaluation unavailable. Check the selected source and its binary label/flag fields.')
        evaluation = st.session_state.get('legacy_evaluation')
        if evaluation is not None:
            st.warning(evaluation['notice'])
            st.caption(f"Evaluated {evaluation['total_records']:,} records from {evaluation['source_kind']} source. Undefined rates display N/A; JSON uses null.")
            columns = st.columns(4)
            for column, (name, value) in zip(columns, evaluation['metrics'].items()):
                column.metric(name.replace('_', ' ').title(), 'N/A' if value is None else f'{value:.2%}')
            st.dataframe([
                {'Dataset label': 'Fraud = 1', 'Flag = 1 (alert)': evaluation['confusion_counts']['true_positives'],
                 'Flag = 0 (no alert)': evaluation['confusion_counts']['false_negatives']},
                {'Dataset label': 'Fraud = 0', 'Flag = 1 (alert)': evaluation['confusion_counts']['false_positives'],
                 'Flag = 0 (no alert)': evaluation['confusion_counts']['true_negatives']},
            ], hide_index=True)
            st.download_button('Download legacy-flag evaluation', json.dumps(evaluation, indent=2),
                               file_name=f"legacy_evaluation_{evaluation['source_kind']}.json", mime='application/json')

    with st.expander('Compare an experimental alert rule', expanded=False):
        st.caption('Candidate: TRANSFER with amount at or above your threshold. Amounts use dataset units, not an assumed currency. The default 200,000.00 is a manual experimental choice, not a tuned operating threshold.')
        rule_threshold = st.text_input('Candidate amount threshold', value=DEFAULT_THRESHOLD, key='rule_threshold')
        comparison_key = (source_key, rule_threshold)
        st.caption('Both methods are evaluated on the entire selected source in one read-only snapshot. Explorer filters and the displayed table do not apply. Labels and legacy flags are used only for evaluation, never as candidate inputs.')
        if st.button('Compare candidate and legacy', key='compare_candidate'):
            st.session_state.pop('candidate_comparison', None)
            try:
                comparison = compare_source(database,
                    source_kind='demo' if query is explore_demo else 'full', threshold=rule_threshold)
                st.session_state['candidate_comparison'] = (comparison_key, comparison)
            except (ValueError, FileNotFoundError, sqlite3.Error):
                st.error('Comparison unavailable. Check the source and enter a non-negative amount exactly representable at scale 100.')
        stored_comparison = st.session_state.get('candidate_comparison')
        if stored_comparison is not None and stored_comparison[0] == comparison_key:
            comparison = stored_comparison[1]
            st.warning(comparison['notice'])
            st.caption(f"Compared {comparison['total_records']:,} records. Trying thresholds on these labels is exploration, not held-out validation; no best rule is selected.")
            comparison_rows = []
            for label, key in [('Experimental TRANSFER + amount', 'candidate'), ('Recorded legacy flag', 'legacy')]:
                report = comparison[key]
                row = {'Method': label, 'Alerts': report['flagged_records'], **report['confusion_counts']}
                row.update({name: 'N/A' if value is None else f'{value:.2%}'
                            for name, value in report['metrics'].items()})
                comparison_rows.append(row)
            st.dataframe(comparison_rows, hide_index=True)
            st.subheader("What would change in the review queue?")
            st.caption("Changes are relative to the recorded legacy flag. Combining rules counts each transaction once.")
            strategy = st.radio("Alert strategy", ["Replace legacy", "Combine both"],
                                horizontal=True, key="alert_strategy")
            impact = comparison["impact_vs_legacy"]["replace" if strategy == "Replace legacy" else "combine"]
            columns = st.columns(3)
            columns[0].metric("Change in alerts", f"{impact['alert_change']:+,}")
            columns[1].metric("Change in fraud labels alerted", f"{impact['fraud_labels_alerted_change']:+,}")
            columns[2].metric("Change in false alerts", f"{impact['false_alert_change']:+,}")
            st.write(f"Fraud-labeled transactions still missed: {impact['missed_fraud_labels']:,}")
            overlap = comparison["alert_overlap"]
            st.dataframe([
                {"Flagged by": label, "Transactions": overlap[key]["records"],
                 "Fraud-labeled": overlap[key]["fraud_labels"],
                 "Other transactions": overlap[key]["records"] - overlap[key]["fraud_labels"]}
                for key, label in [("candidate_only", "Candidate only"), ("legacy_only", "Legacy only"),
                                   ("both", "Both"), ("neither", "Neither")]
            ], hide_index=True)
            st.download_button('Download rule comparison', json.dumps(comparison, indent=2),
                               file_name=f"candidate_comparison_{comparison['source_kind']}.json", mime='application/json')

    if query is explore_demo:
        with st.expander("Human vs rule · three review slots"):
            render_challenge(database)

    with st.expander("Simulate investigation costs and daily capacity"):
        render_simulator(database, "demo" if query is explore_demo else "full", source_key, rule_threshold)

    with st.expander('Chronological threshold evaluation protocol', expanded=False):
        st.write('Choose an alert threshold on earlier simulation steps under a maximum-alerts-per-step capacity, save the selection, then evaluate that frozen choice on later steps with a separate local command.')
        st.caption('This protocol requires the full local typed database. It is not run on the enriched demo or automatically by the hosted app. A simulation step is an hour, not a calendar day.')
        st.write('The saved protocol records the cutoff, candidate thresholds, capacity and selection outcomes. Later evaluation reports any capacity breach; earlier-period feasibility does not guarantee later capacity.')
        st.caption('See docs/temporal_rule_evaluation.md in the repository for the two-stage commands and limitations.')

    if submitted:
        try:
            with st.spinner("Querying the local database..."):
                result = query(
                    database,
                    kind=None if kind == "All" else kind,
                    step_min=step_min,
                    step_max=(
                        int(maximum_step.strip())
                        if maximum_step.strip() else None
                    ),
                    amount_min=minimum_amount.strip(),
                    amount_max=maximum_amount.strip() or None,
                    fraud=None if fraud == "All" else int(fraud),
                    legacy=None if legacy == "All" else int(legacy),
                    account_id=account_id.strip() or None,
                    include_timeline=True,
                )
            st.session_state["explorer_result"] = result

        except (ValueError, FileNotFoundError) as error:
            st.session_state.pop("explorer_result", None)
            st.error(str(error))

        except sqlite3.Error:
            st.session_state.pop("explorer_result", None)
            st.error(
                "Cannot query the typed database. "
                "Check that its build completed successfully."
            )

    result = st.session_state.get("explorer_result")

    if result is None:
        st.write("Choose filters and click Apply filters to load transactions.")
        return

    st.caption(
        "Results reflect the last submitted filters. "
        "Click Apply filters after edits."
    )

    a, b, c = st.columns(3)
    a.metric("Matching transactions", f"{result['total']:,}")
    b.metric("Dataset fraud labels = 1", f"{result['fraud_labels']:,}")
    c.metric("Legacy flags = 1", f"{result['legacy_flags']:,}")

    if not result["rows"]:
        st.warning("No matching transactions. Try broader filters.")
        return

    render_cohort_dashboard(
        result, source_kind="demo" if query is explore_demo else "full"
    )

    st.subheader("Transaction counts by type")
    st.bar_chart(result["groups"], x="transaction_type", y="records")

    st.caption(
        "Totals and chart cover ALL matches. The table shows only the first "
        "200 matching records in record-ID order; it is not a random sample."
    )
    st.dataframe(result["rows"], hide_index=True)

    st.subheader("Inspect a displayed transaction")
    by_id = {row["record_id"]: row for row in result["rows"]}
    selected = st.selectbox("Record ID", list(by_id))
    st.json(by_id[selected])


if __name__ == "__main__":
    main()
