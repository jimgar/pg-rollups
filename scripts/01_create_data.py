#!/usr/bin/env python3
"""Generate one year of weekly household income data as CSV.

Output schema:
- pseudoid: string account hash
- week_ending: date (Sunday)
- income: float (2 d.p.)
- lsoa: ONS Lower Super Output Area code
- msoa: ONS Middle Super Output Area code
- age_band: demographic age band (18-24 .. 85-100)
"""

import hashlib
import math
import random
from datetime import date, timedelta
from pathlib import Path

import polars as pl


# Each LSOA belongs to exactly one MSOA; multiple LSOAs share an MSOA.
LSOA_MSOA_LOOKUP: list[tuple[str, str]] = [
    ("E01000001", "E02000001"),
    ("E01000002", "E02000001"),
    ("E01000003", "E02000001"),
    ("E01003137", "E02000644"),
    ("E01003138", "E02000644"),
    ("E01003139", "E02000644"),
]


AGE_BANDS: list[str] = [
    "18-24",
    "25-34",
    "35-44",
    "45-54",
    "55-64",
    "65-74",
    "75-84",
    "85-100",
]
AGE_BAND_WEIGHTS: list[float] = [0.104, 0.172, 0.170, 0.166, 0.153, 0.125, 0.076, 0.034]


OUTPUT_PATH = Path("data/account_income_weekly.csv")
CUSTOMERS = 500
WEEKS = 52
SEED = 7
END_DATE = date(2026, 4, 26)


def last_sunday(on_or_before: date) -> date:
    """Return the Sunday on or before the provided date."""
    days_since_sunday = (on_or_before.weekday() + 1) % 7
    return on_or_before - timedelta(days=days_since_sunday)


def generate_weekly_sundays(end_sunday: date, weeks: int) -> list[date]:
    start_sunday = end_sunday - timedelta(weeks=weeks - 1)
    return [start_sunday + timedelta(weeks=offset) for offset in range(weeks)]


def make_pseudoid(customer_idx: int) -> str:
    raw = f"uk-household-{customer_idx:03d}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:20]


def simulate_dataframe(
    seed: int, customers: int, weeks: int, end_date: date
) -> pl.DataFrame:
    rng = random.Random(seed)
    week_endings = generate_weekly_sundays(last_sunday(end_date), weeks)

    # Approximate UK household gross annual income bands by decile (GBP).
    annual_income_by_decile = [
        15000,
        21000,
        26000,
        30000,
        34000,
        39000,
        46000,
        56000,
        72000,
        105000,
    ]

    rows: list[dict[str, object]] = []

    # Model pay frequency: 80% monthly-paid households, 20% weekly-paid.
    monthly_paid_customers = int(round(customers * 0.8))

    # Pre-assign one age band per customer, drawn from UK census weights.
    age_band_pool = rng.choices(AGE_BANDS, weights=AGE_BAND_WEIGHTS, k=customers)

    for cust_idx in range(1, customers + 1):
        pseudoid = make_pseudoid(cust_idx)
        is_monthly_paid = cust_idx <= monthly_paid_customers
        lsoa, msoa = LSOA_MSOA_LOOKUP[(cust_idx - 1) % len(LSOA_MSOA_LOOKUP)]
        age_band = age_band_pool[cust_idx - 1]

        # Force a representative spread by assigning customers across deciles.
        decile_idx = min((cust_idx - 1) * 10 // customers, 9)
        annual_base = annual_income_by_decile[decile_idx]

        # Household-level heterogeneity around each decile center.
        annual_income = annual_base * math.exp(rng.normalvariate(0.0, 0.12))
        weekly_base = annual_income / 52.0
        monthly_base = annual_income / 12.0

        # Keep payment timing stable per customer across months.
        payday_anchor = 20 + (cust_idx % 9)  # 20th..28th

        pay_week_by_month: dict[tuple[int, int], date] = {}
        if is_monthly_paid:
            month_to_weeks: dict[tuple[int, int], list[date]] = {}
            for week_ending in week_endings:
                month_key = (week_ending.year, week_ending.month)
                month_to_weeks.setdefault(month_key, []).append(week_ending)

            for month_key, weeks_in_month in month_to_weeks.items():
                # Pick the week-ending closest to this customer's monthly payday anchor.
                pay_week_by_month[month_key] = min(
                    weeks_in_month,
                    key=lambda d: abs(d.day - payday_anchor),
                )

        for t, week_ending in enumerate(week_endings):
            # Mild seasonality plus week-to-week variability.
            seasonality = 1.0 + 0.04 * math.sin((2.0 * math.pi * t) / 52.0)

            if is_monthly_paid:
                month_key = (week_ending.year, week_ending.month)
                is_pay_week = week_ending == pay_week_by_month[month_key]

                if is_pay_week:
                    noise = 1.0 + rng.normalvariate(0.0, 0.05)
                    income = max(0.0, monthly_base * seasonality * noise)
                else:
                    # Occasional small non-salary inflows outside pay week.
                    if rng.random() < 0.05:
                        side_income = monthly_base * rng.uniform(0.005, 0.03)
                        income = max(0.0, side_income)
                    else:
                        income = 0.0
            else:
                noise = 1.0 + rng.normalvariate(0.0, 0.08)
                income = max(0.0, weekly_base * seasonality * noise)

            income = round(income, 2)

            rows.append(
                {
                    "pseudoid": pseudoid,
                    "week_ending": week_ending,
                    "income": income,
                    "lsoa": lsoa,
                    "msoa": msoa,
                    "age_band": age_band,
                }
            )

    return pl.DataFrame(rows).sort(["week_ending"])


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = simulate_dataframe(
        seed=SEED,
        customers=CUSTOMERS,
        weeks=WEEKS,
        end_date=END_DATE,
    )

    df.write_csv(OUTPUT_PATH)
    print(f"Wrote {df.height} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
