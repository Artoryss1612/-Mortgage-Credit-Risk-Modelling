# Freddie Mac mortgage credit risk and loss forecasting

**Phase 1 complete · Full 2015 Standard dataset.** [Data dictionary](DATASET.md) · [Learning log](PROJECT_LOG.md) · [Quality report](#verified-full-year-import)

For Phase 2 open only `data/development.duckdb` in read-only mode. The full database contains the reserved 2024 test records. Keep them out of exploration and model selection through Phase 6.

Can a mortgage risk team anticipate serious repayment problems and estimate the dollar losses it will see across its portfolio? Each month the team needs to know where risk is concentrated, whether its forecasts are reliable and which groups deserve closer review.

The planned deliverable is a portfolio dashboard backed by a reproducible monthly forecast. It will compare predictions with later outcomes, identify the largest sources of error and show how much of the portfolio has reliable outcome data. The project uses Python, DuckDB and the full 2015 Standard archive.

## Approved forecast definitions

Imagine freezing the information available at the end of a month. Create one record for each eligible mortgage, make predictions and then look forward to score them. The same mortgage can appear in several months. A portfolio total always uses one snapshot at a time.

| Question | How we will measure it | How we will judge it |
|---|---|---|
| Which active mortgages below 90 days overdue will reach 90 or more days overdue in the next 12 months? | Start with status 00–02. Look for the first numeric status of 03 or higher in months 1–12 after scoring. Repeat episodes can qualify. | Compare predicted probabilities with observed frequencies and check how many events fall in the team's review queue. |
| How much net loss will Freddie Mac report on qualifying exits in the next 12 months? | Follow all active mortgages, including those already seriously overdue. Use the signed reported loss for codes 02, 03, 09 and 15 whose effective month falls in months 1–12 after scoring. | Compare predicted and observed dollar totals for each snapshot and group. Report missing outcomes alongside the comparison. |
| When a mortgage falls seriously behind, how much principal is outstanding and how much is ultimately lost? | As an extension, follow a separate group from first observed serious delinquency through resolution. | Report how many recover, pay off, exit with losses or remain unresolved. Check whether enough cases have complete histories before modelling. |

**Why two main forecasts?** A borrower may catch up after missing payments. A loan that exits this year may have fallen behind last year. Multiplying the first forecast by an average loss from the second group would mix different events. The main dollar forecast covers losses tied to exits during the window, even if reported later. It is a research measure, not a complete accounting provision.

### How the loss calculation will work

- Reconcile each eligible reported loss against principal at exit, accrued interest, expenses, net sale proceeds and insurance and other recoveries. Follow the downloaded release's signs. Check differences loan by loan before aggregating.
- A fully observed window with no qualifying exit contributes zero to this specific exit measure. A qualifying exit with missing loss stays unknown. Track incomplete histories and ambiguous exits separately. Report coverage by loan count and outstanding balance. When coverage is incomplete, compare forecasts and outcomes on the same observable subset and disclose possible bias.
- Start with a historical loss rate per dollar of outstanding principal from earlier, fully observed windows. Multiply that rate by current portfolio principal. Challenge it with a model of exit probability multiplied by predicted signed dollars conditional on that same exit. Include gains. Do not deduct recoveries again from reported loss.
- For the extension, use principal in the first qualifying month as a proxy for exposure at default (EAD). It may differ from the exact balance on the event date. For resolved cases with positive exposure, divide the associated loss by that exposure to study loss given default (LGD). Separate cures and repeat episodes. Restricting analysis to property sales alone would miss borrowers who recover. Only combine probability of default (PD), EAD and LGD once their populations, dates and recovery rules agree.

## Phase 0 · Plan and scope

Reviewed the [official dataset page](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) and [field guide](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf). Created this plan, a provisional dictionary and a learning log. No modelling libraries or hosting services have been selected.

The forecast definitions and time split were approved in Phase 1. Review event counts before expanding. Ask before adding libraries, major exclusions or changing outcomes.

## Phase 1 · Data munging

**Goal** — Build a trustworthy history for each loan.

### Get the full 2015 archive

1. Open [Freddie Mac's Single-Family Loan-Level Dataset](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset), select **Access Historical Data** and register or sign in to Clarity. Review the terms for the intended research use.
2. On the SFLLD Data Download page, choose the full **Standard** dataset for 2015. Keep the original `historical_data_2015.zip` in the local `data/raw/` folder. Create the folder on a fresh checkout. Leave the ZIP intact and keep loan records out of Git.
3. Record the release, performance cutoff, download date, filenames and permitted use. Match the release to the **File Layout** and **File Headers** in Freddie Mac's Resources section. Never combine overlapping releases without first checking for revisions.
4. Check that all [quarterly pairs](DATASET.md#full-2015-archive) are present. Compare their field counts and key positions with the layout before assigning names. The first line contains data.

For this run the archive was saved locally on 26 December 2026 according to file timestamps. The [official dataset page](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) confirms performance through 30 June 2026. This matches the observed data and is consistent with the October 2026 Release 48 guide. The ZIP lacks an independently verified release label. The import report records member names and checksums. The project uses the data locally for non-commercial research subject to Freddie Mac's terms. Keep loan records private. Commercial redistribution requires licensing.

### Run the full 2015 import

Keep `data/raw/historical_data_2015.zip` intact. The importer opens the quarterly archives and temporarily writes one text file at a time under data/. Compare the release to the [July 2026 headers](https://www.freddiemac.com/fmac-resources/research/docs/file_headers_july_2026.zip) before running. Field counts alone cannot verify column order.

From the project root in PowerShell, the first two commands set up a fresh environment. This workspace already has the environment installed.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe phase1.py
.\.venv\Scripts\python.exe audit_loss.py
.\.venv\Scripts\python.exe review.py
.\.venv\Scripts\python.exe split.py
```

[Python](phase1.py) reads the ZIP without modifying it. [SQL](checks.sql) builds the history and checks. Successful runs replace the private database `data/mortgages_2015.duckdb` and summary `data/mortgages_2015.json`. Review the [quality fields](DATASET.md#local-import-and-quality-report) even when the run succeeds. Tests use disposable examples only.

### Verified full-year import

The 2015 Standard archive supplied 1,474,376 mortgages and 103,325,304 monthly records spanning January 2015 through June 2026. All monthly rows matched the register exactly once. No records were excluded.

Of 3,513 qualifying exits, 3,441 reported amounts reconciled to the cent. The [disclosure check](audit_loss.py) found 39 blanks with defect settlement dates and 33 recent exits consistent with delayed disclosure. Neither group was filled with zero.

The [review](review.sql) found 85 missing months across 18 loans. Only 20 of 1,868 differing exit dates concern qualifying loss exits. The [early timeline examples](timelines.sql) show payoff, recovery and sale. Rerun all follow-up scripts after rebuilding the database. The JSON describes the initial import. Subsequent review tables stay in DuckDB.

Of 85,811,656 development snapshots, 1,027,662 have a coded exit in that month. The scoring index retains the other 84,783,994 loan-months and flags four balances for review. Of these loan-months, 84,279,259 have a status below 90 days overdue. Use the index as a starting population and review ambiguous records before constructing labels in Phase 3.

### Time split and development access

| Scoring months | Use |
|---|---|
| Jan 2015 – Sep 2022 | Development. The final forecast covers Oct 2022 – Sep 2023. |
| Oct 2022 – Dec 2023 | No new development scores. Allow 12 months of follow-up and three months for delayed disclosure. |
| Jan – Dec 2024 | Reserved for final evaluation in Phase 7. December's forecast covers Jan – Dec 2025 with a reporting allowance through Mar 2026. |
| Jan 2025 – Jun 2026 | Outside development. Includes follow-up for reserved scores. |

[The split script](split.py) builds a standalone file with [calendar, snapshot and event tables](DATASET.md#development-database). It verifies each month's row count and rejects insufficient follow-up. Only calendar dates extend beyond September 2023. The same mortgage can recur across periods. This tests later dates within one origination year. The three-month allowance cannot undo historical revisions or prove publication dates. No model has been trained.

In development, using the approved effective date moves 49 loan-window entries across the forecast boundary for 14 loans. Check each score separately to avoid counting the same loss repeatedly. See [Step 15](PROJECT_LOG.md#phase-1-split).

## Phase 2 · Exploratory analysis

**Goal** — Understand where risk and losses occur in the development data.

- Graph movements between current, late, seriously late and paid-off states. Show how often loans return to regular payments.
- Compare mortgages issued in different years and groups with different repayment histories. Show counts, rates, balances and uncertainty. A large group can generate many losses even with a modest rate.
- Plot the distribution of reported gains and losses. Compare total dollars with loss per dollar of principal. Check whether a few cases dominate results and whether missing recoveries cluster by period.

**Deliverable and check** — A short illustrated report with denominators, caveats and hypotheses for modelling. Label observed relationships as associations.

## Phase 3 · Feature engineering

**Goal** — Turn monthly records into predictors available on the scoring date.

- Construct recent late-payment counts, worst recent status, principal change and observed history length. Flag short histories and missing months.
- Build future outcomes separately. Check boundary cases involving early payoff, an event in the last eligible month, unresolved loans and later recovery updates.
- Fit transformations only on training records. Test that changing a future payment cannot change an earlier predictor. Keep exit proceeds, later balances and reported losses out of inputs.

**Deliverable and check** — A documented table with one row per loan and scoring month. Reproduce selected calculations manually from source histories.

## Phase 4 · Regression versus machine learning

**Goal** — Establish what added complexity buys the risk team.

- Compare a historical delinquency rate, logistic regression and a tree-based challenger on identical cases. Logistic regression estimates a probability from weighted predictors. Trees can capture thresholds and interactions.
- For dollars, compare the historical loss-rate baseline with the two-part exit model above. First verify that enough resolved cases exist. Compare simple regression with a tree model for signed exit amounts.
- Record each experiment's inputs, training period, settings, runtime, prediction speed and limitations. Keep future outcomes out of training until they would actually be known.

**Deliverable and check** — A reproducible baseline and challenger comparison. Explain the largest differences on development data without opening the final test set.

## Phase 5 · Testing and validation

**Goal** — Rehearse how the models would have performed at later dates.

- Move the scoring date forward across several historical periods. At each date, train only on outcomes available by then, allowing for the forecast window and reporting delay. Check for overlapping windows and repeated borrowers. If only revised data is available, disclose the limits of historical replay.
- Check calibration by comparing average predicted risk with the fraction that actually became seriously overdue. Measure the Brier score (average squared probability error), precision and recall at an agreed review capacity.
- For dollar forecasts, report signed error (forecast minus observed), average absolute monthly error and error relative to portfolio principal. Show periods and groups where the model underestimates losses. Account for repeated loans and overlapping months when expressing uncertainty.

**Deliverable and check** — Validation report with an agreed decision rule. Prefer a simpler model unless gains persist across periods and justify added cost. Keep the final test period sealed through Phase 6.

## Phase 6 · More feature engineering

**Economic data extension** — Keep the manually downloaded Freddie Mac mortgage records as the baseline. Use the FRED API to add unemployment rates, mortgage interest rates, inflation, house price indices and GDP growth. Confirm series, geography and units before retrieval. Use only releases and revisions available on each scoring date. Compare each group and the combined model with the mortgage-only baseline on identical validation cases. Report calibration, missed serious delinquencies, monthly dollar errors and maintenance cost. See [the data dictionary](DATASET.md) and [Step 3 in the project log](PROJECT_LOG.md).

**Goal** — Learn from the mistakes found in validation.

- Review missed events, false alarms and the largest dollar errors separately. Check whether apparent errors reflect late records, short histories or changing recovery patterns.
- Test recent deterioration versus persistent arrears, recovery after past arrears and interactions between balance and payment history. Add one group at a time and rerun the same validation periods.
- Retain changes that improve the chosen measures consistently. Record failed experiments and their likely explanations.

**Deliverable and check** — A before-and-after comparison showing what each feature group contributed and what it costs to maintain.

## Phase 7 · Is an ensemble worth it?

**Goal** — Decide whether combining models improves the decision.

- Check whether the leading models make different errors. Try a simple average before fitting weights. Learn any weights from predictions on earlier validation periods only.
- Compare against the best individual model on calibration, monthly dollar errors, stability, scoring time and ease of explanation. Choose separately for each outcome.
- Freeze the pipeline and evaluate once on the reserved later period. Report weak results honestly. Future tuning would require fresh test data.

**Deliverable and check** — Model selection memo, final results and model card covering intended use, limitations and groups with unreliable estimates.

## Phase 8 · Basic deployment

**Goal** — Let a risk analyst explore the predictions locally.

- Build a monthly batch scorer and dashboard. Show scoring date, eligible balance, predicted serious delinquencies, estimated net losses and coverage. Allow filtering by issue year and repayment history.
- Add a historical comparison view with observed outcomes only when available. Show signed errors and let the analyst inspect the groups contributing most to the gap.
- Validate input dates and codes, reject duplicate keys, explain missing results and prevent double counting across snapshots. Use aggregate outputs suitable for sharing.

**Deliverable and check** — Local demo and run guide. Verify dashboard figures against independent totals for the same snapshot. No public deployment is planned without approval.

## Phase 9 · Advanced deployment, monitoring and periodic refits

**Goal** — Demonstrate how the system would be maintained as conditions change.

- Replay monthly batches in order. Save data release, scoring date, model version and predictions so a later revision cannot silently change past forecasts.
- Monitor missing data, new codes and changes in input or score distributions immediately. Once outcomes mature, monitor calibration, missed events, loss underestimation and recovery revisions.
- Set alert thresholds from validation variability and business tolerance. Investigate data faults first. Compare periodic refits and probability recalibration with the existing model on later periods. Promote a replacement only after review and retain a rollback version.
- Test a missing file, a revised loss and a failed scoring run. Record what the analyst sees and how to recover.

**Deliverable and check** — Monitoring report, retraining decision log and recovery instructions. Demonstrate that replaying the same batch produces the same outputs without duplicate records.

## How we will present decisions

**Finding → Evidence → Recommended action → Measurement of success**

For example, if a model repeatedly underestimates losses for a group, quantify the gap against the baseline and report coverage. Test a revised forecast on later periods. Adopt it only if better dollar accuracy and stability justify the extra work. Model importance describes predictive usefulness. Claims that an intervention reduces losses need a separate causal study.

At every checkpoint, update this README, the dictionary and the learning log. Commit the phase locally and verify it. Review the questions and explain the step in your own words. The user runs `git push` to send commits to GitHub. Wait for “continue” before beginning the next phase.
