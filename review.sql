-- Rebuild the exception lists without dropping or changing the original rows.
CREATE OR REPLACE TABLE exit_review AS
SELECT loan_id, period, exit_month, exit_code,
       date_diff('month', period, exit_month) AS month_shift
FROM performance
WHERE exit_code IS NOT NULL AND exit_month IS DISTINCT FROM period;

CREATE OR REPLACE TABLE gap_review AS
WITH ordered AS (
    SELECT loan_id, period,
           lag(period) OVER (PARTITION BY loan_id ORDER BY period) AS previous_period
    FROM performance
)
SELECT *, date_diff('month', previous_period, period) - 1 AS missing_months
FROM ordered
WHERE date_diff('month', previous_period, period) > 1;

-- Use the last observed month as a provisional cutoff for the disclosure check.
CREATE OR REPLACE VIEW loss_reasons AS
SELECT l.loan_id, p.period, p.exit_code, p.exit_month, l.settlement_month,
       CASE WHEN l.settlement_month IS NOT NULL THEN 'defect'
            WHEN date_diff('month', p.exit_month, q.latest_month::DATE) BETWEEN 0 AND 2
                THEN 'recent'
            ELSE 'unresolved' END AS reason
FROM loss_review l
JOIN performance p ON p.loan_id = l.loan_id
    AND p.period = strptime(l.period, '%Y%m')::DATE
CROSS JOIN quality q
WHERE p.actual_loss IS NULL AND p.exit_code IN ('02','03','09','15');

-- This is a field boundary only. The release may contain later revisions.
CREATE OR REPLACE VIEW snapshot_fields AS
SELECT p.loan_id, p.period, p.status, p.current_upb,
       o.original_principal, o.first_payment
FROM performance p LEFT JOIN origination o USING (loan_id);

-- Keep both time axes. An effective date does not tell us when a loss was known.
CREATE OR REPLACE VIEW outcome_events AS
SELECT loan_id, period, status, exit_code, exit_month, actual_loss
FROM performance;
