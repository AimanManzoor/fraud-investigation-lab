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


def score(labels, independent, suggested, final, reason):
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
    return {"exercise": "Demo TRANSFER ranks 14–19 by amount, v1", "slots": SLOTS,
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
        if st.button("Lock choices and show rule", disabled=len(picks) != SLOTS):
            validate(picks, labels)
            state.first_pick = picks.copy()
            st.rerun()
        return
    st.write("Your first choice — " + ", ".join(state.first_pick))
    st.write("The amount rule suggests " + ", ".join(suggested) + " (largest amounts first).")
    if "review_result" not in state:
        final = st.multiselect("2 · Keep or revise your three cases", options,
                               default=state.first_pick, max_selections=SLOTS, key="final_cases")
        reason = st.radio("What drove your final choice?", REASONS, index=None)
        if st.button("Reveal results", disabled=len(final) != SLOTS or reason is None):
            state.review_result = score(labels, state.first_pick, suggested, final, reason)
            st.rerun()
        return
    report = state.review_result
    first, rule, last = [r["Labels covered"] for r in report["summary"]]
    st.metric("Final labels covered", str(last), f"{last-first:+d} vs independent choice")
    st.write(f"Final vs amount rule — {last-rule:+d} labels covered at equal workload.")
    st.write("Reason — " + report["reason"])
    st.dataframe(report["summary"], hide_index=True)
    st.dataframe(report["cases"], hide_index=True)
    st.caption("One fixed, enriched sample. A change after advice does not establish "
               "a causal effect or predict reviewer performance. Replays reuse the same labels.")
    st.download_button("Download review comparison", json.dumps(report, indent=2),
                       "review_comparison.json", "application/json")
    def reset():
        for key in ("exercise", "first_pick", "review_result"):
            state.pop(key, None)

    st.button("Replay same cases", on_click=reset)
