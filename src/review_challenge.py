"""Fixed-budget, two-round decision exercise on the curated demo only."""
from contextlib import closing
import json
import sqlite3

import streamlit as st

from src.demo import demo_database
from src.explorer import format_amount

SLOTS = 3
REASONS = ("Prioritize amount", "Consider simulation timing", "Keep independent judgment",
           "Follow the suggested order", "Insufficient evidence to distinguish cases")


def load_round(sample):
    with demo_database(sample) as path, closing(sqlite3.connect(
        path.as_uri() + "?mode=ro", uri=True
    )) as db:
        rows = db.execute("""
            SELECT step, amount_minor, is_fraud FROM transactions
            WHERE transaction_type='TRANSFER'
            ORDER BY amount_minor DESC, step, record_id LIMIT 6 OFFSET 13
        """).fetchall()
    if len(rows) != 6:
        raise ValueError("Insufficient demo transfers")
    # Present a fixed permutation so the table doesn't give away the ranking.
    cards, labels = [], {}
    order = "DBFCAE"
    for case in sorted(order):
        rank = order.index(case)
        step, amount, label = rows[rank]
        cards.append({"Case": case, "Step": step, "Amount": format_amount(amount)})
        labels[case] = label
    return cards, labels, list(order[:SLOTS])


def validate(picks, labels):
    if len(picks) != SLOTS or len(set(picks)) != SLOTS or not set(picks) <= labels.keys():
        raise ValueError("Select three distinct cases.")


def forecast_score(percent, hits):
    """Score the event that at least two selected transfers have a fraud label."""
    if percent is None:
        return None
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError("Confidence must be an integer from 0 to 100.")
    return (percent - 100 * int(hits >= 2)) ** 2 / 10000


def review_changes(detail):
    counts = {"Followed": 0, "Held override": 0, "New override": 0, "Kept agreement": 0}
    for row in detail:
        first, rule, final = row["Independent"], row["Rule"], row["Final"]
        if first != rule:
            action = "Followed" if final == rule else "Held override"
        else:
            action = "Kept agreement" if final == rule else "New override"
        counts[action] += 1
        row["Response"] = action
        correct = final == bool(row["Synthetic label"])
        for field, comparison in (("vs first", first), ("vs rule", rule)):
            row[field] = "Unchanged" if comparison == final else (
                "Corrected" if correct else "Worsened")
    return counts


def confidence_input(key):
    return st.number_input("Chance that at least two of your three picks have fraud labels (%)",
                           min_value=0, max_value=100, value=None, step=1,
                           placeholder="Optional", key=key)


def score(labels, independent, suggested, final, reason, before=None, after=None):
    if reason not in REASONS:
        raise ValueError("Choose a reason.")
    summary = []
    for name, picks in (("Independent", independent), ("Amount rule", suggested),
                        ("Final", final)):
        validate(picks, labels)
        hits = sum(labels[k] for k in picks)
        summary.append({"Decision": name, "Cases": ", ".join(sorted(picks)),
                        "Labels covered": hits, "False reviews": SLOTS - hits,
                        "Labels missed": sum(labels.values()) - hits})
    detail = [{"Case": k, "Independent": k in independent, "Rule": k in suggested,
               "Final": k in final, "Synthetic label": labels[k]} for k in sorted(labels)]
    for row, percent in ((summary[0], before), (summary[2], after)):
        row["Confidence (%)"] = percent
        row["Squared error"] = forecast_score(percent, row["Labels covered"])
    # Fixed workload cancels the per-review cost when comparing two selections.
    assumptions = {"loss": 2000, "recovery_pct": 70, "extra_false_cost": 25}
    per_hit = assumptions["loss"] * assumptions["recovery_pct"] / 100 + assumptions["extra_false_cost"]
    gains = {row["Decision"]: (summary[2]["Labels covered"] - row["Labels covered"]) * per_hit
             for row in summary[:2]}
    return {"exercise": "Demo TRANSFER ranks 14–19 by amount, v2", "slots": SLOTS,
            "responses": review_changes(detail), "assumptions": assumptions,
            "simulated_final_gain_vs": gains, "forecast_event": "At least two labels covered",
            "reason": reason, "summary": summary, "cases": detail}


