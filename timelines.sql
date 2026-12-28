-- Select examples reproducibly from early records, without publishing IDs.
CREATE OR REPLACE TABLE example_timelines AS
WITH early AS (
    SELECT loan_id, period, status, exit_code
    FROM raw_perf
    WHERE source_quarter = 1 AND period < '202001'
), milestones AS (
    SELECT loan_id,
           min(period) FILTER (WHERE try_cast(status AS INTEGER) >= 3) AS serious,
           max(period) FILTER (WHERE status = '00') AS last_current,
           max(exit_code) AS ending
    FROM early
    GROUP BY loan_id
), examples AS (
    SELECT 'payoff' AS example, min(loan_id) AS loan_id FROM milestones
    WHERE ending = '01' AND serious IS NULL
    UNION ALL
    SELECT 'recovery', min(loan_id) FROM milestones
    WHERE last_current > serious AND ending IS NULL
    UNION ALL
    SELECT 'sale', min(loan_id) FROM milestones
    WHERE ending = '02' AND serious IS NOT NULL
)
SELECT example, period, status, exit_code
FROM examples JOIN early USING (loan_id)
ORDER BY example, period;
