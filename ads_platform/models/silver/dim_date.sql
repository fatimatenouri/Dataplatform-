{{ config(materialized='table') }}

SELECT
    CAST(STRFTIME('%Y%m%d', d.date) AS INTEGER)  AS date_id,
    d.date,
    EXTRACT(YEAR    FROM d.date)::INTEGER         AS year,
    EXTRACT(MONTH   FROM d.date)::INTEGER         AS month,
    EXTRACT(DAY     FROM d.date)::INTEGER         AS day,
    EXTRACT(QUARTER FROM d.date)::INTEGER         AS quarter,
    EXTRACT(WEEK    FROM d.date)::INTEGER         AS week,
    DAYNAME(d.date)                               AS day_name,
    MONTHNAME(d.date)                             AS month_name
FROM (
    SELECT UNNEST(
        generate_series(DATE '2020-01-01', DATE '2030-12-31', INTERVAL '1 day')
    )::DATE AS date
) d
ORDER BY d.date
