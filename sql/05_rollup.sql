DROP TABLE IF EXISTS partner.rollups;

CREATE TABLE partner.rollups AS
SELECT
    week_ending,
    age_band,
    msoa,
    lsoa,
    COUNT(*) FILTER (WHERE yearly_income > 50000) AS n_gt_50k
FROM partner.features
WHERE
    week_ending IN (DATE '2026-04-19', DATE '2026-04-26')
GROUP BY ROLLUP (week_ending, age_band, msoa, lsoa)
ORDER BY week_ending, age_band, msoa, lsoa;
