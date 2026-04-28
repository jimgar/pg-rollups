BEGIN;

DROP TABLE IF EXISTS partner.clean;

CREATE TABLE IF NOT EXISTS partner.clean (
    pseudoid text,
    week_ending date,
    income numeric(12, 2),
    lsoa text,
    msoa text,
    age_band text
);

COMMIT;

BEGIN;

COPY partner.clean (pseudoid, week_ending, income, lsoa, msoa, age_band)
FROM '/work/data/account_income_weekly.csv'
WITH (FORMAT csv, HEADER true);

COMMIT;
