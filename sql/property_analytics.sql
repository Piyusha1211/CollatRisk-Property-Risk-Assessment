-- SQLite analytics view; run after the Python ETL has populated property_analytics.
CREATE VIEW IF NOT EXISTS vw_property_risk_data_quality AS
SELECT property_id, city, declared_value_lakh, market_value_lakh,
       valuation_difference_lakh, valuation_difference_pct,
       CASE
         WHEN ownership_match = 0 THEN 'OWNERSHIP_MISMATCH'
         WHEN encumbrance_flag = 1 THEN 'ENCUMBRANCE'
         WHEN documents_complete = 0 THEN 'INCOMPLETE_DOCUMENTATION'
         WHEN data_consistent = 0 THEN 'DATA_INCONSISTENCY'
         ELSE 'NO_FLAG'
       END AS primary_data_risk_flag,
       CASE WHEN last_review_days > 180 THEN 'STALE'
            WHEN last_review_days > 90 THEN 'REVIEW_DUE'
            ELSE 'CURRENT' END AS review_freshness
FROM property_analytics;

-- City-level portfolio summary:
SELECT city, COUNT(*) AS property_count,
       ROUND(AVG(market_value_lakh), 2) AS avg_market_value_lakh,
       SUM(CASE WHEN primary_data_risk_flag <> 'NO_FLAG' THEN 1 ELSE 0 END) AS flagged_property_count
FROM vw_property_risk_data_quality
GROUP BY city
ORDER BY flagged_property_count DESC, property_count DESC;
