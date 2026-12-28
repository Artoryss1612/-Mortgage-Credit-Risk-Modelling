# Mortgage credit risk project log

**Finding → Evidence → Recommended action → Measurement of success**

Explain what happened, compare it with a relevant baseline, recommend an action and specify how to check its benefit against its cost. Predictive patterns alone do not establish causes.

## Step 1: Define the business questions and write the plan  —  Phase 0, 2026-12-25

**What we did:** Checked the workspace and Freddie Mac's [dataset page](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) and [user guide](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf). Wrote README.md first and opened this log.

**Why:** The project needs to explain both repayment risk and financial losses. People can catch up on payments. Loans that close today may have fallen behind long ago. Using the same set of loans for both questions could give misleading forecasts.

**How it works:** This was a planning step without model code. We chose a monthly snapshot as a proposed starting point. We would freeze the information available then, follow later repayment status and separately link qualifying loan exits to their recorded losses. The README keeps exposure and recovery modelling as a later extension until the available histories can support it.

**Results:** The workspace listing showed work and outputs. The guide confirmed that the monthly records include principal, repayment status and a conditional Actual Loss field. The README sets out a deliverable and check for each phase. No loan-level results exist yet.

**Problems and fixes:** No execution errors. We addressed the risk of confusing a missing loss with a zero by planning a separate coverage check.

**Concepts to know:** A snapshot captures what was known at one point in time. A forecast window is the future period we want to predict. A baseline is a simple method used to judge whether a more complex one adds value.

**Check yourself:** Why could a mortgage be seriously overdue without creating a recorded loss that year? Why would we keep later recoveries out of the model inputs?

## Step 2: Document the planned fields and verify the plan  —  Phase 0, 2026-12-25

**What we did:** Created DATASET.md for the proposed source and modelling tables. Checked the local document links and phase sequence. Prepared matching copies for review in outputs.

**Why:** A balance measured when a borrower falls behind can differ from the balance when a property is sold. Separating these fields prevents mistakes in the loss calculation.

**How it works:** We mapped each planned field to its meaning and marked unknowns for inspection. These PowerShell checks verify document structure.

- `$content = Get-Content -LiteralPath $file -Raw -Encoding UTF8` reads one document as text.
- `Test-Path -LiteralPath $link.Groups[1].Value` checks whether a referenced Markdown file exists.
- `Select-String -Path README.md -Pattern '^## Phase'` lists phase headings so we can check their order.

**Results:** The checks listed README.md, DATASET.md and PROJECT_LOG.md with no missing local targets. The headings ran from Phase 0 through Phase 9 in order. File contents and field coverage in the source data remain untested.

**Problems and fixes:** None.

**Concepts to know:** A data dictionary explains each field and its units. A proxy is an observable quantity used to approximate something we cannot measure exactly.

**Check yourself:** Which balance would you use to study exposure when a borrower first falls seriously behind? Why could replacing missing losses with zero understate risk?

## Step 3: Plan the Phase 6 economic data extension  —  Phase 0, 2026-12-26

**What we did:** Added the agreed Phase 6 experiment to the README and recorded the planned inputs in DATASET.md.

| Data | Source | API key required? |
|---|---|---|
| Mortgage performance | Freddie Mac manual downloads | No for manual downloads |
| Unemployment rates | FRED API | Yes |
| Mortgage interest rates | FRED API | Yes |
| Inflation | FRED API | Yes |
| House price indices | FRED API | Yes |
| GDP growth | FRED API | Yes |

**Why:** We want to learn whether economic conditions improve forecasts beyond what the mortgage histories already tell us. Waiting until Phase 6 gives us an earlier model to compare against.

**How it works:** Keep Freddie Mac as the source of mortgage outcomes. In Phase 6, retrieve the economic series from Federal Reserve Economic Data (FRED). For each historical forecast, use only values published by that date, including the version available then. For example, if a quarter has ended but its GDP estimate is still unpublished, use the last available release. Test each group separately and then together on the same loans and validation dates as the mortgage-only model.

