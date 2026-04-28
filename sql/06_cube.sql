DROP TABLE IF EXISTS partner.cubes;

CREATE TABLE partner.cubes AS
SELECT
    week_ending,
    age_band,
    msoa,
    COUNT(*) FILTER (WHERE yearly_income > 50000) AS n_gt_50k
FROM partner.features
WHERE
    week_ending IN (DATE '2026-04-19', DATE '2026-04-26')
GROUP BY CUBE (week_ending, age_band, msoa)
ORDER BY week_ending, age_band, msoa;
