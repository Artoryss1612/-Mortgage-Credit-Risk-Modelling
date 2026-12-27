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
