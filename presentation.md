---
marp: true
theme: gaia
paginate: true
---

<!-- _class: lead -->

# ROLLUPs and CUBEs

### ⚡️⚡️⚡️ Jim Gardner ⚡️⚡️⚡️

**MLOps / Data Science Engineer**

🤖👾🤖👾🤖👾🤖👾🤖👾🤖👾🤖

[website](https://jimgar.github.io/) | [mastodon](https://hachyderm.io/@jimgar) | [github](https://github.com/jimgar)

---

# Motivation

- `ROLLUP` and `CUBE` relatively obscure clauses
- Recent discovery for me (after 5 years using Postgres)
- Have an actual use case to share!

They can be complex, but straightforward cases aren't.

---

# Work situation

Weekly time series banking transaction data.

![w:1150](images/features.png)

---

# Work situation

The specifics here are hypothetical, but

We have questions like...

- For each week
  - For every age band
    - In every MSOA
      - And in every LSOA
        - How many people have a yearly income of £50k or more?

---

# AND!

We ALSO want to know for each week

- Total for each MSOA
- Total for all age bands
- etc.

---

# `GROUP BY`

Great at what it does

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

Beautiful ordered hierarchy.

![w:1100](images/groupby.png)

---

But no "grand totals"

![w:1100](images/groupby_2.png)

---

# To get the grand totals

Requires a second pass where you do more `GROUP BY`s on the grouped results.

I know many people will have done or seen this before.

---

## How we did it (using R w/ Arrow)

```r
make_all = function(df, metric, geog_level){
  all = {{df}} %>% 
    group_by(week_ending, .data[[geog_level]]) %>% 
    summarise({{metric}} := sum({{metric}})) %>% 
    mutate(age_band = "all", income_band = "all")
  
  age = {{df}} %>% 
    group_by(week_ending, .data[[geog_level]], age_band) %>% 
    summarise({{metric}} := sum({{metric}})) %>% 
    mutate(income_band = "all")
  
  inc = {{df}} %>% 
    group_by(week_ending, .data[[geog_level]], income_band) %>% 
    summarise({{metric}} := sum({{metric}})) %>% 
    mutate(age_band = "all")
  
  all %>% 
    bind_rows(age) %>% 
    bind_rows(inc) %>% 
    bind_rows(df)
}
```

---

# Another limitation

`GROUP BY` followed by another `GROUP BY` is perfectly fine for summing counts into bigger buckets.

But what if you want the median? Or the IQR? Those need to be computed on **all of the data points** that make up the bigger bucket. You should avoid taking e.g. the median of a median.

---

# How about that `ROLLUP`?

Same query, just add `ROLLUP` after `GROUP BY`:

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

Also means you can calculate more complex values, like the median, during the grouping operation 🧑‍🍳👌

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

## Rows with `NULL` 

![](images/rollup_2.png)

```text
week_ending    age_band    msoa    lsoa
week_ending    age_band    msoa
```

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

# Still missing something...

That's great! IF

- You need that specific hierarchical grouping structure
- Otherwise...

---

# `CUBE`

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

![](images/cube.png)

```text
week_ending    age_band    msoa
week_ending    age_band
```

---

![](images/cube_2.png)

```text
week_ending    age_band    msoa
week_ending    age_band
week_ending                msoa       <- and this set
```

---

![](images/cube_3.png)

```text
week_ending    age_band
week_ending                msoa
week_ending
               age_band    msoa     <- and this set
               age_band             <- and this set
```

---

# In conclusion

- `GROUP BY` is great for straightforward hierarchical subgroups
- If you want grand totals along the way, use `ROLLUP`
- If you want every combination of the grouping sets, `CUBE` is your friend!

---

# That's me

- Thanks to my teammate Harry Peaker for feedback
- Here's the docs (they're good!): https://www.postgresql.org/docs/current/queries-table-expressions.html
- See also `GROUPING SETS`; like `CUBE` but you specify the exact combinations
