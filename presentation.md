---
marp: true
theme: gaia
paginate: true
---

<!-- _class: lead -->

# ROLLUPs and CUBEs

### ⚡️⚡️⚡️ Jim Gardner ⚡️⚡️⚡️

MLOps / Data Science Engineer
🤖👾🤖👾🤖👾🤖👾🤖👾🤖👾🤖

**Smart Data Foundry**

---

# Motivation

- Relatively obscure
- Recent discovery for me (after 5 years using Postgres)
- Have an actual use case to share!

They can be complex, but straighforward cases aren't.

---

# Work situation

Weekly time series. Banking transaction data. Derived features.

![w:1150](images/features.png)

---

# Work situation

- MSOA: Middle Super Output Area
- LSOA: Lower Super Output Area

We have questions like...

- For each week
  - For every age band
    - In every MSOA
      - And in every LSOA
        - How many people have a yearly income of £50k or more?

---

# BUT!

We ALSO want to know for each week

- Total for each MSOA
- Total for all age bands
- etc.

---

# Why `GROUP BY` isn't enough

```sql
SELECT
    week_ending,
    age_band,
    msoa,
    lsoa,
    COUNT(*) FILTER (WHERE yearly_income > 50000) AS n_gt_50k
FROM partner.features
WHERE
    week_ending IN (DATE '2026-04-19', DATE '2026-04-26')
GROUP BY (week_ending, age_band, msoa, lsoa)
ORDER BY week_ending, age_band, msoa, lsoa;
```

---

Hierarchical, and no totals

![w:1100](images/groupby.png)

---

Hierarchical, and no totals

![w:1100](images/groupby_2.png)

---

# How about that `ROLLUP`?

Only difference is adding `ROLLUP` after `GROUP BY`:

```sql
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
```

---

Still hierarchical, but now with values "rolled up" for groups!

Works in this order:

```text
week_ending    age_band    msoa    lsoa
week_ending    age_band    msoa
week_ending    age_band
week_ending
None
```

---

![](images/rollup.png)

---

Think of the `NULL`s as *Total*

![](images/rollup_2.png)

For this week, this age group, and this MSOA, **the total is 11**

---

Stepping back up the hierarchy of groupings...

![](images/rollup_3.png)

For this week, and this age group, **the total is 19**

---

![](images/rollup_4.png)

For this week, **the total is 152**

---

Until you get to the end

![](images/rollup_5.png)

**The total is 298**

---

# What `CUBE` adds

**Non-hierarchical**. The "power set", i.e. all possible combinations.

(Removed LSOA, purely for brevity)

```text
week_ending    age_band    msoa
week_ending    age_band
week_ending                msoa
week_ending
               age_band    msoa
               age_band
                           msoa
None
```

---


```sql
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
```

---