**Results:** The extension is scheduled. No API requests or modelling runs were made. We will compare probability calibration, missed serious delinquencies and monthly dollar errors against the extra work of maintaining the data feed. Keep the final test period sealed until Phase 7.

**Problems and fixes:** None.

**Concepts to know:** A vintage is the version of an economic observation available on a particular date. Using later revisions in an earlier forecast would introduce data leakage, giving the model information it could not have known. Better predictions alone would not establish that economic changes caused defaults.

**Check yourself:** Why might a GDP figure be unavailable even after the quarter ends? How would you tell whether adding economic data improved loss forecasts?

## Step 4: Protect local project files  —  Phase 0, 2026-12-26

**What we did:** Added the global instruction to check for a missing project-root `.gitignore` around Phase 0 and on resumption. Created the missing file for this project.

**Why:** Keep local FRED credentials, mortgage data and generated files out of routine Git commits while allowing a blank configuration example to be shared.

**How it works:** Git checks untracked paths against patterns in order.

- `.env` excludes the local credentials file.
- `.env.*` also excludes variants such as `.env.local`.
- `!.env.example` lets the example template be tracked.
- `/data/raw/` excludes the project's raw downloads.

**Results:** Verified the saved global rule. In a temporary Git repository, git check-ignore matched .env, .env.local and data/raw/sample.csv. The exception allowed .env.example and README.md remained trackable.

**Problems and fixes:** None.

**Concepts to know:** An untracked file is a file Git has not added to its index. Ignore rules do not remove files already tracked by Git.

**Check yourself:** Why should the example file contain only placeholders?

## Step 5: Review the plan and restore local file protection  —  Phase 0, 2026-12-26

**What we did:** Reviewed the plan, dictionary and log before Phase 1. The local AGENTS.md was empty, so we used the instructions supplied in the conversation. Restored the missing root .gitignore.

**Why:** Git listed .env as untracked. We want credentials and private downloads excluded before any data arrives.

**How it works:** These checks inspect the current project directly.

- `Test-Path .gitignore` checks whether the file exists.
- `git check-ignore -v .env .env.local .env.example data/raw/sample.csv outputs/report.html` shows which rules apply to these example paths. The leading exclamation mark allows the example configuration.
- `git status -sb` shows the branch and outstanding files.

**Results:** Git ignored the local environment files, data and output examples while allowing .env.example. The nguyen branch had no commits. No downloads, imports or modelling took place.

**Problems and fixes:** The protection described in Step 4 was missing here. We restored it and checked the rules in this repository.

**Concepts to know:** A commit records a version of selected files. Documents can exist locally without having been committed.

**Check yourself:** Why check Git's current behaviour even when a previous log records a successful test?

## Step 6: Understand mortgage tables and keys  —  Phase 1, 2026-12-26

**What we did:** Saved the outstanding Phase 0 checkpoint, updated the README and practised connecting origination and monthly performance records on paper.

**Why:** Counting payment records as mortgages would give longer histories more weight. Start each calculation by naming what a row represents.

**How it works:** Think of a loan register and a monthly diary. The register should list each loan ID once. The diary can repeat that ID across months. Within a single release, check whether the loan ID and reporting month together identify a unique entry. Start with the diary and look up each loan in the register. Keep unmatched entries visible for review. If a register entry appears twice, each matching diary row can be copied twice. Check both the row count and the matches.

**Results:** Git verified the planning commit `be31643`. The lesson identified proposed keys for both tables. We have yet to test them on Freddie Mac data. No data was imported or analysed.

**Problems and fixes:** The sandbox blocked Git from creating its index lock. Retrying with permission allowed Git to stage the planning files and save the checkpoint.

