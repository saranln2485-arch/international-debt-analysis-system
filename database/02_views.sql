-- =====================================================================
-- Reusable views — built on top of 01_schema.sql
-- Used by database/03_queries.sql (query 25) and by the Streamlit
-- dashboard (app/queries.py) so the "which countries count as a
-- country" and "what's the total per country" logic lives in one place.
-- =====================================================================
USE international_debt_db;

DROP VIEW IF EXISTS vw_country_debt_category;
DROP VIEW IF EXISTS vw_top10_countries_by_debt;
DROP VIEW IF EXISTS vw_indicator_totals;
DROP VIEW IF EXISTS vw_country_totals;

-- Total debt per real country (aggregates like "South Asia" excluded).
CREATE VIEW vw_country_totals AS
SELECT
    c.country_id,
    c.country_name,
    SUM(d.debt) AS total_debt,
    COUNT(DISTINCT d.indicator_id) AS indicator_count
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
WHERE c.entity_type = 'Country'
GROUP BY c.country_id, c.country_name;

-- Total debt per indicator, across all countries and aggregates.
CREATE VIEW vw_indicator_totals AS
SELECT
    i.indicator_id,
    i.indicator_name,
    SUM(d.debt) AS total_debt,
    COUNT(DISTINCT d.country_id) AS country_count
FROM debt_records d
JOIN indicators i ON i.indicator_id = d.indicator_id
GROUP BY i.indicator_id, i.indicator_name;

-- SQL question 25: "Create a view for the top 10 countries with highest debt."
CREATE VIEW vw_top10_countries_by_debt AS
SELECT country_name, total_debt
FROM vw_country_totals
ORDER BY total_debt DESC
LIMIT 10;

-- Bonus (reused by SQL question 26 and the dashboard): quartile-based
-- High / Medium / Low debt tiering per country.
CREATE VIEW vw_country_debt_category AS
SELECT
    country_name,
    total_debt,
    CASE
        WHEN qtile = 4 THEN 'High Debt'
        WHEN qtile = 1 THEN 'Low Debt'
        ELSE 'Medium Debt'
    END AS debt_category
FROM (
    SELECT
        country_name,
        total_debt,
        NTILE(4) OVER (ORDER BY total_debt) AS qtile
    FROM vw_country_totals
) ranked;