def render_challenge(sample):
    st.write("Six demo transfers. Three review slots. Which cases would you investigate?")
    st.caption("Independent of explorer filters and daily queues. Each case is synthetic. "
               "The exercise hides labels until your final choice. No transactions are changed.")
    state = st.session_state
    if "exercise" not in state:
        if not st.button("Start review challenge", key="begin_review"):
            return
        try:
            state.exercise = load_round(sample)
            st.rerun()
        except (OSError, ValueError, sqlite3.Error):
            st.error("The review challenge needs the complete demo sample.")
            return
    cards, labels, suggested = state.exercise
    st.dataframe(cards, hide_index=True)
    options = sorted(labels)
    if "first_pick" not in state:
        picks = st.multiselect("1 · Choose three cases independently", options,
                               max_selections=SLOTS, key="initial_cases")
        before = confidence_input("initial_forecast")
        if st.button("Lock choices and show rule", disabled=len(picks) != SLOTS):
            validate(picks, labels)
            state.locked_forecast = before
            state.first_pick = picks.copy()
            st.rerun()
        return
    st.write("Your first choice — " + ", ".join(state.first_pick))
    st.write("The amount rule suggests " + ", ".join(suggested) + " (largest amounts first).")
    if "review_result" not in state:
        final = st.multiselect("2 · Keep or revise your three cases", options,
                               default=state.first_pick, max_selections=SLOTS, key="final_cases")
        after = confidence_input("final_forecast")
        reason = st.radio("What drove your final choice?", REASONS, index=None)
        if st.button("Reveal results", disabled=len(final) != SLOTS or reason is None):
            state.review_result = score(labels, state.first_pick, suggested, final, reason,
                                        state.locked_forecast, after)
            st.rerun()
        return
    report = state.review_result
    first, rule, last = [r["Labels covered"] for r in report["summary"]]
    st.metric("Final labels covered", str(last), f"{last-first:+d} vs independent choice")
    st.write(f"Final vs amount rule — {last-rule:+d} labels covered at equal workload.")
    st.write("Reason — " + report["reason"])
    st.dataframe(report["summary"], hide_index=True)
    st.caption("Confidence refers to covering at least two labels. Squared error is the "
               "distance between your probability and the 0 or 1 outcome, squared. "
               "Lower is better. One round cannot measure calibration.")
    st.subheader("Where did your judgment differ?")
    counts = report["responses"]
    disagreements = counts["Followed"] + counts["Held override"]
    if disagreements:
        st.write(f"You followed the rule on {counts['Followed']} of {disagreements} initial "
                 f"disagreements and held your choice on {counts['Held override']}.")
    else:
        st.write("Your first selection matched the rule. There were no disagreements to resolve.")
    st.write(f"New overrides on previously agreed cases — {counts['New override']}.")
    st.dataframe(report["cases"], hide_index=True)
    st.caption("Each transfer counts once. Swapping one pick changes two decisions. "
               "Corrected means you added a labeled case or removed an unlabeled one.")
    gains = report["simulated_final_gain_vs"]
    st.write(f"Simulated final gain in dataset units — {gains['Independent']:+,.0f} vs first choice "
             f"and {gains['Amount rule']:+,.0f} vs rule.")
    st.caption("Fixed example independent of the simulator controls. Each extra label adds "
               "70% of 2,000 in assumed recovery and avoids 25 in false review cost. "
               "All selections use three reviews, so review costs cancel.")
    st.caption("One fixed, enriched sample. A change after advice does not establish "
               "a causal effect or predict reviewer performance. Replays reuse the same labels.")
    st.download_button("Download review comparison", json.dumps(report, indent=2),
                       "review_comparison.json", "application/json")
    def reset():
        for key in ("exercise", "first_pick", "locked_forecast", "review_result"):
            state.pop(key, None)

    st.button("Replay same cases", on_click=reset)