**Concepts to know:** Grain means what a row represents. A primary key uniquely identifies a row. A composite key uses several columns together. A foreign key links a row to a record in another table. A join combines matching records. A left join keeps every row from the starting table.

**Check yourself:** Why can a loan ID repeat in monthly performance? If every monthly row survives a left join, how could a missing origination record still go unnoticed?

## Step 7: Prepare the annual sample download  —  Phase 1, 2026-12-26

**What we did:** Checked the [official download page](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) and [user guide](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf). Created data/raw and updated README.md and DATASET.md with the expected file pair and import checks.

**Why:** The annual sample gives us a manageable way to practise joining loan records to their payment histories. A mortgage can keep generating monthly records long after its origination year. We need the actual reporting cutoff to know how far we can follow it.

**How it works:** The files have no column names at the top. Each vertical bar separates neighbouring fields. Two adjacent bars mark an empty field. Removing it could shift every later value into the wrong column. We will match the column order to the release documentation before importing.

- `Test-Path data/raw` confirms that the download folder exists.
- `git check-ignore -v data/raw/sample_2015.zip .env .env.example` tests the rules using an example path without downloading anything.
- `Get-ChildItem data/raw -File | Measure-Object` counts files ready for inspection.

**Results:** The folder exists and contained 0 files. Git matched the sample path and local credentials to ignore rules and left the example configuration trackable. No loan records have been checked. The actual release, permitted use and cutoff still need confirmation at download.

**Problems and fixes:** No errors. Clarity requires registration and sign-in. The public guide lets us prepare the import checks while access is pending.

**Concepts to know:** A delimiter separates fields in a text record. A mortgage vintage groups loans by when they originated. A reporting cutoff tells us how recently their performance has been observed.

**Check yourself:** Why might a mortgage from an older sample have recent monthly records? What could go wrong if we used the first line as column names?

## Step 8: Set up Python and verify the source layout  —  Phase 1, 2026-12-26

**What we did:** Confirmed the 2015 pilot and Python with DuckDB. Created an isolated environment, pinned DuckDB in requirements.txt, extended Git exclusions and inspected Freddie Mac's [official headers](https://www.freddiemac.com/fmac-resources/research/docs/file_headers_july_2026.zip).

**Why:** A loan identifier appears in different positions in the two files. Guessing its position could leave every mortgage unmatched.

**How it works:**

- `python -m venv .venv` creates a private Python environment for this project.
- `duckdb.connect().execute('select version()').fetchone()` runs a database query and retrieves its single result.
- `len(z.read(n).split(b'|'))` counts the fields in each archived header by splitting at vertical bars.

**Results:** Python 3.14.2 ran DuckDB v2.0.1. The July 2026 headers contain 31 origination and 35 performance fields. LOAN IDENTIFIER is field 20 and field 1 respectively. These are header checks only. The sample ZIP was absent.

**Problems and fixes:** The sandbox blocked the package download, so we retried with approved network access. The web reader could not open the header ZIP, so we downloaded it from Freddie Mac and read it locally. Calling fetchone on a DuckDB relation failed. Using a database connection's execute method first fixed the query.

**Concepts to know:** A pinned dependency records the exact library version. A schema specifies column names and types.

**Check yourself:** Why would looking in the first field of both files break the join?

## Step 9: Build and test the sample importer  —  Phase 1, 2026-12-26

**What we did:** Added phase1.py, checks.sql and test_phase1.py. Python checks the ZIP and selects the required fields. DuckDB builds loan histories and a quality report. Tests create temporary cases separately from the private data folder.

**Why:** An extra origination match can duplicate a monthly balance. A missing match can hide a loan if we only retain matched pairs. We check uniqueness before joining and count missing matches afterwards.

**How it works:**

