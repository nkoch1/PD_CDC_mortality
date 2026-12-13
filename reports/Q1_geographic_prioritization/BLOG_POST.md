# Geographic Variation in Parkinson's Disease Mortality: A Multi-State Analysis

This analysis examines geographic variation in Parkinson's disease mortality across the United States, using CDC WONDER mortality data from 2018 to 2024. The objective is to identify states with statistically significant elevations in age-adjusted mortality rates and to distinguish robust patterns from statistical artifacts through a series of confirmatory analyses.

Using CDC WONDER data spanning 2018 to 2024, this work employs a structured screening methodology to identify states warranting further epidemiologic investigation. Following a rigorous three-step validation protocol, six states emerged with consistent evidence of elevated Parkinson's-related mortality: **Nebraska, Minnesota, Utah, Oregon, Idaho, and Texas.**

These states demonstrate statistical significance not only in the initial screening but across multiple robustness checks, suggesting patterns worthy of closer examination for potential public health or epidemiologic insights.

---

## Analytical Framework: Multi-Level Validation Approach

Identification of elevated mortality rates requires careful consideration of statistical noise, temporal stability, and confounding. A single point estimate, even if statistically significant, provides insufficient evidence for epidemiologic action. Accordingly, this analysis employs a hierarchical screening process to separate robust geographic signals from statistical artifacts and spurious findings.


### Initial Screening Criteria

States entering the analysis must simultaneously satisfy three conditions on data pooled across 2018–2024:

1. The age-adjusted Parkinson's mortality rate must be statistically significantly elevated relative to the age-adjusted rate in th rest of the United States (the other 49 states) following false-discovery-rate correction (*q* < 0.05)
2. The rate must exceed the rest of US rate by at least 10% (rate ratio ≥ 1.10)
3. The state must demonstrate elevated rates in at least five of the seven annual estimates, establishing consistency in the elevated rate over time


#### Outcome: 17 states met initial screening criteria.


