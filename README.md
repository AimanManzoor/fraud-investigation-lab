# Fraud Investigation Lab

[![Launch interactive dashboard](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://fraud-investigation-lab-ttgscwsrbvy8hh42n6rxe8.streamlit.app/)

**[Launch interactive dashboard →](https://fraud-investigation-lab-ttgscwsrbvy8hh42n6rxe8.streamlit.app/)**

An ongoing portfolio project for exploring suspicious transactions,
evaluating fraud-alert methods, and supporting evidence-based human review.

Interactive transaction exploration using Streamlit, Python, and SQLite.


## Can you improve on the amount rule?

Choose **Demo sample** and open **Human vs rule · three review slots**.
Start the challenge and pick three of six transfers before seeing the rule's
recommendation. Lock your choices, then keep or revise them and choose a
reason. **Reveal results** compares your first choice, the rule and your final
choice at exactly three reviews each. Inspect individual swaps and download
the JSON comparison. Decisions live in session memory only.

### Did advice help?

Before and after the recommendation, optionally estimate the probability
that at least two picks carry a fraud label. The first forecast locks before
advice appears. A forecast of 80% scores 0.04 squared error if the event
occurs and 0.64 otherwise. One observation cannot establish calibration.

After reveal, compare the final decision for each transfer against both
your initial selection and the amount rule. On initial disagreements,
you either followed the rule or held your override. On agreements you
either kept the decision or introduced a new override. Swapping one
pick changes two case decisions, but only one review slot. The JSON
includes the case outcomes, forecasts and simulated value differences.

With three reviews in every strategy, review costs cancel. Each additional
fraud label covered contributes 1,425 illustrative units (70% of 2,000 plus
25 avoided false review cost). These assumptions are fixed for this exercise,
independent of the daily simulator. No money is recovered by the app.

Try explaining which cases changed your mind before looking at the labels.
A tie in total labels covered can still mean different cases were missed.

This fixed teaching exercise uses demo transfers ranked 14–19 by descending
amount, breaking ties by step and record ID. It ignores filters and daily queue
settings. The rule recommends the three largest in that group. The exercise
hides labels until reveal, though the separate explorer can expose them.
The enriched sample and timing patterns can give away outcomes. Replaying
the same cases is practice, not independent evidence of reviewer skill,
automation bias or real-world fraud detection performance.

## How many alerts can a team afford to review?

1. Choose **Demo sample**. In **Compare an experimental alert rule**, set the threshold to `2000000`.
2. Open **Simulate investigation costs and daily capacity** and click **Simulate review queues**.
3. Change recovery to 5% and watch the combined policy lose its advantage. Try one daily slot and rerun.

At 100 reviews per day, 15 units per review, 25 extra per false review,
2,000 loss per fraud and 70% recovery, the enriched demo gives these totals.

| Policy | Reviews | Fraud labels reviewed | False reviews | Missed labels | Simulated net value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Legacy | 16 | 16 | 0 | 100 | 22,160 |
| Replace with candidate | 30 | 16 | 14 | 100 | 21,600 |
| Combine both | 34 | 20 | 14 | 96 | 27,140 |

The combined policy adds 620 units of cost to cover four more labels.
It breaks even against legacy at 7.75% recovery under these assumptions.
At one daily slot, only 13 labels reach review under the combined policy.

The simulation batches the entire source into 24-step days starting at step 1.
Each policy takes the largest amounts first, breaking ties by earlier step
then lower record ID. Overlapping alerts count once and overflow expires.
Labels score the selected reviews after ranking. No calibrated risk model
or live intervention is involved.

Net value equals reviewed fraud labels × assumed loss × recovery fraction
less all review costs and extra false-review costs. ROI divides net value
by those costs and is undefined at zero cost. Missed exposure counts
unreviewed labels × assumed loss separately to avoid double counting.
Download the JSON for aggregate results and assumptions. The enriched sample
and hypothetical dataset units cannot establish actual savings or staffing needs.
Full-source simulation performance remains unverified.

## Would replacing a rule drop existing alerts?

Choose **Demo sample**, open **Compare an experimental alert rule**, enter
`2000000` and click **Compare candidate and legacy**. Switch between
**Replace legacy** and **Combine both** to compare the review workload.

In this enriched synthetic demo, replacement adds four previously missed
fraud-labeled transactions and drops four others, leaving the total caught
unchanged. Combining both rules keeps those four and adds 18 alerts,
including 14 false alerts. This threshold illustrates the tradeoff. It has
no validation as an operating threshold.

The downloadable comparison includes the four overlap groups and both
strategies. Counts cover the entire selected source, regardless of explorer
filters. The comparison uses one read-only snapshot and triggers no actions.

## Analyst cohort dashboard

After **Apply filters**, inspect:
- Fraud-labeled and legacy-flagged shares within the selected cohort.
- Activity over simulation time, with selectable transaction/label/flag counts.
- Fraud-labeled share by transaction type, with explicit denominators.
- Aggregate detail tables and a downloadable JSON summary.

Charts use **all matches**, independently of the 200 displayed records. Timeline
output is limited to 24 buckets; zero-count gaps remain visible. Demo data is
deliberately enriched, so these shares do not estimate population fraud rates.
Labels and flags are historical dataset fields, not model risk scores.

Read [dashboard scope, interpretation and tests](docs/cohort_dashboard.md).
GitHub Actions now runs the offline regression suite on pushes and pull requests.

## Try the interactive demo

Open **[the hosted dashboard](https://fraud-investigation-lab-ttgscwsrbvy8hh42n6rxe8.streamlit.app/)** in your browser—no local installation is needed. Choose **Demo sample**, then click **Apply filters** to explore the curated transactions.

The repository includes a small demo dataset. You do **not** need the full
PaySim CSV, a local database, API keys, or an LLM account to try it.

### Run locally (macOS or Linux)

Use Python 3.12, the version used for validation. In Terminal:

```bash
git clone https://github.com/AimanManzoor/fraud-investigation-lab.git
cd fraud-investigation-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

On Windows PowerShell, create the environment with `py -3.12 -m venv .venv`.
Then run `.venv\Scripts\python.exe -m pip install -r requirements.txt` and
`.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1`.

Open the local URL printed in Terminal, usually http://127.0.0.1:8501.
Keep Terminal running while using the app; press **Control+C** to stop it.
This local address works on your computer. Other visitors must run their own
copy or open [the hosted dashboard](https://fraud-investigation-lab-ttgscwsrbvy8hh42n6rxe8.streamlit.app/).

### What to do in the app

1. Choose **Demo sample** under **Data source**.
2. Click **Apply filters** to load results.
3. Filter transaction type, simulation time step, amount, dataset fraud label,
   or legacy rule flag, then click **Apply filters** again.
4. Select a displayed **Record ID** beneath the table to inspect its details.
5. Independently, expand **Evaluate the recorded legacy alert flag** and click **Evaluate selected source** for confusion counts and rates across the whole source. Explorer filters do not apply to this evaluation.

The included sample has **2,579 transactions**, **116 dataset fraud labels**,
and **16 legacy flags**. These default totals apply to the included snapshot.
It deliberately includes additional fraud and flagged examples. It is
**not representative of the full dataset**; its label proportions must not
be used to estimate population fraud rates or model performance.

Metrics and the chart cover all matching records in the **selected source**.
The table displays only the first 200 matches in record-ID order.
Amounts use dataset units with exact scale-100 storage, without assuming a
currency. Steps are simulation hours, not calendar dates.

With no full local database, the app defaults to Demo sample. If an existing
`data/fraud_typed.db` is present, it defaults to Full local database; select
Demo sample explicitly to try the shareable version. Switching sources clears
previous results. Full-data preparation is documented below.

### Run the tests

After installing dependencies and activating the environment:

```bash
python -m unittest discover -s tests -t . -v
```

The suite has 118 tests, using controlled temporary databases. An additional
Streamlit AppTest check of the committed demo snapshot successfully displayed
2,579 / 116 / 16 with no full local database.

### Troubleshooting

- **Demo sample missing:** confirm `demo/transactions.json` is present and
  that you cloned the complete repository.
- **Typed database missing:** choose Demo sample, or prepare the full local
  typed database using the ingestion and typed-layer instructions below.
- **Filters appear unchanged:** click Apply filters; results reflect the last
  submitted filter values.
- **Amount precision error:** enter an amount exactly representable at scale
  100, such as `12.34`. Values such as `0.001` are rejected without rounding.
- **No matching transactions:** broaden the filters. Demo results reflect
  the curated sample, not all 6.36 million source records.

## Recorded legacy-alert evaluation milestone

The dashboard now compares the recorded legacy flag with the synthetic dataset
fraud label. It reports true/false positives and negatives, precision, recall,
false-positive rate, and alert rate, with a downloadable JSON report.

This evaluation covers the **entire selected source**, not the first 200 rows
or the explorer's filters. Undefined rates show N/A. Missing sources and invalid
labels stop evaluation. Source data is preserved.

The committed curated demo has TP=16, FP=0, FN=100, TN=2,463: precision 100% and
recall 13.79% **within that sample only**. Its enriched selection prevents treating
these rates as population or full-dataset performance. This is evaluation of an
existing recorded flag, not a new fraud detector or ML performance result.

```bash
.venv/bin/python -m src.alert_evaluation --source demo
```

Use `--source full` only with your existing local typed database. Full-dataset
evaluation was not performed for this milestone. All 73 tests passed locally.
See [evaluation definitions, observed sample results, and limitations](docs/legacy_alert_evaluation.md).

## Experimental candidate-rule milestone

The dashboard now compares a transparent candidate rule with the recorded legacy
flag: **TRANSFER and amount >= selected threshold**. The default 200,000.00
dataset units is a manual experimental choice, not a tuned threshold.

Both methods use the entire selected source in the same read-only snapshot.
Labels and legacy flags do not determine candidate alerts. Exact amount
conversion prevents silent rounding at the threshold boundary.

Open **Compare an experimental alert rule**, enter a threshold, then click
**Compare candidate and legacy**. Changing the source or threshold hides the
old comparison. Download the report to retain the rule version and scope.

On the curated demo at the default threshold, the candidate has 31 true positives,
255 false positives, 85 false negatives, and 2,208 true negatives. It finds more
labeled cases than the legacy flag but creates substantially more false alerts.
These sample-only results do not establish better or generalizable performance.

```bash
.venv/bin/python -m src.candidate_rule --source demo --threshold 200000.00
```

All **83 tests** passed locally. No model training or new full-dataset comparison
was performed. See [candidate rule, test cases, and evaluation limits](docs/candidate_alert_rule.md).

## Chronological evaluation protocol milestone

A new local CLI separates **earlier-period threshold selection** from a separate
**frozen later-period evaluation**. The caller prespecifies a cutoff, a grid of
amount thresholds, and maximum alerts per simulation hour. All rows from one
time step stay together.

Among capacity-feasible candidates, selection maximizes earlier true positives,
then minimizes false positives, then prefers the higher threshold. No feasible
candidate or no selection positives produces no chosen threshold. Selection does
not query later labels. The later command evaluates the saved choice and legacy
flag, including any later capacity breaches, without retuning.

The protocol refuses enriched-demo selection. Its files remain local and do not
change the hosted app's threshold. Source changes and altered protocol files
are checked, and existing report files are preserved.

**All 97 tests passed locally on controlled fixtures. No full-dataset temporal
selection/evaluation was run for this milestone.**

Read [the temporal protocol and two-stage commands](docs/temporal_rule_evaluation.md)
before choosing parameters or opening held-out results.

## Current status

- PaySim CSV downloaded locally.
- Dataset header checked: all 11 expected columns are present.
- SQLite ingestion and an initial SQL data-quality report are implemented.
- Ninety-seven regression tests cover data processing, explorer queries, demo export, recorded-flag evaluation, and Streamlit interactions on controlled fixtures.
- Full-dataset numeric audit completed: 6,362,620 records and zero invalid cells under the implemented rules.
- Typed transaction data is implemented with exact amount conversion at scale 100.
- The read-only Streamlit explorer supports the full local database and a committed demo sample.
- The committed demo snapshot runs without the full database. The full-data aggregate check was observed locally; further full-data UI verification and benchmarking remain pending.
- The hosted dashboard is linked above; full hosted interaction verification remains pending.
- Duplicate assessment, balance-field precision, detection, and analyst review remain pending.
- No held-out or production predictive performance results have been established. Recorded-flag and candidate-rule comparisons describe the selected synthetic source only.

## Problem

Fraud alerts need more than a prediction. Reviewers need relevant transaction
evidence, clear alert reasons, and a way to record their decisions.

This project will connect data-quality checks, SQL analysis, fraud scoring,
and an interactive investigation interface.

## Dataset

Source: [PaySim on Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1).

PaySim contains synthetic mobile-money transactions and simulated fraud labels.
It does not represent validated production fraud-detection performance.

The original CSV remains unchanged in data/raw/ and is excluded from Git.
Sample attribution, adaptation details, and the data-license link are documented in [demo/README.md](demo/README.md).

## Planned workflow

1. Load the original CSV into a raw SQLite table.
2. Audit missing values, types, invalid values, and duplicate candidates.
3. Create documented clean tables or views without silently deleting records.
4. Build transparent alert rules and compare a simple ML baseline.
5. Evaluate using chronological training, validation, and test periods.
6. Build and deploy an interactive Streamlit investigation app.

## App scope and planned extensions

- Implemented: filters for amount, type, simulation step, dataset fraud label, and legacy flag.
- Planned: risk-score filtering once a detector is implemented and evaluated.
- Charts showing transaction volumes and alert patterns.
- Transaction details and available earlier account activity.
- Explanations of the rules that triggered an alert.
- A review queue with analyst notes and dispositions.
- Evaluation results showing precision, recall, and alert volume.

Analyst decisions will be stored separately from the original dataset labels.
A suspicious transaction is an alert, not proof of fraud.

## Evaluation principles

- Keep fraud labels out of prediction inputs.
- Use only information available at the defined decision time.
- Audit balance-related fields for outcome artifacts before considering them.
- Calculate historical features from earlier time steps.
- Keep transactions from the same time step in the same temporal split.
- Fit preprocessing on training data and choose thresholds on validation data.
- Report held-out results and class imbalance rather than accuracy alone.

## Potential REA extension

Explore using REA to inspect supported application behavior, network requests,
and SQLite structure. REA integration is optional and not implemented yet.

## Roadmap

- [x] Download dataset and verify expected columns
- [x] Reproducible SQLite ingestion
- [x] Initial SQL quality report and full numeric audit
- [x] Exact amount conversion and reconciled typed transaction layer
- [ ] Duplicate assessment and balance-field audit
- [x] Recorded legacy-flag evaluation with scoped confusion counts and rates
- [x] Experimental TRANSFER + amount rule with exact thresholds and side-by-side legacy comparison
- [x] Local two-stage chronological selection/frozen evaluation protocol with capacity constraints
- [ ] Execute and review a prespecified full-source temporal experiment; results remain pending
- [ ] ML baseline and chronological evaluation
- [x] Local read-only Streamlit explorer tested on controlled fixtures
- [x] Committed demo sample and source switching
- [x] Demo verified without the full local database
- [ ] Further full-dataset UI acceptance checks and benchmarking
- [ ] Scoring and analyst review features
- [x] Automated ingestion regression tests
- [x] Hosted demo URL added to the README
- [ ] Hosted interaction acceptance checks and final evaluation report

## Learning goals

SQL data engineering, data-quality validation, imbalanced classification,
human review workflows, interactive analytics, and reproducible evaluation.

## Run ingestion and tests

- Import once: `python3 src/ingest.py`
- Test: `python3 -m unittest discover -s tests -t . -p 'test_ingest.py' -v`
- Raw values are preserved; existing databases are not overwritten.
- Initial checks cover record counts, blanks, labels, and transaction types.
- Exact amount conversion and the typed layer are implemented. Duplicate assessment and balance-field precision remain pending.
- Local data, databases, and generated reports are excluded from Git.

## Numeric validation helper

`src/validation.py` classifies numeric text without changing raw values.
It checks missing values, numeric format, finiteness, negative values,
positive integer steps, and supported numeric ranges.

The helper has been tested on controlled examples and applied to the full
dataset. A separate typed layer is implemented; further cleaning and duplicate assessment remain pending.

Run all tests: `python3 -m unittest discover -s tests -t . -v`

## Full-dataset numeric audit

- Run: `python3 -m src.audit_numeric`
- Checks step, amount, and four balance columns using a read-only connection.
- Observed result: 6,362,620 records; zero invalid cells under the current rules.
- Generated report: `reports/generated/numeric_report.json` (not committed).
- Passing these rules does not establish overall data quality or model readiness.

## Typed transaction layer

- Builder: `src/build_typed.py`
- Exact amount conversion: `src/money.py`
- Build command: `python3 -m src.build_typed`
- Observed source and output counts: 6,362,620 records each.
- Amounts are stored as integer units at scale 100; unsupported precision is rejected.
- Original record IDs and duplicate candidates are preserved.
- Raw data remains unchanged; balances remain in the raw database.
- Query indexes cover time step and transaction type.
- Existing output databases are not overwritten.
- Fraud labels and legacy flags support evaluation, not prediction inputs.
- Local databases and generated reports are excluded from Git.


## Local transaction explorer

A local exploration prototype over `data/fraud_typed.db`.

Implemented:
- Filters for transaction type, inclusive time-step range, exact amount
  range, dataset fraud label, and legacy rule flag.
- Read-only parameterized SQLite queries.
- Metrics and a transaction-type chart covering ALL matching records.
- A table limited to the first 200 matches in record-ID order.
- Detail inspection for displayed transactions.
- Exact amount display using integer arithmetic.
- Invalid-input and missing-database messages.

Run from the repository root:

1. Create an environment: `python3 -m venv .venv`
2. Install dependencies: `.venv/bin/python -m pip install -r requirements.txt`
3. Run tests: `.venv/bin/python -m unittest discover -s tests -t . -v`
4. Launch: `.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1`

Open the local URL printed by Streamlit. Press Control+C to stop the server.
Full local database mode uses the existing typed database; no rebuild is required.
Demo sample mode works without that database.

Click Apply filters to submit changes. Amounts use dataset units, without
assuming a currency. Time steps are simulation hours, not calendar dates.

Validation:
- 25 existing ingestion, validation, audit, money, and typed-layer tests.
- Eight explorer-query tests and three Streamlit interaction tests.
- Tests use controlled temporary databases.
- Full-dataset UI verification and performance benchmarking remain pending.
- Aggregate counts scan matching records; bounded display does not guarantee
  fast queries over the full dataset.

The experimental candidate rule proposes review alerts; it does not establish fraud.
This prototype does not calculate trained risk scores, store analyst
decisions, or implement an autonomous agent. Dataset fraud labels are
simulated outcomes; the legacy rule flag is a separate historical field.
Raw data and local databases remain excluded from Git.


## Shareable demo mode

The app offers Demo sample and Full local database sources.
On a fresh machine without the full database, it defaults to Demo sample.

- Demo input: `demo/transactions.json`, a curated PaySim subset.
- Export once locally: `.venv/bin/python -m src.demo`
- Existing sample files are not overwritten.
- Up to 500 earliest records per type, plus up to 100 fraud-labeled
  and 100 legacy-flagged cases, with unique record IDs.
- The sample is not representative. Its fraud rate is not a population estimate.
- Original record IDs and exact scale-100 amounts are preserved.
- Full local databases remain excluded from Git.
- Demo queries build a small temporary SQLite database and reuse the
  same read-only explorer query layer.
- Changing sources clears previous results.
- Sample attribution and data-license details appear in demo/README.md.

The six new tests cover reproducibility, source preservation, querying
without the full database, overwrite protection, missing inputs, invalid
sample values, and source switching in the UI.

Observed full-data aggregate check: 6,362,620 transactions,
8,213 dataset fraud labels, and 16 legacy flags.
This check does not establish model performance.

Hosted dashboard: [Open the Streamlit demo](https://fraud-investigation-lab-ttgscwsrbvy8hh42n6rxe8.streamlit.app/).
The deployment URL was supplied by the project owner; independent hosted interaction verification remains pending.
For Streamlit Community Cloud, select this repository, branch main,
and entrypoint app.py. A hosted demo does not require the full local
database because the curated JSON sample is included in the repository.

## Deploy a shareable Streamlit app

**Hosted dashboard:** [Launch interactive dashboard](https://fraud-investigation-lab-ttgscwsrbvy8hh42n6rxe8.streamlit.app/).

Use the link above to try the deployed demo. The following instructions describe
how to deploy your own copy. Hosted interaction acceptance checks remain pending.

1. Sign in at https://share.streamlit.io/ and connect the GitHub account that
   has access to the repository.
2. Choose **Create app**, then the option to deploy an existing GitHub app.
3. Enter these values in the deployment form:

   | Field | Value |
   |---|---|
   | Repository | `AimanManzoor/fraud-investigation-lab` |
   | Branch | `main` |
   | Main file path | `app.py` |
   | Python version (Advanced settings) | `3.12` |

4. Deploy. Dependencies are declared in `requirements.txt`. No API keys or
   application secrets are needed for this explorer.
5. Open the assigned app URL, choose **Demo sample**, and click **Apply filters**.
   With default filters, verify the 2,579 / 116 / 16 snapshot totals.
6. Verify type and amount filters, record details, empty results, and the
   precision-error message. Check that clearing/changing filters behaves as expected.
7. Share the deployed URL with visitors. This repository's hosted link is already
   included at the top of the README. For your own copy, use its assigned URL.

The committed `demo/transactions.json` makes demo mode self-contained.
The full local SQLite databases are excluded from Git and are not available
to the deployed app. Selecting Full local database on the host will report
a missing database unless one is supplied separately.

The demo is a read-only exploration prototype. It provides no fraud predictions,
production performance claims, or analyst decision storage.

Deployment reference:
[Streamlit Community Cloud documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).


## Account-ID search

Enter an exact Account ID and click Apply filters to find transactions where
that account is either the sender or recipient. Leave it blank to include all
accounts. Matching is case-sensitive and combines with the other filters.
A transaction matching both sides is counted once.

SQL binds the account ID as a parameter. Values are not inserted into SQL text.
No database rebuild is required. The feature works with full local data and
the curated demo, using the same query layer.

Demo results show only account activity present in that subset, not the
account's complete history.

Six additional tests cover sender/recipient matching, combined filters,
literal SQL-like account IDs, double-count prevention, invalid inputs,
demo queries without the full database, and changing/clearing the UI field.

The account-search milestone brought the suite to 48 tests; the investigation harness expands it to 57. Full-data account-query latency has not
been benchmarked; account filters may scan the database.


## AI harness foundation: controlled investigation plans

Implemented in src/investigation_harness.py.

The harness validates a structured plan, permits only account search for the
requested account, allows one tool-call attempt and at most 50 displayed
records, and checks account scope and count consistency.

Run the demo:

    python -m src.investigation_harness --account-id C1231006815 --source demo

Final JSON receipts are saved under reports/generated/harness_runs/ and
excluded from Git. Fraud labels and legacy flags are excluded from evidence.
Human review is required. Demo history is partial.

This is a deterministic harness foundation. The original CLI uses a deterministic plan. An optional model-planner adapter
is now available separately; the harness does not detect fraud. No matches is not a safety verdict.
Row/call limits do not guarantee query timeouts.

This milestone is accessed through Python and the CLI. The Streamlit
explorer remains available.

The deterministic harness milestone had 57 tests; the optional planner expands the suite to 65.
See [harness design](docs/investigation_harness.md) and [agent instructions](AGENTS.md).

## Optional model planner

An opt-in Anthropic Messages API adapter in src/model_planner.py asks a model
for a JSON retrieval plan. That proposal must pass the existing Python harness.
No provider request runs automatically in Streamlit or in the tests. Model IDs
and API keys are configured by the caller; live use requires --live and may
incur provider charges. No new Python dependencies are needed.

The adapter permits one provider-request attempt, caps output tokens at 256,
uses a 30-second socket timeout, rejects redirects and malformed/truncated
responses, and makes no automatic retry. These limits do not form a fixed-dollar
budget or a whole-pipeline execution deadline. Database rows and dataset labels
are not supplied in the planner request by the application.

All 97 offline tests passed locally; provider tests use simulated responses. Live provider
verification and evaluation of model task success remain pending. No model
performance improvement or fraud-detection accuracy is claimed.

See [the model planner guide](docs/model_planner.md) for architecture, configuration,
manual execution, output interpretation, and limitations.

Run existing checks: python -m unittest discover -s tests -t . -v
