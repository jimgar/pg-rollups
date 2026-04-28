DROP TABLE IF EXISTS partner.features;

CREATE TABLE partner.features AS
SELECT
    pseudoid,
    week_ending,
    income,
    lsoa,
    msoa,
    age_band,
    SUM(income) OVER (
        PARTITION BY pseudoid
        ORDER BY week_ending
        ROWS BETWEEN 12 PRECEDING AND CURRENT ROW
    ) * 4 AS yearly_income
FROM partner.clean;