- `if len(parts) != width:` stops on an unexpected field count. It cannot detect reordered columns of the same width.
- `HAVING count(*) > 1 OR {invalid}` finds key groups that are repeated or invalid. Python supplies the relevant checks for each table.
- `FROM performance p LEFT JOIN origination o USING (loan_id)` keeps every monthly row and attaches the matching loan.
- `lag(period) OVER months AS previous_period` looks up the previous observed month for the same loan, allowing us to detect gaps.
- `pending.replace(destination)` replaces the working database only after a successful build.

**Results:** Python's unittest runner passed all 3 tests, covering joins, missing losses, signed gains, gaps, invalid keys and failed refreshes. pip check found no broken requirements. These are software checks only.

**Problems and fixes:** The importer stopped with a missing-file message. The archive historical_data_2015.zip in Downloads contains 4 quarterly ZIPs. It is a different product from the annual sample, so we left it untouched and requested the Sample download.

**Concepts to know:** A view is a saved query. A regression test checks that future changes preserve a behaviour we rely on. Loss reconciliation compares the reported amount with the sum of its signed components.

**Check yourself:** Why do we need to count unmatched loans even when the join preserves the row count? Why is the full historical archive unsuitable for testing the annual sample layout directly?

## Step 10: Switch to the full 2015 Standard archive  —  Phase 1, 2026-12-26

**What we did:** Changed phase1.py and test_phase1.py to use the full year at the user's request. Inspected all quarterly archives and extended the temporary test cases.

**Why:** Each quarter supplies its own mortgage register and monthly history. Stacking matching files builds the year. Joining the two resulting tables attaches mortgage details to each monthly record. A duplicate could cross a quarter boundary, so we check keys across the entire year.

**How it works:**

- `for quarter in range(1, 5):` looks for every quarter, including the fourth.
- `while block := source.read(4 * 1024 * 1024):` reads a manageable block of bytes at a time.
- `count += block.count(b"\n")` counts source line endings independently of DuckDB. The importer separately handles a last line without a newline.
- `validate_keys(db, kind)` checks the combined data before joining.

**Results:** The archive contained 4 quarterly ZIPs. Each first origination row had 31 fields and each first performance row had 35. All 5 automated tests passed, including missing quarters, cross-quarter duplicates and malformed lines. The first quarter loaded 365,427 origination records and 26,584,087 performance records.

**Problems and fixes:** The previous Downloads path returned FileNotFoundError. The archive was already in data/raw, so we read it there. The earlier sample importer could only open a single pair of files. The full-year importer reads each pair inside its quarterly ZIP.

**Concepts to know:** Stacking puts records with the same structure underneath each other. A join matches records by key and adds columns. Source quarter identifies the folder of origin, independent of the payment month.

**Check yourself:** Why could a quarterly key check pass while the annual check fails? Why should we compare performance rows before and after joining?

## Step 11: Verify the full-year join and reconcile losses  —  Phase 1, 2026-12-26

**What we did:** Ran the annual import with the existing .venv, reopened the saved database read-only, checked its report against the JSON copy, and updated README.md and DATASET.md.

**Why:** A correct row count alone could still hide unmatched or misassigned loans. We verified source quarters and checked missing amounts separately from arithmetic errors.

**How it works:**

- `SELECT count(*) FROM quality` would count summaries. To count loans we used `count(DISTINCT loan_id)` on the joined records instead.
- `WHERE p.source_quarter<>o.source_quarter` identifies performance rows matched to a different quarterly register.
- `sign(date_diff('month',period,exit_month))` distinguishes effective exits before and after the reporting month.
- `AND actual_loss = rebuilt_loss` counts exact matches when both dollar amounts are available.

**Results:** All quarterly counts agreed with the saved report. The join retained all 103,325,304 monthly records across 1,474,376 unique mortgages, with 0 unmatched rows and 0 cross-quarter mismatches. Observations run from January 2015 through June 2026. We found 18 gaps between observed months. Of 1,868 exit-date differences, 14 effective dates were earlier and 1,854 later than the reporting month.

