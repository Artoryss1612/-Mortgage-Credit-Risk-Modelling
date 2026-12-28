# Freddie Mac data dictionary · Phase 1

[Project plan](README.md) · [Official source](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) · [Standard dataset guide](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf)

The importer targets the full 2015 Standard archive using the [July 2026 headers](https://www.freddiemac.com/fmac-resources/research/docs/file_headers_july_2026.zip). Below are local aliases. Confirm the actual release, precision, missing codes and availability dates before analysis. All money is in US dollars.

## Full 2015 archive

The local file `data/raw/historical_data_2015.zip` contains `historical_data_2015Qn.zip` for quarters n from 1 through 4. Each contains the pair below. Performance can extend well beyond the vintage year.

| Expected member | What to verify before joining |
|---|---|
| `orig_2015Qn.txt` | Each Loan Identifier should identify a single origination record. |
| `perf_2015Qn.txt` | Check uniqueness of Loan Identifier together with Period. Check that each loan has a matching origination. |

Both text files use a vertical bar (`|`) between fields and omit column headings. Preserve empty fields so the values after them stay in the correct positions. The [official performance cutoff](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) is June 30, 2026, matching the observed final month. The Release 48 guide is consistent with the archive, whose precise release label remains unverified.

## Origination file

One row describes a mortgage when issued. Use this file as a loan register. Check uniqueness before joining.

| Imported field | Type | Meaning and handling |
|---|---|---|
| loan_id | text | Freddie Mac loan identifier. Preserve leading zeros. Missing or duplicate keys require review. |
| first_payment | month YYYYMM | Month the first scheduled payment was due. Invalid or absent dates stay unknown. |
| original_principal | decimal USD | Initial unpaid principal as published, subject to rounding. Flag missing or nonpositive amounts. |

## Monthly performance file

One row describes a loan in a reporting month. Check the pair of loan ID and period for duplicates. Missing months do not imply timely payments.

| Imported field | Type | Meaning and handling |
|---|---|---|
| loan_id | text | Same join key as above. Investigate unmatched loans. |
| period | month YYYYMM | Reporting month. Validate calendar order and flag gaps. |
| current_upb | decimal USD | Current Actual UPB, the reported ending unpaid principal including deferred principal. May be rounded. A zero balance requires exit checks. |
| status | text | 00 current or under 30 days late, 01 means 30–59, 02 means 60–89, 03 means 90–119, higher numeric codes continue in monthly bands capped at 99. RA means property acquired through foreclosure or similar transfer. XX means unavailable. Keep special codes separate. |
| exit_code | text | Zero Balance Code. 01 voluntary payoff or maturity, 02 third-party sale, 03 short sale or charge-off, 09 disposition of lender-owned property, 15 whole loan sale, 16 reperforming loan securitisation, 96 qualifying defect before a credit event. Verify blanks against active status. |
| exit_month | month YYYYMM | Effective month of the event ending the loan. Usually absent before exit. Check differences from reporting month. |
| removal_upb | decimal USD | Principal removed at exit. Distinct from principal when payments first fell behind. |
| sale_net | decimal USD | Property sale proceeds after allowable selling expenses. |
| insurance | decimal USD | Proceeds from mortgage insurance. |
| other_recovery | decimal USD | Other proceeds including eligible refunds. |
| expenses | decimal USD | Total reported expenses. Do not add the same individual costs again. |
| accrued_interest | decimal USD | Reported delinquent interest used in loss calculation. |
| actual_loss | decimal USD | Freddie Mac's reported amount for eligible exits. Positive is loss, negative is gain in the reviewed guide. Excludes modification costs. May be missing for recent exits or certain defects. Later versions may revise amounts. |

The reviewed guide uses negative recoveries and positive costs. Verify signs against the actual release. Outcome fields may be inapplicable or delayed. Never convert an unknown recovery or loss to zero by default. Keep original rows for review.

## Local import and quality report

`raw_orig` and `raw_perf` hold the fields above as trimmed text with empty values treated as NULL. Both raw tables also store `source_quarter`, an integer from 1 through 4 taken from the quarterly ZIP name. This is a source label independent of the payment date. It is omitted from the typed views. The ZIP retains all original bytes. Column positions are listed in [phase1.py](phase1.py). Views `origination` and `performance` have the same rows and names with months stored as first-of-month dates and amounts as decimals with two places. Unreadable amounts and optional dates become NULL. Inspect source strings before interpreting missing values. Invalid reporting months or missing or duplicate keys stop the import.

`history` has one row per loan-month. It contains the performance fields, matching origination fields and the following additions. Unmatched origination fields stay NULL.

| Field | Type and meaning |
|---|---|
| unmatched | Boolean, true if the loan has no origination match. |
| previous_period, next_period | Dates of the adjacent observed records for the loan. NULL at the corresponding boundary. |
| previous_status | Text status on the previous observed record, NULL if absent or unavailable. |
| rebuilt_loss | Signed decimal USD as defined below. Computed wherever components exist. Only candidate exits enter reconciliation. |

`import_report` contains a single JSON text field, `report_json`, per successful build. The JSON sidecar contains the same report. Each of `orig` and `perf` records annual `rows` (integer) and a `files` list. Each quarterly entry records the ZIP member path (`member`, text), physical line count (`rows`, integer) and ZIP checksum (`crc32`, hexadecimal text used to identify file changes). The `checks` object mirrors the single row of `quality`. Counts are integers. Zero means no observed cases meeting that check.

| Fields | What they measure |
|---|---|
| earliest_month, latest_month | First and last observed reporting dates as ISO text. The last record alone cannot establish the publication cutoff. |
| joined_rows, performance_loans | Total joined loan-months and distinct performance loan IDs respectively. |
| unmatched_rows, loans_without_history | Monthly rows lacking an origination and origination loans lacking any monthly rows respectively. |
| suspect_originations, suspect_balances | Originations missing a valid first payment or positive principal, and monthly rows with missing or negative balances respectively. |
| gaps, status_changes | Intervals longer than a month, and changes in known status between consecutive calendar months. |
| unexpected_status, unexpected_exits | Missing or unrecognised status and unrecognised nonblank exit codes respectively. |
| nonfinal_exits, exit_date_review | Coded exits followed by another record, and coded exits whose effective date is missing or differs from the reporting month. |
| candidate_exits | Rows coded 02, 03, 09 or 15, the approved exit types regardless of loss availability. |
| unknown_losses, incomplete_components | Candidates missing reported loss, and candidates with reported loss but insufficient components respectively. |
| matched_losses, differing_losses | Candidates with both amounts available that agree or disagree to the cent respectively. |

## Phase 1 review tables and views

These private DuckDB objects reuse the field definitions above. Dates are first-of-month values unless marked as text. No missing status or amount is filled.

| Object and grain | Columns and handling |
|---|---|
| loss_review, one candidate exit with no reported amount per row | loan_id and period (raw YYYYMM text) link to the original monthly row. settlement_month is trimmed YYYYMM text from performance field 7, the underwriting or major servicing defect settlement date. Blank becomes NULL. For audit only. |
| loss_reasons, one reviewed blank per row | loan_id, period, exit_code, exit_month, settlement_month and reason (text). A settlement takes priority as defect (loss inapplicable). Otherwise recent means the effective month is within the final three observed months through June 2026. All other cases are unresolved. Recent is a timing check, not a promise of later disclosure. |
| exit_review, one differing or absent effective month per coded exit | loan_id, period, exit_month, exit_code and month_shift (integer months from period to exit_month, positive when later, NULL when missing). |
| gap_review, one interruption per row | loan_id, previous_period, period and missing_months (integer calendar difference minus one). No rows are manufactured for unobserved months. |
| example_timelines, one observed month per example | example (text), period (YYYYMM text), status and exit_code. From Q1 loans through December 2019 take the lowest ID per pattern. payoff means code 01 without observed numeric 03 or higher, recovery means a later 00 after numeric 03 or higher with no coded exit in the interval, sale means code 02 with serious delinquency. Illustrations only. |
| snapshot_fields, one observed loan-month | loan_id, period, status, current_upb, original_principal and first_payment. Origination facts are assumed available by servicing. Status and balance describe a reporting month. Their actual publication dates and historical revisions are unknown. |
| outcome_events, one observed loan-month | loan_id, period, status, exit_code, exit_month and actual_loss. Use subsequent status for evaluation. Keep exit data and later loss revisions out of predictors. The time of first disclosure cannot be inferred from the effective date. |

## Development database

`data/development.duckdb` is the working file from Phase 2 through model selection. It contains physical copies of permitted records and no connection to the full database. All month dates use the first day to represent the whole month. The calendar alone extends to June 2026.

| Object and grain | Columns and handling |
|---|---|
| calendar, one row per calendar month | score_month (date), window_start and window_end (dates one and twelve months later, inclusive), disclosure_through (date fifteen months after scoring, a three-month allowance after the window). role is text. Development runs through September 2022 (`development`), followed by October 2022–December 2023 (`buffer`), calendar 2024 (`test`) and January 2025 onward (`later`). All dates are required. |
| snapshots, one reported loan-month through September 2022 | Same six fields, types and missing rules as snapshot_fields. Includes exit rows for auditing. Use scoring_index to select provisional active cases. |
| events, one observed loan-month through September 2023 | Same six fields as outcome_events plus serious_status (boolean true for numeric status at least 03, false for lower numeric codes, NULL for special or missing codes) and qualifying_exit (boolean true for 02, 03, 09 or 15, otherwise false on the observed row). An absent month provides no evidence of a negative outcome. |
| scoring_index, one loan-month without a coded exit at scoring | loan_id and period from snapshots, window_start, window_end and disclosure_through from calendar. below_90 (boolean) selects known 00–02 statuses for delinquency. Special codes fail that test and NULL stays unknown. balance_review (boolean) flags missing or nonpositive current_upb. Keep flagged records pending review. The dollar population includes loans already seriously overdue. These flags are for selection and review. |
| boundary_changes, one loan and scoring month per changed exit placement | loan_id (text), score_month (date), actual_loss (signed decimal USD or NULL), by_report and by_effective (booleans for whether each date falls in the window). Includes only qualifying exits whose two dates disagree on membership. Sum across loans within one score month only. |

The split is chronological. The same loan can appear at different dates. Use only records available by a scoring date for model inputs. Treat settlement dates, exit details, removal balances, signed loss components and future payment records as outcome or audit data. Do not infer publication dates from calendar dates. A revised release cannot recreate each historical version.

## Proposed modelling table

One record per loan_id and scoring period. All input history ends at that period. Future fields are for training outcomes and evaluation only. Phase 3 will assemble the labels using the approved calendar. The first qualifying status within each window counts even when an earlier episode has resolved.

| Field | Type and unit | Definition |
|---|---|---|
| issue_year | integer year | Use validated origination file year, checked against identifier metadata. Unknown if inconsistent. |
| history_length | integer months | Count observed monthly records through scoring. Flag gaps separately. |
| history_gap | boolean | True when an expected month is absent in the chosen lookback. |
| late_count | integer months | Count numeric statuses 01 or higher in the approved lookback. Flag incomplete windows. |
| worst_status | integer band | Highest numeric status over that history. Unknown if no valid status. |
| balance_change | decimal USD | Current principal minus principal at agreed earlier month. Missing if either is absent. |
| serious_event | binary | For loans below 90 days overdue, 1 if numeric status reaches 03 or higher in the next 12 months. Use 0 for verified event-free follow-up or confirmed earlier payoff. Ambiguous exits and incomplete follow-up stay unknown. |
| exit_event | binary | 1 for exit 02, 03, 09 or 15 with effective exit_month in months 1–12 after scoring. 0 when confirmed absent. Unknown when follow-up cannot establish the outcome. |
| rebuilt_loss | decimal USD | Sum removal_upb, sale_net, accrued_interest, expenses, insurance and other_recovery under the reviewed signs. Missing if required amounts are unknown. |
| window_loss | decimal USD | Reported actual_loss on a qualifying exit in the window. Zero for verified absence of qualifying exit. Missing for unknown outcome or missing applicable loss. |
| exposure_proxy | decimal USD | Extension only. Principal in first observed qualifying serious month. Flag incomplete event histories and nonpositive values. |
| loss_ratio | decimal fraction | Extension only. Associated resolved loss divided by positive exposure_proxy. Unknown for unresolved or ambiguous episodes. Preserve gains and unusual ratios for investigation. |

Before modelling, add exact historical windows, treatment of repeat events and approved rules for nonstandard exits. Only aggregate forecasts across loans at a common scoring date.

## Phase 6 · Planned economic indicators

Freddie Mac manual downloads remain the source of mortgage performance. The FRED API requires a key for the planned retrieval. No economic data has been imported. One proposed source row represents one economic series for one observation period as available in one historical version.

| Proposed column | Type | Meaning |
|---|---|---|
| series_id | text | FRED identifier for unemployment rates, mortgage interest rates, inflation, house price indices or GDP growth. Exact series and geographic coverage remain open. |
| observation_date | date | Period the observation describes. Frequency depends on the series. |
| available_from | date | First date this version could be used, subject to verifying publication and revision timing. |
| value | decimal | Published rate, growth measure or index level. Confirm units, index base, seasonal adjustment and growth calculation for each selected series. |

Keep missing values unknown. At each scoring cutoff, take the latest available observation for each selected series and its then-available version. Never fill earlier dates with later releases. Document any derived growth formulas and missing-data rules before use. Record the number of loans before and after joining to catch duplicate matches.
