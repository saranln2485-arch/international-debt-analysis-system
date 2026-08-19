-- =====================================================================
-- 30 SQL Analytical Queries — International Debt Analysis
-- Run after 01_schema.sql, 02_views.sql, and scripts/load_to_mysql.py
-- have created and populated the schema.
--
-- Every query is written against the normalized schema:
--   countries(country_id, country_code, country_name, entity_type)
--   indicators(indicator_id, indicator_code, indicator_name)
--   debt_records(debt_id, country_id, indicator_id, debt)
--
-- Country-level queries filter entity_type = 'Country' to exclude the
-- regional/income-group roll-ups the World Bank export mixes in (e.g.
-- "South Asia", "IDA only") — see scripts/clean_data.py for details.
-- =====================================================================
USE international_debt_db;

-- =====================================================================
-- BASIC QUERIES
-- =====================================================================

-- 1. Retrieve all distinct country names from the dataset.
SELECT DISTINCT country_name
FROM countries
WHERE entity_type = 'Country'
ORDER BY country_name;

-- 2. Count the total number of countries available.
SELECT COUNT(*) AS total_countries
FROM countries
WHERE entity_type = 'Country';

-- 3. Find the total number of indicators present.
SELECT COUNT(*) AS total_indicators
FROM indicators;

-- 4. Display the first 10 records of the dataset.
SELECT d.debt_id, c.country_name, i.indicator_name, d.debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
JOIN indicators i ON i.indicator_id = d.indicator_id
ORDER BY d.debt_id
LIMIT 10;

-- 5. Calculate the total global debt.
SELECT SUM(debt) AS total_global_debt
FROM debt_records;

-- 6. List all unique indicator names.
SELECT DISTINCT indicator_name
FROM indicators
ORDER BY indicator_name;

-- 7. Find the number of records for each country.
SELECT c.country_name, COUNT(*) AS record_count
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
GROUP BY c.country_name
ORDER BY record_count DESC;

-- 8. Display all records where debt is greater than 1 billion USD.
SELECT c.country_name, i.indicator_name, d.debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
JOIN indicators i ON i.indicator_id = d.indicator_id
WHERE d.debt > 1000000000
ORDER BY d.debt DESC;

-- 9. Find the minimum, maximum, and average debt values.
SELECT
    MIN(debt) AS min_debt,
    MAX(debt) AS max_debt,
    AVG(debt) AS avg_debt
FROM debt_records;

-- 10. Count total number of records in the dataset.
SELECT COUNT(*) AS total_records
FROM debt_records;

-- =====================================================================
-- INTERMEDIATE LEVEL
-- =====================================================================

-- 11. Find the total debt for each country.
SELECT c.country_name, SUM(d.debt) AS total_debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
WHERE c.entity_type = 'Country'
GROUP BY c.country_name
ORDER BY total_debt DESC;

-- 12. Display the top 10 countries with the highest total debt.
SELECT c.country_name, SUM(d.debt) AS total_debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
WHERE c.entity_type = 'Country'
GROUP BY c.country_name
ORDER BY total_debt DESC
LIMIT 10;

-- 13. Find the average debt per country.
SELECT c.country_name, AVG(d.debt) AS avg_debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
WHERE c.entity_type = 'Country'
GROUP BY c.country_name
ORDER BY avg_debt DESC;

-- 14. Calculate total debt for each indicator.
SELECT i.indicator_name, SUM(d.debt) AS total_debt
FROM debt_records d
JOIN indicators i ON i.indicator_id = d.indicator_id
GROUP BY i.indicator_name
ORDER BY total_debt DESC;

-- 15. Identify the indicator contributing the highest total debt.
SELECT i.indicator_name, SUM(d.debt) AS total_debt
FROM debt_records d
JOIN indicators i ON i.indicator_id = d.indicator_id
GROUP BY i.indicator_name
ORDER BY total_debt DESC
LIMIT 1;

-- 16. Find the country with the lowest total debt.
SELECT c.country_name, SUM(d.debt) AS total_debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
WHERE c.entity_type = 'Country'
GROUP BY c.country_name
ORDER BY total_debt ASC
LIMIT 1;

-- 17. Calculate total debt for each country and indicator combination.
SELECT c.country_name, i.indicator_name, SUM(d.debt) AS total_debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
JOIN indicators i ON i.indicator_id = d.indicator_id
GROUP BY c.country_name, i.indicator_name
ORDER BY total_debt DESC;

-- 18. Count how many indicators each country has.
SELECT c.country_name, COUNT(DISTINCT d.indicator_id) AS indicator_count
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
GROUP BY c.country_name
ORDER BY indicator_count DESC;

-- 19. Display countries whose total debt is above the global average.
WITH country_totals AS (
    SELECT c.country_name, SUM(d.debt) AS total_debt
    FROM debt_records d
    JOIN countries c ON c.country_id = d.country_id
    WHERE c.entity_type = 'Country'
    GROUP BY c.country_name
)
SELECT country_name, total_debt
FROM country_totals
WHERE total_debt > (SELECT AVG(total_debt) FROM country_totals)
ORDER BY total_debt DESC;

-- 20. Rank countries based on total debt (highest to lowest).
SELECT
    country_name,
    total_debt,
    RANK() OVER (ORDER BY total_debt DESC) AS debt_rank
FROM (
    SELECT c.country_name, SUM(d.debt) AS total_debt
    FROM debt_records d
    JOIN countries c ON c.country_id = d.country_id
    WHERE c.entity_type = 'Country'
    GROUP BY c.country_name
) country_totals
ORDER BY debt_rank;