[Open the interactive state rate map](../../outputs/figures/q1_map.html)
![U.S. map of pooled age-adjusted Parkinson's mortality rates by state](./assets/q1_map.png)
*Pooled age-adjusted Parkinson's mortality rate by state is shown across the analysis period (2018-2024). Faded states representing those not statistically distinguishable from the rest of US benchmarks.*

#### Consistency:
The third criterion of consistency over years is important as it mitigates the influence of anomalous single-year observations or data quality issues isolated to specific years. This requirement does not, however, mandate statistical significance in each individual year, rather it ensures that the pooled finding reflects a stable pattern rather than a single-year spike.

[Open the interactive state-by-year heatmap](../../outputs/figures/q1_heatmap.html)
![Heatmap of annual state mortality differences relative to the rest of the U.S.](./assets/q1_heatmap.png)
*The annual state-versus-rest-of-U.S. differential is shown across the full analysis period. Cell color indicates the direction (red for higher-than-benchmark, blue for lower) and magnitude of the difference.* 


#### Longitudinal Trends for Priority States
The Parkinson's mortality trends in the priority states over the 2018-2024 period.

[Open the interactive priority-state trends figure](../../outputs/figures/q1_trends.html)
![Small multiples showing annual mortality rates for priority states against the national rate](./assets/q1_trends.png)
*Annual rates for each of the priority states against the rest of US benchmark. Each panel includes point estimates and 95% confidence bands.*



### Confirmatory Analyses

The 17 states meeting initial criteria then underwent three independent confirmatory checks, each addressing potential confounding or measurement artifacts:

**Confirmatory Check 1: Relationship to All-Cause Mortality**  
An elevated Parkinson's mortality rate in isolation does not distinguish between a Parkinson's-specific signal and general mortality burden in a state. To address this, the Parkinson's signal is isolated from general mortality by examining whether the ratio of Parkinson's to all-cause age-adjusted mortality is elevated relative to the rest of US ratio. For a state to pass, this ratio exceed the rest of US benchmark by at least 10% with statistical significance. This provides context for interpreting the primary finding and reduces susceptibility to confounding by unmeasured state-level factors affecting overall mortality.


[Open the interactive all-cause context figure](../../outputs/figures/q1_allcause_context.html)
![Scatter plot of state Parkinson's mortality rates against all-cause mortality rates](./assets/q1_allcause_context.png)
*Each state's Parkinson's mortality rate (vertical axis) against its all-cause mortality rate (horizontal axis), with a reference line indicating the national Parkinson's-to-all-cause ratio.*

Elevated Parkinson's mortality may reflect either a Parkinson's-specific excess or general elevation in all-cause mortality. States positioned above the reference line show Parkinson's mortality elevated relative to expected given their all-cause mortality burden. States below the line show Parkinson's as a smaller share of deaths than nationally typical. 

**Confirmatory Check 2: Stability Across Cause-of-Death Classification**  
Deaths are recorded on certificates with one underlying cause and potentially multiple contributing causes. The primary analysis counts all deaths mentioning Parkinson's (G20) regardless of whether Parkinson's is listed as the underlying or a contributing cause. This check verifies that patterns persist when restricting to underlying cause only. Disagreement between measures may indicate differences in death-certificate practices across states or suggest that Parkinson's functions more frequently as a contributing rather than primary cause in that state. A state passes if the underlying-cause measure continues to meet the screening criteria the state met with the multiple-cause mortality measure used previously.

[Open the interactive measure robustness figure](../../outputs/figures/q1_measure_robustness.html)
![Scatter plot comparing state-vs-rest rate ratios under the two cause-of-death definitions](./assets/q1_measure_robustness.png)
*Comparison of state rate ratios under all-cause (mentioned anywhere on the certificat) and underlying cause Parkison's mortality, with a 45-degree reference line representing perfect agreement.*

Points along or near the 45-degree reference line indicate consistency across definitions. Substantial divergence may reflect differences in state-level death-certificate coding practices or variation in whether Parkinson's functions as a primary versus contributing cause. For states in the priority list, convergence of the two measures strengthens evidence that the observed signal reflects genuine Parkinson's-related mortality variation rather than coding artifacts.



**Confirmatory Check 3: Bayesian Model Stability**  

States with small mortality numbers are subject to substantial sampling variation. In this check, a Poisson–gamma model is used to pool information from the national distribution to stabilize estimates. The model is particularly useful for small-population states, where it pulls outlying estimates toward the national mean while maintaining credible intervals. This check verifies that priority status persists even after this regularization. For a state to pass, it is requied for the model assigns at least 90% posterior probability to a rate ratio of 1.10 or higher.

[Open the interactive model estimates figure](../../outputs/figures/q1_model_estimates.html)
![State-level plot connecting raw standardized mortality ratios to shrunken estimates with model intervals](./assets/q1_model_estimates.png)
*The relationship between raw standardized mortality ratios (computed directly without regularization) and shrunken posterior mean estimates derived from the model are shown.*

The Poisson–gamma model produces shrunken estimates that pull noisy observations toward the national benchmark. 
States with large numbers of deaths exhibit minimal shrinkage; their raw and model estimates align closely. States with sparse data experience greater regularization, particularly visible as vertical displacement toward the national average. Narrow credible intervals around shrunken estimates indicate high posterior certainty. Priority states should retain their elevated rankings post-shrinkage, confirming robustness to statistical modeling choices.



#### Outcome: 6 of 17 states passed all three confirmatory checks.

### Interpretive Classification

States passing all three checks are designated **Investigate First**, indicating robust evidence warranting epidemiologic follow-up. Those passing two checks are labeled **Investigate with Caveat**, flagging elevated rates with some but not complete confirmatory support. States passing one or fewer checks are classified **Lower Confidence**, serving primarily for reference and contextualization.

For instance, Oklahoma ranks second nationally in pooled multiple-cause Parkinson's mortality but passes only one confirmatory check, illustrating that elevated point estimates alone do not establish priority for investigation.

---

## Results: States Meeting Validation Criteria

[Open the interactive model estimates figure](../../outputs/figures/q1_stakeholder_dashboard.html)
[Open the power BI dashboard](../../outputs/figures/q1_stakeholder_dashboard.html)
![State-level plot connecting raw standardized mortality ratios to shrunken estimates with model intervals](./assets/q1_summary_dashboard.png)
*Overall summary of states with elevated Parkinson's mortality after initial identification and three confirmatory checks.*

Six states demonstrated statistically elevated Parkinson's mortality that satisfied all three confirmatory checks: **Nebraska, Minnesota, Utah, Oregon, Idaho, and Texas.** These states warrant consideration for further investigation based on the consistency and robustness of their elevated mortality signals.

Importantly, the identification of geographic variation does **not** establish causation. Elevated mortality in these states may reflect multiple, non-mutually-exclusive factors, including but not limited to: differences in diagnostic ascertainment and coding practices, variation in survival time post-diagnosis, occupational or environmental exposures, demographic composition, or access to specialized neurologic care.

The purpose of this analysis is to identify plausible geographic signals and to prioritize jurisdictions for detailed epidemiologic study. It is **not** intended to rank states by disease burden or to serve as a comprehensive mortality assessment.



## Scope and Limitations

### Interpretation and Generalizability

This analysis identifies geographic variation in recorded Parkinson's-related mortality. The observed patterns do not establish the underlying mechanisms, nor do they provide direct evidence regarding the prevalence of Parkinson's disease in living populations. Elevated mortality in a state may arise from differences in diagnosis and ascertainment, variation in survival time post-diagnosis, occupational or environmental exposures, care quality, or competing causes of death, among other mechanisms.

Geographic variation in mortality is an observation requiring explanation, not an endpoint requiring policy action. The purpose of this analysis is to identify plausible signals warranting more intensive epidemiologic investigation, not to establish causal mechanisms or to quantify disease burden.

### Key Limitations and Assumptions

**Measurement and ascertainment:** Variation in death-certificate coding practices and clinical diagnostic practices across states may influence observed rates independent of true differences in disease incidence or severity. Differential diagnostic access or expertise in neurology may create apparent rates that reflect ascertainment differences rather than true mortality differences.

**Survival and prognosis:** States may differ in survival time post-diagnosis, driven by variation in care quality, occupational or lifestyle factors, or competing mortality from other causes. The analysis does not distinguish mortality differences driven by disease incidence from those driven by post-diagnosis survival.

**Small numbers and data suppression:** CDC WONDER suppresses cells with fewer than 10 deaths, and interpolation from neighboring cells introduces additional uncertainty not fully captured in formal confidence intervals. Credible intervals reflect uncertainty conditional on the fitted model. Model misspecification and coding-practice variation contribute additional unmeasured uncertainty.

**Sex-stratified analyses:** Separate analyses for women and men are presented with independent screening criteria and benchmarks. Each should be interpreted on its own merits rather than as subgroup filters applied to the all-persons results.

<!-- 
---

## Methodology and Statistical Approach -->

<!-- ### Study Design and Primary Measure

Each comparison evaluates whether a given state's mortality rate differs significantly from that of the remainder of the United States. To avoid circularity, the state's deaths and population are excluded from national totals before calculating the comparison benchmark. This approach ensures that state-level estimates are compared to an independent reference rather than to a composite that includes the state itself.

The primary measure counts all deaths with Parkinson's disease (ICD-10 code G20) appearing anywhere on the death certificate, regardless of its classification as underlying or contributing cause. This inclusive definition captures the full burden of Parkinson's as recorded by certifying physicians and is the standard measure in epidemiologic surveillance.

### Age Adjustment and Standardization

All rates are age-adjusted to the 2000 U.S. standard population and expressed per 100,000 population. Age adjustment is essential because states differ substantially in age structure. Without adjustment, states with older populations would appear more diseased due to age composition alone rather than true differences in age-specific mortality rates. -->

<!-- ### Treatment of Sparse Data

CDC WONDER suppresses cells containing fewer than 10 deaths to protect confidentiality. For age-stratified analyses requiring these suppressed values, the analysis interpolates from neighboring cells using established CDC methods. This approach minimizes bias in age-adjusted rate calculations while acknowledging the inherent uncertainty in small-count estimates. -->
<!-- 
### Statistical Modeling: Poisson–Gamma Framework

The Poisson–gamma model serves to regularize state-level estimates, particularly those with small numbers of events. The model borrows strength from the national distribution, pulling extreme estimates back toward the national mean with a degree of shrinkage inversely proportional to the number of observed deaths. States with large numbers of deaths experience minimal adjustment, whereas states with few deaths experience greater regularization, resulting in more stable and credible estimates.

Credible intervals reflect posterior uncertainty conditional on the fitted model. They do not capture variability due to differences in death-certificate coding practices or model specification. -->

<!-- ---

## Visualization and Interactive Figures

Summary statistics and tabular results alone provide limited insight into complex spatial and temporal patterns. Accordingly, this analysis includes seven interactive visualizations designed to support systematic exploration of the data and to surface assumptions underlying the statistical findings. Each figure is provided in both interactive (HTML) and static preview formats. -->


<!-- ---

### 3. Pooled Rate Estimates with Rank Intervals

[Open the interactive pooled rates and rank intervals chart](../../outputs/figures/q1_caterpillar.html)

![Side-by-side plots of pooled state mortality rates and simulated rank intervals](./assets/q1_caterpillar.png)

Point estimates of mortality rates, even those with narrow confidence intervals, do not fully convey uncertainty in relative ranking. Two states with overlapping credible intervals may have highly uncertain relative ranks. This visualization displays both point estimates with 95% credible intervals (left panel) and the full 95% rank interval for each state (right panel), derived through posterior simulation.

States with wide rank intervals indicate that the uncertainty in underlying rate estimates translates to substantial uncertainty in which rank that state occupies. Priority states should demonstrate both high point estimates and narrow rank intervals, indicating robust superiority relative to peers and stability to sampling variation. -->

---

## Supporting Files and Resources

### Analysis and Data

| File | Purpose |
|---|---|
| [Full PostgreSQL-backed analysis notebook](../../notebooks/q1_geographic_prioritization.ipynb) | Complete methodology, SQL queries, Python analysis, and all statistical computations |
| [State-level priority assignments](../../outputs/tables/q1_state_prioritization.csv) | Priority tier, rate ratio with intervals, and pass/fail status for each confirmation check by state |
| [Annual state-versus-rest comparisons](../../outputs/tables/q1_state_year_vs_rest_of_us.csv) | Year-by-year rate comparisons, differences, and statistical significance testing |

### Interactive Visualizations and Dashboards

| File | Purpose |
|---|---|
| [Summary dashboard (interactive)](../../outputs/figures/q1_stakeholder_dashboard.html) | Synthesis of key findings with toggleable sex-stratified views, priority map, and evidence checklist |
| [All supporting interactive figures](../../outputs/figures/) | State rate map, heatmap, rank intervals, trends, all-cause context, measure robustness, and model estimates |


---

*Analysis conducted using CDC WONDER mortality data for 2018–2024, with Parkinson's disease (ICD-10 G20) counted as any mention on the death certificate. All rates are age-adjusted to the 2000 U.S. population standard and expressed per 100,000 population.*
