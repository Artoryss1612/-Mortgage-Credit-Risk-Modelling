-- The calendar contains dates only. Its source is the verified import report.
CREATE TABLE calendar AS
WITH bounds AS (
    SELECT month::DATE AS score_month,
           (month + INTERVAL 1 MONTH)::DATE AS window_start,
           (month + INTERVAL 12 MONTH)::DATE AS window_end,
           (month + INTERVAL 15 MONTH)::DATE AS disclosure_through
    FROM full_data.quality,
         LATERAL generate_series(earliest_month::DATE, latest_month::DATE,
                                 INTERVAL 1 MONTH) AS dates(month)
)
SELECT *,
       CASE WHEN disclosure_through < DATE '2024-01-01' THEN 'development'
            WHEN score_month < DATE '2024-01-01' THEN 'buffer'
            WHEN score_month < DATE '2025-01-01' THEN 'test'
            ELSE 'later' END AS role
FROM bounds;

-- Copy only permitted reporting months. No permanent dependency on the full file.
CREATE TABLE snapshots AS
SELECT s.*
FROM full_data.snapshot_fields s
JOIN calendar c ON s.period = c.score_month
WHERE c.role = 'development';

-- Record observed events separately. Unknown and nonnumeric statuses stay unknown.
CREATE TABLE events AS
SELECT e.*,
       try_cast(e.status AS INTEGER) >= 3 AS serious_status,
       coalesce(e.exit_code IN ('02','03','09','15'), false) AS qualifying_exit
FROM full_data.outcome_events e
WHERE e.period <= (SELECT max(window_end) FROM calendar WHERE role = 'development');

-- Eligibility is separate from predictors. Preserve unusual balances for review.
CREATE VIEW scoring_index AS
SELECT s.loan_id, s.period, c.window_start, c.window_end, c.disclosure_through,
       s.status IN ('00','01','02') AS below_90,
       s.current_upb IS NULL OR s.current_upb <= 0 AS balance_review
FROM snapshots s JOIN events e USING (loan_id, period)
JOIN calendar c ON s.period = c.score_month
WHERE e.exit_code IS NULL;

-- Count changes at the loan-window level. A single exit can affect several scores.
-- Limit the comparison to exits with both dates in the observable period.
CREATE VIEW boundary_changes AS
WITH flagged AS (
    SELECT * FROM events WHERE qualifying_exit AND exit_month <> period
), placements AS (
    SELECT f.loan_id, s.period AS score_month, f.actual_loss,
           f.period BETWEEN s.window_start AND s.window_end AS by_report,
           f.exit_month BETWEEN s.window_start AND s.window_end AS by_effective
    FROM flagged f JOIN scoring_index s ON s.loan_id = f.loan_id
)
SELECT * FROM placements WHERE by_report <> by_effective;
