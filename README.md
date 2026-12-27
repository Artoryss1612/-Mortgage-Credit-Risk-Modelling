# Freddie Mac mortgage credit risk and loss forecasting

**Phase 0 complete · Planning only.** [Data dictionary](DATASET.md) · [Learning log](PROJECT_LOG.md)

Can a mortgage risk team anticipate serious repayment problems and estimate the dollar losses it will see across its portfolio? Each month the team needs to know where risk is concentrated, whether its forecasts are reliable and which groups deserve closer review.

The planned deliverable is a portfolio dashboard backed by a reproducible monthly forecast. It will compare predictions with later outcomes, identify the largest sources of error and show how much of the portfolio has reliable outcome data. No loan files have been downloaded or analysed. All design choices below are proposals for review.

## What we would predict

Imagine freezing the information available at the end of a month. Create one record for each eligible mortgage, make predictions and then look forward to score them. The same mortgage can appear in several months. A portfolio total always uses one snapshot at a time.

| Proposed question | How we would measure it | How we would judge it |
|---|---|---|
| Which active mortgages below 90 days overdue will reach 90 or more days overdue in the next 12 months? | Find the first qualifying monthly status in that window. This is our proposed indicator of serious delinquency. It can include repeat episodes. | Compare predicted probabilities with observed frequencies and check how many events fall in the team's review queue. |
| How much net loss will Freddie Mac report on qualifying exits in the next 12 months? | Follow all active mortgages, including those already seriously overdue, and attach the signed reported loss to qualifying exits. Use a consistent reporting cutoff. | Compare predicted and observed dollar totals for each snapshot and group. Report missing outcomes alongside the comparison. |
| When a mortgage falls seriously behind, how much principal is outstanding and how much is ultimately lost? | As an extension, follow a separate group from first observed serious delinquency through resolution. | Report how many recover, pay off, exit with losses or remain unresolved. Check whether enough cases have complete histories before modelling. |

**Why two main forecasts?** A borrower may catch up after missing payments. A loan that exits this year may have fallen behind last year. Multiplying the first forecast by an average loss from the second group would mix different events. The main dollar forecast covers losses tied to exits during the window, even if reported later. It is a research measure, not a complete accounting provision.

### How the loss calculation will work

- Reconcile each eligible reported loss against principal at exit, accrued interest, expenses, net sale proceeds and insurance and other recoveries. Follow the downloaded release's signs. Check differences loan by loan before aggregating.
- A fully observed window with no qualifying exit contributes zero to this specific exit measure. A qualifying exit with missing loss stays unknown. Track incomplete histories and ambiguous exits separately. Report coverage by loan count and outstanding balance. When coverage is incomplete, compare forecasts and outcomes on the same observable subset and disclose possible bias.
- Start with a historical loss rate per dollar of outstanding principal from earlier, fully observed windows. Multiply that rate by current portfolio principal. Challenge it with a model of exit probability multiplied by predicted signed dollars conditional on that same exit. Include gains. Do not deduct recoveries again from reported loss.
- For the extension, use principal in the first qualifying month as a proxy for exposure at default (EAD). It may differ from the exact balance on the event date. For resolved cases with positive exposure, divide the associated loss by that exposure to study loss given default (LGD). Separate cures and repeat episodes. Restricting analysis to property sales alone would miss borrowers who recover. Only combine probability of default (PD), EAD and LGD once their populations, dates and recovery rules agree.

## Phase 0 · Plan and scope

Reviewed the [official dataset page](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) and [field guide](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf). Created this plan, a provisional dictionary and a learning log. No modelling libraries or hosting services have been selected.

**Decisions for review before implementation** — Confirm the proposed 90-day threshold, 12-month windows, separate exit-loss forecast and starting sample. The thresholds are design choices, not findings. Start with older Standard sample files spanning multiple years to allow follow-up. Check event counts before expanding. Agree on tools before adding libraries and ask before major exclusions or changing outcomes.

## Phase 1 · Data munging

**Goal** — Build a trustworthy history for each loan.

- Obtain sample files through Freddie Mac's Clarity portal after registration. Record release, cutoff, file names and permitted use. Keep source files private and publish reproducible instructions.
- Inspect headers, units, missing codes and signs against the matching guide. Complete the dictionary for every imported column. Join origination records to monthly histories using the loan identifier. Check that the join preserves monthly row counts.
- Check duplicate loan-months, gaps, impossible dates, status changes and exits. Trace individual examples through payoff, serious delinquency, recovery and sale. Record all exclusions and their effects.
- Define when each field would have been available. Build separate tables for information available at scoring and subsequent outcomes. Assign early development periods and seal the latest eligible test periods before exploration.

**Deliverable and check** — Reproducible import, quality report and loan timelines. Account for every input row, reconcile eligible losses and document unresolved exceptions before training.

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

At every checkpoint, update this README, the dictionary and the learning log. Review the questions, explain the step in your own words, commit outstanding changes and run `git push` to the project's configured GitHub repository. Stop and wait for “continue” before beginning the next phase.
