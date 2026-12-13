# Where does Parkinson’s disease show up more often on U.S. death certificates?

Although my background in neurodegenerative disorders, including Parkinson's disease, in the context of using eye-tracking to identify people with Parkinson’s, I use mortality records here to ask **where does Parkinson’s appear more often than expected in mortality records, and which of those patterns warrant a closer look?**

Using [CDC WONDER](https://wonder.cdc.gov/) data for 2018–2024, I compared each state’s age-adjusted Parkinson’s mortality rate with the rate in the rest of the U.S. **Seventeen states met the initial screen in the all-persons analysis. Six passed all three follow-up checks: Nebraska, Minnesota, Utah, Oregon, Idaho, and Texas.** 

<!-- These are starting points for research, not a ranking of disease burden or unmet care needs. -->

## Summary Dashboard

This summary dashboard synthesizes the entire analysis into a single, decision-focused view. It answers the core business question: **Which states show unusually high Parkinson's mortality and pass rigorous confirmatory checks?**

[**Open the interactive stakeholder dashboard**](../../outputs/figures/q1_stakeholder_dashboard.html)

![All-persons stakeholder dashboard showing four headline measures, a U.S. action map, a rate-ratio chart with 95% confidence intervals, and the evidence checklist](./assets/q1_stakeholder_dashboard.png)

Use the **Sex** menu to switch the headline measures, map, priority chart, and checklist together. The Women and Men views use their own comparators and checks and are not just filters on the all-persons shortlist. 

In the priority chart, a rate ratio of **1.10** means a state's estimated rate is **10% higher** than the rest of the U.S. The table shows which checks each state passed and notes caveats.

<!-- | View | U.S. age-adjusted rate per 100,000 | States meeting the initial screen | Investigate first | Share of U.S. Parkinson’s-mentioned deaths in those states |
|---|---:|---:|---:|---:|
| All persons | 13.9 | 17 | 6 | 13.5% |
| Women | 9.1 | 16 | 3 | 9.4% |
| Men | 20.8 | 18 | 6 | 8.4% | -->

**Key takeaway:** The six "investigate first" states in the all-persons view—Nebraska, Minnesota, Utah, Oregon, Idaho, and Texas—consistently show elevated Parkinson's mortality across multiple robustness checks.

---

## How the Shortlist Was Built

The [analysis notebook](../../notebooks/q1_geographic_prioritization.ipynb) reads CDC WONDER tabulations from PostgreSQL, keeping overlapping exports separate so deaths aren’t counted twice. The primary measure counts deaths with **Parkinson’s (ICD-10 G20) mentioned anywhere on the death certificate**. Rates are per 100,000, standardized to the 2000 U.S. population. 

For each comparison, the notebook subtracts the state’s deaths and population from national totals by age group before standardizing the rest-of-U.S. rate. Excluding the state avoids comparing it with a benchmark that includes itself.

**Initial screen (Priority):** The pooled rate must be significantly higher than the rest of the U.S. after false-discovery-rate correction (`q < 0.05`), at least 10% higher over the full period, and above its comparator in at least five of seven annual point estimates. Annual statistical significance is not required.

| Follow-up check | What a pass means |
|---|---|
| **Stands out against all-cause mortality** | The ratio of Parkinson’s to all-cause age-adjusted rates is at least 10% higher than the corresponding ratio in the rest of the U.S., and the difference is statistically significant. This provides context, not a causal explanation. |
| **Holds as underlying cause** | The state still meets the Priority criteria when Parkinson’s is counted only as the underlying cause of death, and the model gives at least a 50% probability of a rate ratio of 1.10 or higher on that measure. |
| **Supported by the model** | The multiple-cause model gives at least a 90% probability of a rate ratio of 1.10 or higher relative to its fitted national benchmark. The Poisson–gamma model uses deaths at ages 65+ and pulls noisier estimates toward the benchmark. It complements the direct state-vs-rest comparisons rather than replacing them. |

The dashboard labels Priority states that pass all three checks **Investigate first**; passing two yields **Investigate, with caveat**, and passing at most one yields **Lower confidence**. For example, Oklahoma ranks second on the pooled multiple-cause rate but passes only one of the three checks. A high rate alone does not put a state on the first-look shortlist.

---

## Interactive Figures with Analysis

The images below are static previews. **Click the interactive figure links** to explore each dataset in detail. The interactive files load Plotly from a CDN and do not require a database connection.

---

### State Rate Map

Where is the problem? This map provides immediate geospatial context, showing which regions have higher Parkinson's mortality rates and whether elevated rates cluster geographically.

**[Open the interactive state rate map](../../outputs/figures/q1_map.html)**

![U.S. map of pooled age-adjusted Parkinson’s mortality rates by state](./assets/q1_map.png)

#### Methodology
- **Data:** Pooled age-adjusted Parkinson's mortality rates across 2018–2024
- **Color scale:** Rates per 100,000, from low (light) to high (dark)
- **Faded states:** Not statistically distinguishable from the rest of the U.S. in the selected view
- **Interactivity:** Switch between all-persons, women-only, and men-only views

#### Conclusion
No strong geographic clustering of high-rate states; patterns differ by sex. Use the interactive version to compare annual rates and identify temporal shifts.

---

### State-by-Year Heatmap
Is the excess consistent or erratic? This heatmap shows whether elevated rates in priority states occur across multiple years or are driven by one or two outlier years.

**[Open the interactive state-by-year heatmap](../../outputs/figures/q1_heatmap.html)**

![Heatmap of annual state mortality differences relative to the rest of the U.S.](./assets/q1_heatmap.png)


#### Methodology
- **Rows:** States (sorted by average pooled rate)
- **Columns:** Years 2018–2024
- **Cell color:** Direction (blue = lower than rest of U.S., red = higher) and intensity (darker = more extreme difference)
- **Significance:** Cell borders or markers indicate statistical significance for each annual comparison

#### Conclusion
Consistent patterns (uniform color across years) indicate stable excess mortality. If color varies, the excess may be driven by one or two years, raising questions about data quality or temporary factors. Priority states should show predominantly red (higher than benchmark) across most years.

---

### Pooled Rates and Rank Intervals

How confident is the ranking? Similar pooled rates can produce vastly different possible ranks. This chart quantifies ranking uncertainty using confidence intervals simulated from the posterior distribution.

**[Open the interactive pooled rates and rank intervals chart](../../outputs/figures/q1_caterpillar.html)**

![Side-by-side plots of pooled state mortality rates and simulated rank intervals](./assets/q1_caterpillar.png)


#### Methodology
- **Left panel:** Pooled Parkinson's mortality rate for each state with 95% credible intervals
- **Right panel:** 95% rank interval for each state (the range of possible ranks, given uncertainty)
- **Color coding:** Darker = more certain rank; lighter = wider interval (more uncertainty)
- **Sorting:** By pooled rate (best states top)

#### Conclusion
States with high point estimates but wide rank intervals are less confidently ranked than states with high estimates and narrow intervals. Priority states (top-ranked with narrow intervals) are robust to sampling variation. States with overlapping rate intervals may trade ranks with plausible data replicates.

---

### Priority-State Trends
How are priority states trending over time? Do elevated rates reflect long-standing patterns, or are they emerging? This longitudinal view helps distinguish chronic from acute concerns.

**[Open the interactive priority-state trends chart](../../outputs/figures/q1_trends.html)**

![Small multiples showing annual mortality rates for priority states against the national rate](./assets/q1_trends.png)

#### Methodology
- **Layout:** Small multiples (one panel per priority state: Nebraska, Minnesota, Utah, Oregon, Idaho, Texas)
- **Data series:**
  - State annual rate (solid line)
  - State confidence bands (shaded region)
  - National rate (dashed line for reference)
- **Note:** This chart uses the full national rate, not the state-excluded rate used to assign priority tiers

#### Conclusion
Upward trends suggest emerging or worsening disparities. Stable elevated rates suggest long-standing differences. Downward trends may indicate improvement or data-reporting changes. Confidence bands widen in years with fewer deaths (small-number instability).

---

### All-Cause Context

Does Parkinson's mortality spike independently, or does it mirror overall mortality patterns? This comparison distinguishes places with high Parkinson's-specific mortality from places with uniformly high mortality across all causes.

**[Open the interactive all-cause context chart](../../outputs/figures/q1_allcause_context.html)**

![Scatter plot of state Parkinson’s mortality rates against all-cause mortality rates](./assets/q1_allcause_context.png)

#### Methodology
- **X-axis:** State all-cause mortality rate (per 100,000, age-adjusted)
- **Y-axis:** State Parkinson's mortality rate (per 100,000, age-adjusted)
- **Points:** One per state, colored by region or tier
- **Reference line:** Slope of the national Parkinson's-to-all-cause ratio
- **States above the line:** Parkinson's is a larger share of deaths than nationally typical; below = smaller share

#### Conclusion
Priority states should lie above the national ratio line, indicating that Parkinson's is overrepresented relative to overall mortality. If a state has high Parkinson's rate only because all-cause mortality is high, the evidence for a Parkinson's-specific excess is weaker.

---

### Multiple vs. Underlying Cause

Does the finding hold when you count only Parkinson's as the underlying cause of death? Agreement between the two measures strengthens evidence that the pattern reflects genuine Parkinson's mortality differences, not artifact or miscoding.

**[Open the interactive measure robustness chart](../../outputs/figures/q1_measure_robustness.html)**

![Scatter plot comparing state-vs-rest rate ratios under the two cause-of-death definitions](./assets/q1_measure_robustness.png)

#### Methodology
- **X-axis:** Rate ratio (state vs. rest of U.S.) for Parkinson's as underlying cause
- **Y-axis:** Rate ratio for Parkinson's mentioned anywhere (multiple cause)
- **Points:** One per state
- **45-degree reference line:** Perfect agreement (same ratio under both definitions)
- **Color/marker:** Priority tier or statistical significance

#### Conclusion
Points near the 45-degree line show consistency; states above/below indicate that Parkinson's is more/less often the underlying cause relative to mentions. Large divergence may indicate differences in death-certificate practices across states.

---

### Raw vs. Shrunken Estimates

How much do Bayesian shrinkage adjustments change the rankings? The model pulls noisy (small-count) estimates toward the national benchmark. This chart quantifies that influence and shows how confidence improves with shrinkage.

**[Open the interactive model estimates chart](../../outputs/figures/q1_model_estimates.html)**

![State-level plot connecting raw standardized mortality ratios to shrunken estimates with model intervals](./assets/q1_model_estimates.png)

#### Methodology
- **Raw estimates:** Observed deaths ÷ expected deaths (direct calculation, no smoothing)
- **Shrunken estimates:** Poisson–gamma model posterior mean (pulled toward national benchmark, especially for small counts)
- **Intervals:** 90% credible intervals for the shrunken estimates
- **Connection:** Line or arrow linking each state's raw and shrunken estimate
- **Sort/color:** By priority tier or final shrunken estimate

#### Conclusion
Small-count states (fewer deaths) show larger shrinkage; large-count states change little. Narrow intervals around shrunken estimates indicate high posterior certainty. Priority states should retain high rank even after shrinkage, confirming robustness to model assumptions.

---

## Methods and Limitations

### What the results can and can't tell us

Mortality records do not show:
- How many people are living with Parkinson's
- Whether they received appropriate care
- Why one state's rate is higher than another

**Confounders affecting the results:**
- Differences in diagnosis and ascertainment across states
- Variation in survival time among people with Parkinson's
- Competing causes of death
- What gets recorded on a death certificate (and coding practices)

### Data Quality & Assumptions

- **Suppression:** WONDER suppresses cells with fewer than 10 deaths; the notebook interpolates from neighboring cells to estimate age-specific benchmarks
- **Model intervals:** Reflect sampling uncertainty conditional on the fitted model; they do not capture differences in death-certificate reporting or model misspecification
- **Measure agreement:** Agreement between multiple-cause and underlying-cause counts is reassuring but does not rule out systematic under-recording
- **Example:** Nebraska's statewide Parkinson's registry is a reason to consider differences in ascertainment, not proof that the registry explains the rate

---

## Supporting Files

### Data & Analysis Outputs

| File | Purpose |
|---|---|
| [Full PostgreSQL-backed analysis notebook](../../notebooks/q1_geographic_prioritization.ipynb) | Complete methodology, SQL queries, and Python analysis |
| [State-level results](../../outputs/tables/q1_state_prioritization.csv) | Priority tier, rate ratio, and check results for all states |
| [Annual comparisons](../../outputs/tables/q1_state_year_vs_rest_of_us.csv) | Year-by-year state vs. rest-of-U.S. differences and significance tests |

### Presentation & Communication

| File | Purpose |
|---|---|
| [Power BI export and build guide](../../outputs/powerbi/Q1_geo_prioritization_PowerBI_instructions.md) | Recreate the stakeholder dashboard in Power BI Desktop |

---