Of 3,513 candidate exits, 3,441 reported amounts matched the rebuilt amounts exactly. The 72 unknown amounts comprise 26 for code 02, 7 for 03, 34 for 09 and 5 for 15. Keep these unknown. Review the flagged histories before labelling future outcomes. Success means accounting for each flag without losing rows or assigning unknown losses a zero value.

**Problems and fixes:** The Windows default text encoding failed to read the README. Reading it as UTF-8 fixed the documentation update. A process lookup could not see the running interpreter, so we verified completion from the import's exit status and saved reports. No records were dropped. The causes of the date differences and missing losses remain unverified.

**Concepts to know:** An effective date describes when an event takes effect. A reporting date identifies the observation that records it. A difference matters when the dates fall on opposite sides of a forecast boundary.

**Check yourself:** Why does perfect reconciliation of reported amounts leave total losses uncertain? Which dates could move an exit into a different forecast window?

## Step 12: Explain blank losses, exit dates and gaps  —  Phase 1, 2026-12-27

**What we did:** Added audit_loss.py, review.sql and review.py. Compared the exact source records against the [Freddie Mac guide, pages 13 and 16](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf). Stored private lists of flags and checked the counts against the original report.

**Why:** A loss can be inapplicable or still awaiting publication. Assigning zero to either would claim knowledge we do not have. An exit can also have different effective and reporting months.

**How it works:**

- `fields[6].strip().decode() or None` reads the seventh field, the settlement month, and keeps a blank missing. Python starts numbering at zero.
- `date_diff('month', period, exit_month) AS month_shift` measures the signed difference in months.
- `date_diff('month', previous_period, period) - 1 AS missing_months` counts unobserved months between successive reports.
- `if actual != expected:` stops publication if the review misses any flags.

**Results:** All 72 blanks matched the source. A settlement date makes 39 loss amounts inapplicable. The other 33 exits occurred in April–June 2026, consistent with delayed disclosure using June as the provisional cutoff. Keep both groups separate from known zeroes. The 18 gaps affect 18 mortgages and span 85 missing months in total, with a longest gap of 23 months. No payment status was inferred.

**Problems and fixes:** None. All 5 existing tests passed. Freddie Mac describes a reporting-cycle change beginning October 2025. The timing can help explain differences, but it cannot establish why any individual record differs.

**Concepts to know:** A disclosure delay is the wait between an event and publication of its result. A gap counts an interruption, which can last several months.

**Check yourself:** Why might a later release resolve only some blank amounts? Why would filling all gaps with current payments be risky?

## Step 13: Trace different outcomes and separate monthly fields  —  Phase 1, 2026-12-27

**What we did:** Added timelines.sql and extended the review scripts. Checked the exit types behind the date flags and created separate snapshot and outcome views. Updated README.md and DATASET.md.

**Why:** A mortgage can become seriously late and later recover. We need a record of when it fell behind and a separate check for any later loss. Restricting the snapshot columns helps prevent accidental use of future information.

**How it works:**

- `WHERE source_quarter = 1 AND period < '202001'` restricts illustrative histories to early observations.
- `WHERE last_current > serious AND ending IS NULL` finds a return to status 00 after serious delinquency without a coded exit in the example period.
- `SELECT p.loan_id, p.period, p.status, p.current_upb,` starts an explicit list of snapshot fields. Only original principal and first payment are added from origination.
- `SELECT loan_id, period, status, exit_code, exit_month, actual_loss` keeps the outcome records available separately for later evaluation.

**Results:** Both views contain 103,325,304 rows. The payoff example ended with code 01 in October 2016. The recovery example reached 03 in November 2016 and returned to 00 in March 2017. The sale example reached 03 in October 2016 and exited with 02 in June 2017. These examples illustrate possible paths, not their frequency.

Only 20 of the 1,868 exit differences involved candidate loss codes (4 third-party sales and 16 short sales or charge-offs). The other 1,848 were 1,828 payoffs or maturities and 20 defect exits. All 1,828 payoff differences appeared from October 2025 onwards. Preserve both dates and check window boundaries when the outcome definition is approved.

