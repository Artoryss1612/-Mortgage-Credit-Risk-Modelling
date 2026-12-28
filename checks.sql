-- Failed conversions remain visible through the original text tables.
CREATE VIEW origination AS
SELECT loan_id, try_strptime(first_payment, '%Y%m')::DATE AS first_payment,
       try_cast(original_principal AS DECIMAL(18,2)) AS original_principal
FROM raw_orig;

CREATE VIEW performance AS
SELECT loan_id, strptime(period, '%Y%m')::DATE AS period, status, exit_code,
       try_strptime(exit_month, '%Y%m')::DATE AS exit_month,
       try_cast(current_upb AS DECIMAL(18,2)) AS current_upb,
       try_cast(removal_upb AS DECIMAL(18,2)) AS removal_upb,
       try_cast(sale_net AS DECIMAL(18,2)) AS sale_net,
       try_cast(insurance AS DECIMAL(18,2)) AS insurance,
       try_cast(other_recovery AS DECIMAL(18,2)) AS other_recovery,
       try_cast(expenses AS DECIMAL(18,2)) AS expenses,
       try_cast(accrued_interest AS DECIMAL(18,2)) AS accrued_interest,
       try_cast(actual_loss AS DECIMAL(18,2)) AS actual_loss
FROM raw_perf;

-- A left join keeps every monthly record even if the register has no match.
CREATE VIEW history AS
SELECT p.*, o.first_payment, o.original_principal, o.loan_id IS NULL AS unmatched,
       lag(period) OVER months AS previous_period,
       lag(status) OVER months AS previous_status,
       lead(period) OVER months AS next_period,
       removal_upb + sale_net + insurance + other_recovery + expenses
           + accrued_interest AS rebuilt_loss
FROM performance p LEFT JOIN origination o USING (loan_id)
WINDOW months AS (PARTITION BY p.loan_id ORDER BY period);

-- These are diagnostics. No rows are removed and no forecast labels are created.
CREATE TABLE quality AS
SELECT count(*) AS joined_rows,
       count(DISTINCT loan_id) AS performance_loans,
       min(period)::VARCHAR AS earliest_month, max(period)::VARCHAR AS latest_month,
       count(*) FILTER (WHERE unmatched) AS unmatched_rows,
       (SELECT count(*) FROM origination ANTI JOIN performance USING (loan_id)) AS loans_without_history,
       (SELECT count(*) FROM origination WHERE first_payment IS NULL OR
          original_principal IS NULL OR original_principal <= 0) AS suspect_originations,
       count(*) FILTER (WHERE current_upb IS NULL OR current_upb < 0) AS suspect_balances,
       count(*) FILTER (WHERE date_diff('month', previous_period, period) > 1) AS gaps,
       count(*) FILTER (WHERE status IS NULL OR
           NOT regexp_full_match(status, '[0-9]{2}|RA|XX')) AS unexpected_status,
       count(*) FILTER (WHERE status <> previous_status AND
           date_diff('month', previous_period, period) = 1) AS status_changes,
       count(*) FILTER (WHERE exit_code IS NOT NULL AND
           exit_code NOT IN ('01','02','03','09','15','16','96')) AS unexpected_exits,
       count(*) FILTER (WHERE exit_code IS NOT NULL AND next_period IS NOT NULL) AS nonfinal_exits,
       count(*) FILTER (WHERE exit_code IS NOT NULL AND
           exit_month IS DISTINCT FROM period) AS exit_date_review,
       count(*) FILTER (WHERE exit_code IN ('02','03','09','15')) AS candidate_exits,
       count(*) FILTER (WHERE exit_code IN ('02','03','09','15')
           AND actual_loss IS NULL) AS unknown_losses,
       count(*) FILTER (WHERE exit_code IN ('02','03','09','15')
           AND actual_loss IS NOT NULL AND rebuilt_loss IS NULL) AS incomplete_components,
       count(*) FILTER (WHERE exit_code IN ('02','03','09','15')
           AND actual_loss = rebuilt_loss) AS matched_losses,
       count(*) FILTER (WHERE exit_code IN ('02','03','09','15')
           AND actual_loss <> rebuilt_loss) AS differing_losses
FROM history;
