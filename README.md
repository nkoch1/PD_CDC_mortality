# Parkinson's Disease CDC Mortality Analysis Project - Overview


**Objective:** Examine Parkinson's mortality trends across the United States using CDC mortality data (2018-2024) to generate evidence-based insights for healthcare research and policy.

---

### Why This Matters

**Parkinson's Disease Burden:**
- Rapidly growing neurological condition
- Affects millions globally; leading cause of death in some populations
- Disparities in mortality suggest potential care gaps
- Geographic variation indicates research opportunities

**Decision Support Needs:**
- Which geographic areas need investigation?
- Where are mortality rates increasing fastest?
- Which populations experience highest burden?
- How do we prioritize limited resources?

---

## Dataset

**CDC Wonder - Multiple Cause of Death**
- **Provider:** Centers for Disease Control and Prevention (US)
- **Access:** Public
- **URL:** https://wonder.cdc.gov/
- **Citation**: \
United States Department of Health and Human Services (US DHHS),  
Centers for Disease Control and Prevention (CDC),\
National Center for Health Statistics (NCHS),\
Multiple Cause of Death by Single Race 2018-2024 on CDC WONDER Online Database, released 2026. Data are compiled from data provided by the 57 vital statistics jurisdictions through the Vital Statistics Cooperative Program.\
<small>
Data for year 2024 are compiled from the Multiple Cause of Death File 2024, Series 20, No. 3D, 2025.\
Data for year 2023 are compiled from the Multiple Cause of Death File 2023, Series 20, No. 3C, 2024.\
Data for year 2022 are compiled from the Multiple Cause of Death File 2022, Series 20, No. 3B, 2024.\
Data for year 2021 are compiled from the Multiple Cause of Death File 2021, Series 20, No. 3A, 2022.\
Data for year 2020 are compiled from the Multiple Cause of Death File 2020, Series 20, No. 2Z, 2021.\
Data for year 2019 are compiled from the Multiple Cause of Death File 2019, Series 20, No. 2Y, 2020.\
Data for year 2018 are compiled from the Multiple Cause of Death File 2018, Series 20, No. 2X, 2020.\
Accessed at http://wonder.cdc.gov/mcd-icd10-expanded.html.
</small>

### Coverage

| Attribute | Value |
|-----------|-------|
| **Time Period** | 2018-2024 (7 years) |
| **Geography** | All 51 US states |
| **Unit of Analysis** | Individual death records (aggregated) |
| **Data Type** | Mortality (ICD-10 coded) |
| **Diseases** | All + Parkinson's specific |
| **Files** | 55 CSV exports |

### Available Dimensions

The database can analyze mortality by:
- **Time:** Year (2018-2024)
- **Geography:** State and national
- **Demographics:** Sex, race/ethnicity, age group, education
- **Clinical:** Underlying cause, multiple causes
- **Variants:** All-cause mortality vs. Parkinson's mortality

### Measures

| Measure | Type | Description |
|---------|------|-------------|
| **Deaths** | Count | Number of death records |
| **Population** | Count | Population at risk |
| **Crude Rate** | Per 100,000 | Deaths per 100,000 population |
| **Age-Adjusted Rate** | Per 100,000 | Standardized to 2000 US census |
| **Confidence Intervals** | 95% | Range of rate uncertainty |
| **Standard Errors** | Numeric | Measure of estimate precision |

---

## Analytical Questions

### Q1: Geographic Prioritization for Research
**Goal:** Identify states with highest burden for targeted investigation

**Analysis Type:** Cross-sectional comparison  
**Method:** 
- Compare age-adjusted mortality rates across states
- Identify outliers and high-burden areas
- Adjust for multiple comparisons (FDR correction)
- Provide uncertainty estimates

**Output:** 
- State prioritization ranking
- Confidence intervals
- Geographic visualization

**Use Case:** Research site selection, public health focus allocation

---


## Technical Architecture

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Database** | PostgreSQL | Data storage and querying |
| **Data Processing** | Python 3.9+ | ETL and analysis |
| **Analysis** | Jupyter Notebooks | Interactive analyses |
| **Querying** | SQL + psycopg2 | Database access |
| **Visualization** | Plotly | Interactive dashboards |
| **Version Control** | Git/GitHub | Code management |
| **Environment** | Python venv | Dependency isolation |


---

## Key Analyses

### Q1: Geographic Prioritization




**Question:** Which states should be prioritized for research on Parkinson's mortality?

**Approach:**
1. Calculate age-adjusted mortality rates by state
2. Apply false discovery rate (FDR) correction across 51 states
3. Identify states significantly above US average
4. Assess consistency across multiple-cause and underlying-cause mortality

**Report:**  [Q1 Geographic Prioritization Results Report](/reports/Q1_geographic_prioritization/Q1_geogrpahic_prioritization.md)

**Analysis Notebook:** [q1_geographic_prioritization](/notebooks/q1_geographic_prioritization.ipynb)

**Output:** Ranked list of priority states for research investigation

---

## Limitations and Disclaimers

### Data Limitations

**Suppression:**
- CDC suppresses rates for small cell counts (deaths < 10)
- Some demographic combinations have NULL values
- Affects comparisons in sparsely-populated states/subgroups

**Coverage:**
- Parkinson's is coded using ICD-10 G20
- Excludes atypical Parkinson variants (PSP, CBD, MSA)
- Subject to ICD-10 coding accuracy
- May not capture all Parkinson's-related deaths

**Timing:**
- Data lags by 1-2 years behind current date
- COVID-19 period (2020-2021) has unusual patterns
- Provisional data may be revised

### Analytical Limitations

**Causality:**
- These are **observational data only** and cannot infer cause of disparities
- Geographic differences may reflect coding, access, or true burden
- Not evidence of care quality differences

**Generalizability:**
- Results specific to Parkinson's mortality and may not apply to incidence, prevalence, or outcomes
- Geographic patterns may not persist in future years

**Statistical:**
- Multiple comparisons increase false positive risk (addressed with FDR)
- Small sample sizes in some categories
- Cannot impute missing/suppressed data

### Ethical Considerations

**Privacy:**
- Data is fully de-identified and aggregated
- No individual-level information exposed
- CDC has applied standard suppression protocols

**Bias:**
- Geographic patterns may reflect differential diagnosis
- Demographic disparities may reflect coding patterns, not care gaps
- Requires contextual investigation, not standalone interpretation

### Disclaimer

**This project is an intial independent analytical investigation. Findings should not be interpreted as:**
- Clinical or regulatory conclusions
- Evidence of causal relationships
- Final guidance on policy or resource allocation
- Substitute for specialized epidemiological review
- Evidence of discrimination or care gaps

**Use these findings as:**
- Hypothesis generation for further investigation
- Data for research prioritization discussions
- Input to decision-making processes (not sole basis)


---

## Related Resources

### CDC Wonder
- **URL:** https://wonder.cdc.gov/
- **Documentation:** [CDC wonder data sources and methods](https://wonder.cdc.gov/wonder/help/mcd-expanded.html#)


---

## Support & Information

For questions about:
- **Setup:** See [/docs/GETTING_STARTED.md](/docs/GETTING_STARTED.md)
- **Database:** See [/docs/DATABASE.md](/docs/DATABASE.md)
- **Methods:** See individual notebook documentation
- **Data:** See [CDC Wonder](#cdc-wonder)