**Problems and fixes:** None. Both views still contain all dates. They do not yet isolate the final test period or recreate historical publication dates.

**Concepts to know:** A snapshot describes one loan at one point in time. Leakage occurs when a prediction uses information unavailable then. Separating columns helps, but date restrictions are also needed.

**Check yourself:** How could a loan reach status 03 without a sale? Why keep the reporting month alongside the effective exit month?

## Step 14: Document how missing losses and date flags are classified  —  Phase 1, 2026-12-27

**What we did:** Rechecked review.sql and the private database read-only. Added the classification procedure and the purpose of the date flags to this log, using the [Freddie Mac guide, page 13](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf).

**Why:** The user should be able to reproduce the 39 and 33 counts and explain why a date difference matters to a forecast.

**How it works:** Start with candidate exits coded 02, 03, 09 or 15 whose Actual Loss is NULL. Apply the conditions below in order.

- `WHEN l.settlement_month IS NOT NULL THEN 'defect'` gives priority to the populated underwriting or major servicing defect settlement field. Freddie Mac makes Actual Loss inapplicable under this rule. This does not reveal the specific defect or settlement terms.
- `WHEN date_diff('month', p.exit_month, q.latest_month::DATE) BETWEEN 0 AND 2` identifies exits in the latest observed month or the two preceding months.
- `THEN 'recent' ELSE 'unresolved'` labels those recent exits as consistent with delayed disclosure and keeps any remaining case open for investigation.
- `WHERE exit_code IS NOT NULL AND exit_month IS DISTINCT FROM period` separately finds coded exits whose effective month differs from the reporting month or is missing.

The latest observed month is June 2026. Using it provisionally as the cutoff makes April, May and June the recent window. The guide says losses for recent dispositions are withheld, but the archive's official cutoff still needs independent confirmation. Therefore recent is evidence consistent with a delay, not a verified explanation for every individual blank.

**Results:** The read-only queries returned 39 defect cases and 33 recent cases. The date comparison returned 1,868 flags among 1,143,170 coded exit records. These comprise 1,828 payoffs or maturities, 4 third-party sales, 16 short sales or charge-offs and 20 defect exits. Effective dates were earlier in 14 cases and later in 1,854.

**Finding → Evidence → Recommended action → Measurement of success:** The 1,868 flags identify differing time references, not proven errors. Only 20 involve candidate loss exits. Retain both dates and use them to check event placement at forecast boundaries. For an illustrative December reporting month with a January effective exit, the selected date determines which year's window receives the event. Once the outcome rule is approved, measure how many events and dollars change windows under the alternative date. Success means consistent, documented event placement without duplicate or omitted exits. No numerical boundary comparison has been run yet.

**Problems and fixes:** None. Neither missing-loss classification establishes a zero loss. The 20 code-96 date flags are a separate group from the 39 missing candidate losses with settlement dates.

**Concepts to know:** A quality flag selects a record for review without establishing that it is wrong. A forecast boundary is the start or end of the future period being evaluated.

**Check yourself:** Which source field supports the defect classification? How could a December reporting month and January exit month affect a 12-month forecast?

<a id="phase-1-split"></a>

## Step 15: Reserve 2024 and isolate development data  —  Phase 1, 2026-12-27

