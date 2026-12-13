# CDC Mortality Database - Schema and Querying Guide

**Complete technical reference for the PostgreSQL database, schema design, and query methods.**

---

## Table of Contents

1. [Database Overview](#database-overview)
2. [Schema Design](#schema-design)
3. [Loading Data](#loading-data)
6. [Python API Reference](#python-api-reference)
7. [Data Quality & Notes](#data-quality--notes)

---

## Database Overview

### Quick Stats
- **Name:** `cdc_mortality`
- **Type:** Normalized PostgreSQL database (star schema)
- **Total Records:** ~1.9 million
- **Data Coverage:** 2018-2024
- **Geography:** 50 US states + DC
- **Files Loaded:** 55 CSV files from CDC Wonder

### Design Philosophy

The database uses **normalized star schema** architecture:
- Eliminates data duplication
- Maintains referential integrity with foreign keys
- Efficient storage (~50-100 KB for dimensions)

---

## Schema Design

### Entity Relationship Diagram

```
┌─────────────────────┐
│   dim_year          │  Year: 2018-2024
├─────────────────────┤
│ year_id (PK)        │
│ year                │
└──────────┬──────────┘
           │
      ┌────┴──────────────────────────────────┐
      │                                       │
   ┌──┴──────────┐  ┌──────────────┐  ┌───────┴──────┐
   │  dim_state  │  │   dim_sex    │  │ dim_education│
   ├─────────────┤  ├──────────────┤  ├───────────────┤
   │ state_id    │  │ sex_id       │  │education_id   │
   │ state_code  │  │ sex_code     │  │ code, name    │
   │ state_name  │  │ sex_name     │  └────────────────┘
   └────┬────────┘  └────┬─────────┘
        │                │
   ┌────┴──────────┬─────┴──────────┬──────────────┐
   │               │                │              │
┌──┴──────┐  ┌──────┴────┐  ┌──────┴────┐  ┌────────┴──────────┐
│dim_race │  │dim_age_10 │  │dim_age_5  │  │dim_underlying_    │
├─────────┤  ├───────────┤  ├───────────┤  │ cause             │
│race_id  │  │id,code,   │  │id,code,   │  ├───────────────────┤
│code,name│  │name       │  │name       │  │underlying_cause_id│
└────┬────┘  └───┬───────┘  └───┬───────┘  │code, name         │
     │           │              │          └────┬───────────────┘
     └───────────┼──────────────┼────────────────┘
                 │              │
        ┌────────┴──────────────┴────┐
        │                             │
   ┌────┴──────────────────────────┐
   │  mortality_facts (Fact Table)  │ ← Contains all measurements
   ├────────────────────────────────┤
   │ fact_id (PK)                   │
   │ year_id (FK) ───────────────→  │
   │ state_id (FK) ──────────────→  │
   │ sex_id (FK) ──────────────→    │
   │ education_id (FK) ─────────→   │
   │ age_group_10_id (FK) ──────→   │
   │ age_group_5_id (FK) ───────→   │
   │ race_id (FK) ──────────────→   │
   │ underlying_cause_id (FK) ──→   │
   │                                │
   │ MEASURES:                      │
   │ deaths (INTEGER)               │
   │ population (INTEGER)           │
   │ crude_rate (NUMERIC)           │
   │ crude_rate_lower_ci (NUMERIC)  │
   │ crude_rate_upper_ci (NUMERIC)  │
   │ crude_rate_se (NUMERIC)        │
   │ age_adjusted_rate (NUMERIC)    │
   │ age_adjusted_rate_lower_ci     │
   │ age_adjusted_rate_upper_ci     │
   │ age_adjusted_rate_se (NUMERIC) │
   │                                │
   │ source_file (VARCHAR)          │
   │ loaded_at (TIMESTAMP)          │
   └────────────────────────────────┘
            │
            ↓
   ┌────────────────────────────────┐
   │ mortality_with_dimensions (VIEW) │
   │ Convenience - all data joined   │
   └────────────────────────────────┘
```

### Dimension Tables

| Table | Purpose | Rows | Columns |
|-------|---------|------|---------|
| **dim_year** | Years covered | 7 | year_id, year, year_code |
| **dim_state** | US states + DC | 51 | state_id, state_code, state_name |
| **dim_sex** | Demographic | ~3 | sex_id, sex_code, sex_name |
| **dim_education** | Education levels | ~5 | education_id, code, name |
| **dim_age_group_10** | 10-year age groups | 20 | age_group_10_id, code, name |
| **dim_age_group_5** | 5-year age groups | 20 | age_group_5_id, code, name |
| **dim_race** | Race/ethnicity | 7 | race_id, code, name |
| **dim_underlying_cause** | ICD-10 codes | ~230 | underlying_cause_id, code, name |

**Total dimension storage:** <100 KB

### Fact Table

**mortality_facts** - Central measurement table

| Column | Type | Null | Description |
|--------|------|------|-------------|
| fact_id | SERIAL | NO | Primary key |
| year_id | INTEGER | NO | FK to dim_year |
| state_id | INTEGER | NO | FK to dim_state |
| sex_id | INTEGER | YES | FK to dim_sex |
| education_id | INTEGER | YES | FK to dim_education |
| age_group_10_id | INTEGER | YES | FK to dim_age_group_10 |
| age_group_5_id | INTEGER | YES | FK to dim_age_group_5 |
| race_id | INTEGER | YES | FK to dim_race |
| underlying_cause_id | INTEGER | YES | FK to dim_underlying_cause |
| deaths | INTEGER | YES | Number of deaths |
| population | INTEGER | YES | Population at risk |
| crude_rate | NUMERIC(10,5) | YES | Per 100,000 population |
| crude_rate_lower_ci | NUMERIC(10,5) | YES | 95% confidence interval lower |
| crude_rate_upper_ci | NUMERIC(10,5) | YES | 95% confidence interval upper |
| crude_rate_se | NUMERIC(10,5) | YES | Standard error |
| age_adjusted_rate | NUMERIC(10,5) | YES | Standardized to 2000 US population |
| age_adjusted_rate_lower_ci | NUMERIC(10,5) | YES | 95% CI lower |
| age_adjusted_rate_upper_ci | NUMERIC(10,5) | YES | 95% CI upper |
| age_adjusted_rate_se | NUMERIC(10,5) | YES | Standard error |
| source_file | VARCHAR(255) | NO | CSV filename |
| loaded_at | TIMESTAMP | YES | Load timestamp |

**Total fact records:** ~1,900,000

### Views

**mortality_with_dimensions** - Convenience view
- Joins fact table with all dimensions
- Returns readable column names (e.g., `state_name` instead of `state_id`)
- Useful for simple queries without joins

---

## Loading Data

### Setup Command

```bash
python src/create_database.py [OPTIONS]
```

### Options

| Option | Purpose | Example |
|--------|---------|---------|
| `--setup` | Create PostgreSQL role (requires sudo) | `--setup` |
| `--drop` | Drop existing tables before reload | `--drop` |
| `--database NAME` | Custom database name | `--database my_db` |

### Common Scenarios

#### First-Time Setup (Creates Everything)
```bash
python src/create_database.py --setup --drop
```
- Creates PostgreSQL role if needed
- Creates database
- Creates schema
- Loads all 55 CSV files

#### Reload Existing Database
```bash
python src/create_database.py --drop
```
- Drops existing tables
- Recreates schema
- Reloads data
- Assumes role and database already exist

#### Add New CSV Files
```bash
# 1. Add CSV files to data/
# 2. Run without --drop to append (or with --drop to rebuild)
python src/create_database.py --drop
```

#### Use Custom Database Name
```bash
python src/create_database.py --setup --drop --database mortality_v2
```

### Loaded Files

**55 CSV files automatically discovered from `data/` directory:**

**National Aggregates:**
- `Multiple Cause of Death..._national_year.csv`
- `Multiple Cause of Death..._national_pooled_sex.csv`
- `Multiple Cause of Death..._national_race6.csv`
- `Multiple Cause of Death..._national_10age_sex.csv`

**State-Level:**
- `Multiple Cause of Death..._state_year.csv`
- `Multiple Cause of Death..._state_sex.csv`
- `Multiple Cause of Death..._state_race6.csv`
- `Multiple Cause of Death..._state_10age*.csv`
- Plus underlying cause and all-cause variants

**Year-Level:**
- `Multiple Cause of Death..._year_*.csv` (various dimensions)
- `Multiple Cause of Death..._year_underlying_cause.csv`

**Plus variants:**
- `*_all_mortality.csv` (all causes)
- `*_underlying.csv` (G20 as underlying cause)

---

## Python API Reference

### Connection and Initialization

```python
from src.query_database import MortalityQuery

# Create connection
q = MortalityQuery(database="cdc_mortality")

# Close when done (always!)
q.close()
```

### Available Methods

#### Basic Queries

```python
# Deaths by state and year
df = q.deaths_by_state_year(year=2024, state_name=None)

# Rates by demographic dimension
df = q.crude_rates_by_sex(year=None, state_name=None)
df = q.crude_rates_by_race(year=None, state_name=None)
df = q.crude_rates_by_age_group(age_group_type="10", year=None, state_name=None)
df = q.crude_rates_by_cause(year=None, state_name=None, limit=20)
df = q.crude_rates_by_education(year=None, state_name=None)
```

#### Advanced Queries

```python
# Custom filtering and aggregation
df = q.query_facts(
    filters={"year": 2024, "state_name": "California"},
    group_by=["sex_name", "age_group_10_name"],
    aggregations={"deaths": "sum", "crude_rate": "avg"}
)
```

#### Exploration

```python
# Get available dimension values
dims = q.get_available_dimensions()
print(dims['states'])      # List of states
print(dims['years'])       # List of years
print(dims['sexes'])       # List of sex values
print(dims['causes'])      # List of causes (top 100)
```

### Method Details

#### `deaths_by_state_year(year=None, state_name=None)`
Returns deaths and crude rates by state and year.

**Parameters:**
- `year` (int, optional): Specific year (default: all years)
- `state_name` (str, optional): Specific state (default: all states)

**Returns:** DataFrame with columns:
- year, state_name, state_code, deaths, population, crude_rate, age_adjusted_rate

```python
# Example: 2024 data for all states
df = q.deaths_by_state_year(year=2024)

# Example: All years for California
df = q.deaths_by_state_year(state_name="California")

# Example: Specific state and year
df = q.deaths_by_state_year(year=2024, state_name="New York")
```

#### `crude_rates_by_sex(year=None, state_name=None)`
Returns death rates by sex.

**Returns:** DataFrame with columns:
- sex_name, sex_code, year, deaths, population, crude_rate, age_adjusted_rate

```python
df = q.crude_rates_by_sex(year=2024)
```

#### `crude_rates_by_race(year=None, state_name=None)`
Returns death rates by race/ethnicity.

**Returns:** DataFrame with columns:
- race_name, race_code, year, deaths, population, crude_rate, age_adjusted_rate

```python
df = q.crude_rates_by_race(year=2024)
```

#### `crude_rates_by_age_group(age_group_type="10", year=None, state_name=None)`
Returns death rates by age group.

**Parameters:**
- `age_group_type` ("10" or "5"): Age group granularity
- `year` (int, optional): Specific year
- `state_name` (str, optional): Specific state

**Returns:** DataFrame with age-specific rates

```python
df = q.crude_rates_by_age_group(age_group_type="10", year=2024)
df = q.crude_rates_by_age_group(age_group_type="5", year=2024)
```

#### `crude_rates_by_cause(year=None, state_name=None, limit=20)`
Returns leading causes of death.

**Parameters:**
- `limit` (int): Number of causes to return (default: 20)
- `year` (int, optional): Specific year
- `state_name` (str, optional): Specific state

**Returns:** DataFrame with cause, deaths, rates

```python
df = q.crude_rates_by_cause(year=2024, limit=10)
```

#### `query_facts(filters={}, group_by=[], aggregations={})`
Advanced query builder for custom aggregations.

**Parameters:**
- `filters` (dict): Column name → value(s) for filtering
- `group_by` (list): Column names to group by
- `aggregations` (dict): Column → aggregation function

**Returns:** Grouped DataFrame

```python
# Deaths by state, sex, and year (2020-2024)
df = q.query_facts(
    filters={"year": [2020, 2021, 2022, 2023, 2024]},
    group_by=["year", "state_name", "sex_name"],
    aggregations={"deaths": "sum", "population": "sum", "crude_rate": "avg"}
)
```

#### `get_available_dimensions()`
Returns all unique values for each dimension.

**Returns:** Dictionary with:
- `years`: List of years
- `states`: List of state names
- `sexes`: List of sex values
- `races`: List of race values
- `causes`: List of top 100 causes
- `educations`: List of education levels
- `age_groups_10`: 10-year age groups
- `age_groups_5`: 5-year age groups

```python
dims = q.get_available_dimensions()
print(len(dims['states']))  # 51
print(dims['years'])        # [2018, 2019, ..., 2024]
```

---

## Data Quality & Notes

### Age-Adjusted Rates

**Standard:** 2000 US Census population  
**Availability:** Available for all aggregate records  
**NULL values:** Indicate CDC suppression for small cell counts

### CDC Data Suppression

**Rates are suppressed (NULL) when:**
- Deaths < 10
- Cell size too small
- Confidentiality concerns

**How to handle:**
- Keep NULL values to show evidence gaps
- Don't interpolate or assume zero
- Document suppression in your analysis

### Crude vs. Age-Adjusted Rates

**Crude Rate:** Raw deaths per 100,000 population
- Use when: Populations have similar age structures
- Varies with population age distribution

**Age-Adjusted Rate:** Standardized to 2000 US population
- Use when: Comparing populations with different ages
- Controls for demographic differences
- Recommended for geographic comparisons

### Data Completeness

```sql
-- Check for missing values by year
SELECT 
    year,
    COUNT(*) as records,
    COUNT(deaths) as deaths_recorded,
    COUNT(crude_rate) as rates_calculated,
    COUNT(age_adjusted_rate) as age_adj_rates
FROM mortality_facts
GROUP BY year;
```

### Source Files

Each record has a `source_file` column indicating the original CSV:
```python
df = q.query_facts(
    filters={"year": 2024},
    group_by=["source_file"],
    aggregations={"deaths": "count"}
)
print(df)  # Shows which files contributed to 2024 data
```
---

## Maintenance

### Verify Database Health
```bash
# Connect to database
psql -d cdc_mortality

# Check table sizes
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename))
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

# Count records
SELECT COUNT(*) FROM mortality_facts;
```

### Backup Database
```bash
# Backup
pg_dump cdc_mortality > cdc_mortality_backup.sql

# Restore
psql -d cdc_mortality -f cdc_mortality_backup.sql
```

---

**For getting started quickly, see [GETTING_STARTED.md](GETTING_STARTED.md)**  
**For project context, see [README.md](README.md)**


## Database Size

- Approximately 1-2 million fact records
- Dimension tables: ~50-100 KB each
- Total database size: ~500 MB - 1 GB (depending on data version)

## Support Files

- **For Data Processing**: See `src/data_processing.py`
- **For Quality Checks**: See `src/data_quality.py`
- **For Statistical Analysis**: See `src/statistical_analysis.py`


