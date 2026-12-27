# Freddie Mac data dictionary · Phase 0

[Project plan](README.md) · [Official source](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) · [Standard dataset guide](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf)

This is the proposed minimum selection from the Standard sample. No files have been imported. Names below are readable aliases. Exact headers, storage formats, release, years, blank encodings, precision, availability dates and counts remain unverified. Confirm the matching layout before use and document every additional column before importing it. All money is in US dollars. Preserve original signs and text codes. Unknown amounts stay missing.

## Origination file

One row describes a mortgage when issued. Use this file as a loan register. Check uniqueness before joining.

| Planned field | Type | Meaning and handling |
|---|---|---|
| loan_id | text | Freddie Mac loan identifier. Preserve leading zeros. Missing or duplicate keys require review. |
| first_payment | month YYYYMM | Month the first scheduled payment was due. Invalid or absent dates stay unknown. |
| original_principal | decimal USD | Initial unpaid principal as published, subject to rounding. Flag missing or nonpositive amounts. |

## Monthly performance file

One row describes a loan in a reporting month. Check the pair of loan ID and period for duplicates. Missing months do not imply timely payments.

| Planned field | Type | Meaning and handling |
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

## Proposed modelling table

One record per loan_id and scoring period. All history ends at that period. Future fields are for training outcomes and evaluation only. Window lengths and thresholds require confirmation.

| Field | Type and unit | Definition |
|---|---|---|
| issue_year | integer year | Use validated origination file year, checked against identifier metadata. Unknown if inconsistent. |
| history_length | integer months | Count observed monthly records through scoring. Flag gaps separately. |
| history_gap | boolean | True when an expected month is absent in the chosen lookback. |
| late_count | integer months | Count numeric statuses 01 or higher in the approved lookback. Flag incomplete windows. |
| worst_status | integer band | Highest numeric status over that history. Unknown if no valid status. |
| balance_change | decimal USD | Current principal minus principal at agreed earlier month. Missing if either is absent. |
| serious_event | binary | For loans below 90 days overdue, 1 if numeric status reaches 03 or higher in the next 12 months. Use 0 for verified event-free follow-up or confirmed earlier payoff. Ambiguous exits and incomplete follow-up stay unknown. |
| exit_event | binary | 1 for exit 02, 03, 09 or 15 in the next 12 months. 0 when confirmed absent. Unknown when follow-up cannot establish the outcome. |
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