-- =====================================================================
-- ADVANCED LEVEL
-- =====================================================================

-- 21. Find the top 5 indicators contributing most to global debt.
SELECT i.indicator_name, SUM(d.debt) AS total_debt
FROM debt_records d
JOIN indicators i ON i.indicator_id = d.indicator_id
GROUP BY i.indicator_name
ORDER BY total_debt DESC
LIMIT 5;

-- 22. Calculate percentage contribution of each country to total global debt.
SELECT
    c.country_name,
    SUM(d.debt) AS total_debt,
    ROUND(SUM(d.debt) / (SELECT SUM(debt) FROM debt_records) * 100, 2) AS pct_of_global_debt
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
WHERE c.entity_type = 'Country'
GROUP BY c.country_name
ORDER BY pct_of_global_debt DESC;

-- 23. Identify the top 3 countries for each indicator based on debt.
WITH ranked AS (
    SELECT
        i.indicator_name,
        c.country_name,
        d.debt,
        ROW_NUMBER() OVER (PARTITION BY d.indicator_id ORDER BY d.debt DESC) AS rn
    FROM debt_records d
    JOIN countries c ON c.country_id = d.country_id
    JOIN indicators i ON i.indicator_id = d.indicator_id
    WHERE c.entity_type = 'Country'
)
SELECT indicator_name, country_name, debt
FROM ranked
WHERE rn <= 3
ORDER BY indicator_name, rn;

-- 24. Find the difference between maximum and minimum debt for each country.
SELECT
    c.country_name,
    MAX(d.debt) AS max_debt,
    MIN(d.debt) AS min_debt,
    MAX(d.debt) - MIN(d.debt) AS debt_range
FROM debt_records d
JOIN countries c ON c.country_id = d.country_id
WHERE c.entity_type = 'Country'
GROUP BY c.country_name
ORDER BY debt_range DESC;

-- 25. Create a view for the top 10 countries with highest debt.
-- (defined in database/02_views.sql as vw_top10_countries_by_debt)
SELECT * FROM vw_top10_countries_by_debt;

-- 26. Categorize countries into High / Medium / Low Debt (based on thresholds).
-- Quartile-based: top quartile = High, bottom quartile = Low, middle two = Medium.
-- (also available as the view vw_country_debt_category in 02_views.sql)
WITH country_totals AS (
    SELECT c.country_name, SUM(d.debt) AS total_debt
    FROM debt_records d
    JOIN countries c ON c.country_id = d.country_id
    WHERE c.entity_type = 'Country'
    GROUP BY c.country_name
),
quartiles AS (
    SELECT country_name, total_debt, NTILE(4) OVER (ORDER BY total_debt) AS qtile
    FROM country_totals
)
SELECT
    country_name,
    total_debt,
    CASE
        WHEN qtile = 4 THEN 'High Debt'
        WHEN qtile = 1 THEN 'Low Debt'
        ELSE 'Medium Debt'
    END AS debt_category
FROM quartiles
ORDER BY total_debt DESC;

-- 27. Use window functions to calculate cumulative debt per country.
WITH country_totals AS (
    SELECT c.country_name, SUM(d.debt) AS total_debt
    FROM debt_records d
    JOIN countries c ON c.country_id = d.country_id
    WHERE c.entity_type = 'Country'
    GROUP BY c.country_name
)
SELECT
    country_name,
    total_debt,
    SUM(total_debt) OVER (ORDER BY total_debt DESC
                           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative_debt
FROM country_totals
ORDER BY total_debt DESC;

-- 28. Find indicators where average debt is higher than overall average debt.
WITH indicator_avg AS (
    SELECT i.indicator_name, AVG(d.debt) AS avg_debt
    FROM debt_records d
    JOIN indicators i ON i.indicator_id = d.indicator_id
    GROUP BY i.indicator_name
)
SELECT indicator_name, avg_debt
FROM indicator_avg
WHERE avg_debt > (SELECT AVG(debt) FROM debt_records)
ORDER BY avg_debt DESC;

-- 29. Identify countries contributing more than 5% of global debt.
WITH country_totals AS (
    SELECT c.country_name, SUM(d.debt) AS total_debt
    FROM debt_records d
    JOIN countries c ON c.country_id = d.country_id
    WHERE c.entity_type = 'Country'
    GROUP BY c.country_name
),
global_total AS (
    SELECT SUM(debt) AS grand_total FROM debt_records
)
SELECT
    ct.country_name,
    ct.total_debt,
    ROUND(ct.total_debt / g.grand_total * 100, 2) AS pct_of_global_debt
FROM country_totals ct
CROSS JOIN global_total g
WHERE ct.total_debt / g.grand_total > 0.05
ORDER BY pct_of_global_debt DESC;

-- 30. Find the most dominant indicator (highest contribution) for each country.
WITH ranked AS (
    SELECT
        c.country_name,
        i.indicator_name,
        d.debt,
        ROW_NUMBER() OVER (PARTITION BY d.country_id ORDER BY d.debt DESC) AS rn
    FROM debt_records d
    JOIN countries c ON c.country_id = d.country_id
    JOIN indicators i ON i.indicator_id = d.indicator_id
    WHERE c.entity_type = 'Country'
)
SELECT country_name, indicator_name AS dominant_indicator, debt
FROM ranked
WHERE rn = 1
ORDER BY debt DESC;
