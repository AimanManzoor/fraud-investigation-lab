# Filtered cohort dashboard

## Analyst question
Where does activity concentrate, and how do recorded labels and flags vary within
the transaction cohort selected by an investigator?

## Implemented view
After Apply filters, the dashboard displays cohort-level fraud-labeled and
legacy-flagged shares; a selectable activity timeline; labeled share by transaction
type; counts and time-bucket detail tables; and an aggregate-only JSON download.
All existing account, amount, time, type and label filters apply. Results reflect
the last submitted filters, including after changing the timeline measure.

The timeline is computed in SQLite inside the same read-only transaction as the
type totals and displayed records. It includes all matches, independent of the
200-row table. It spans the minimum to maximum matching step and uses at most
24 equal-width integer-step buckets, filling missing buckets with zero counts.
The last bucket is clipped to the last matching step. Boundaries adapt to the
cohort, so do not compare buckets across filter selections as identical windows.
Steps are simulation hours, not calendar dates. A partial last bucket and differing
widths mean the chart is counts per bucket, not a normalized hourly rate.

## Interpretation
A cohort share is a descriptive fraction, not classifier precision, recall or a
risk score. A fraud-label filter of 1 makes every nonempty type's labeled share
100%; do not interpret that as improved detection. Missing types are not plotted.
Empty cohorts have undefined shares (None in Python, null in JSON); the app
displays its existing no-matches warning.

The hosted demo is curated and deliberately enriched with fraud/flag examples.
Its label proportions and time pattern do not estimate the full population.
The full source is also synthetic and cannot establish real-world fraud outcomes.
Rule evaluations elsewhere in the app use the entire source, not this cohort.

## Engineering boundaries
- Parameters remain bound to SQL; arbitrary SQL and uploaded databases are not added.
- SQLite mode=ro and a shared snapshot preserve source data.
- Timeline is opt-in; the investigation harness retains its existing result contract.
- Dataset labels/flags remain excluded from model-facing investigation evidence.
- JSON download contains aggregate cohort data, not account identifiers or raw rows.
- Output is bounded to 24 buckets; query execution time is not bounded.
  No full 6.36-million-record performance benchmark was run for this milestone.
- No AI provider calls, live payment integration, review writes or autonomous decisions.

## Verification and learning
Seven new tests cover aggregate scope beyond the table limit, combined filters,
empty results, sparse buckets and output bounds, read-only/default behavior,
interactive chart/filter behavior and demo/source switching. Full suite: 104 tests.
Tests run without provider calls and use temporary fixtures plus the committed
public demo.

Run: python -m unittest discover -s tests -t . -v

GitHub Actions repeats offline regression checks; check hosted results after push.

Skills: cohort analysis, denominator selection, sampling-bias communication,
parameterized SQL aggregation, consistent snapshots, Streamlit state and UI tests.
A useful next experiment is comparing review workload against a frozen rule on a
chronologically separated full-source dataset, rather than tuning on the demo.