**What we did:** Recorded the approved 90-day and signed exit-loss definitions. Added split.sql and split.py to build a standalone development database. Confirmed that [Freddie Mac's dataset page](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) gives June 30, 2026 as the performance cutoff. That matches the last month observed. The [guide](https://www.freddiemac.com/fmac-resources/research/pdf/user_guide.pdf) identifies Release 48, October 2026. The ZIP itself has no verified release label.

**Why:** December 2022 forecasts would use outcomes through December 2023. Waiting for recent loss disclosures could then take us into the test year. We allowed three extra months for both forecasts so they can be compared on the same calendar. This buffer cannot reconstruct past releases or guarantee that later revisions were already known.

**How it works:**

- `(month + INTERVAL 1 MONTH)::DATE AS window_start` excludes the scoring month itself.
- `(month + INTERVAL 12 MONTH)::DATE AS window_end` includes the twelfth month.
- `WHEN disclosure_through < DATE '2024-01-01' THEN 'development'` reserves time for disclosure before any test score.
- `try_cast(e.status AS INTEGER) >= 3 AS serious_status` identifies an observed status of 90 days or more. Nonnumeric codes remain unknown.
- `f.exit_month BETWEEN s.window_start AND s.window_end AS by_effective` places losses using the effective month. The reporting month is retained for comparison.

**Results:** The 93 development scoring months run from January 2015 to September 2022. The next 15 months are a scoring buffer. January–December 2024 are reserved for the final test. The 18 later months remain outside development. The development file contains 85,811,656 snapshots and 90,988,797 observations for checking outcomes through September 2023. Its calendar includes future dates but no future loan records. Of 84,783,994 loan-months without a coded exit, 84,279,259 have status 00–02. Four balances need review. We preserved them.

**Finding → Evidence → Recommended action → Measurement of success**

Changing from reporting to effective dates moved 49 development loan-window entries out of their windows across 14 loans. Their signed amounts sum to $1,324,142.01 across overlapping forecasts. This sum counts some loans repeatedly and cannot be interpreted as a unique portfolio loss. Use the approved effective date and check each loan once per scoring month. A loss in month 12 belongs in the window and one in month 13 falls outside it.

**Problems and fixes:** None. The standalone file reopened without the full archive. Monthly counts matched the source for both date ranges.

**Concepts to know:** A holdout is a set of cases reserved for a final evaluation. The scoring buffer prevents development outcomes and their assumed reporting allowance from overlapping the test period. The same mortgage can still appear at different dates.

**Check yourself:** Why does development scoring stop in September 2022? Why is the sum across changed windows different from the sum across individual loans?

## Step 16: Verify the Phase 1 checkpoint  —  Phase 1, 2026-12-27

**What we did:** Added test_split.py, ran the full suite and independently checked the standalone tables and exit placements. Updated the plan, quality report and dictionary. Kept private data, the virtual environment and credentials out of Git.

**Why:** Date boundaries can silently move a loss to the wrong year. The final test must remain separate even if a new release is too short or the build fails.

**How it works:**

- `date_diff('month',s.period,x.exit_month) between 1 and 12` checks the effective date by counting month offsets independently of the stored start and end dates.
- `SELECT count(*) FROM snapshots WHERE period >= DATE '2024-01-01'` checks for test or later records in the development snapshots.
- `with self.assertRaisesRegex(ValueError, "Insufficient"):` expects a shortened release to fail. The test then reopens the previous development database.
- `git diff --cached --check` checks the proposed commit for whitespace problems.

**Results:** All 7 tests passed. The independent query reproduced the 49 changed windows across 14 loans and the same signed amount. There were 0 snapshots from 2024 onwards. The latest development event and effective exit months were both September 2023. All 12 reserved reporting months exist in the source. The last test score covers January–December 2025 with disclosure allowance through March 2026. The source contains no unresolved blank-loss classifications under our checks.

**Problems and fixes:** Git flagged trailing whitespace in Step 15. Removed it. The source still contains historical revisions and four active-candidate balances require review. No flagged observations were deleted. The next phase uses only the development database.

**Concepts to know:** A boundary test checks the last included and first excluded values. An independent check calculates the same quantity a different way to catch a shared implementation mistake.

**Check yourself:** If a sale is reported in month 12 but takes effect in month 13, which window includes it? Why can the development calendar show 2024 dates without exposing 2024 loan outcomes?
