# Getting Started with CDC Mortality Analysis

**Complete installation and setup guide to get the database running and start analyzing in 5 minutes.**

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Before You Start](#before-you-start)
3. [Installation](#installation)
4. [Quick Start (5 Minutes)](#quick-start-5-minutes)
5. [Verify Installation](#verify-installation)
6. [Configuration (Optional)](#configuration-optional)
7. [First Analysis](#first-analysis)
8. [Troubleshooting](#troubleshooting)
9. [Available Python Query Methods](#available-python-query-methods)
10. [Quick Reference](#quick-reference)
11. [Common Python Patterns](#common-python-patterns)
12. [Next Steps](#next-steps)

---

## Prerequisites

### System Requirements
- **PostgreSQL** 12+ (installed and running)
- **Python** 3.9+
- **Git** (for version control)
- **~500 MB** disk space (for data files and database)
- **Sudo access** (recommended for --setup flag; optional if database already exists)

### Pre-Flight Checks

```bash
# Check PostgreSQL is installed and running
psql --version
sudo systemctl status postgresql

# Check Python
python3 --version

# Check pip
pip --version
```

If PostgreSQL is not running, start it:

```bash
# Start PostgreSQL (varies by OS)
# macOS: brew services start postgresql
# Ubuntu: sudo systemctl start postgresql
# Windows: Search "Services" → Start PostgreSQL
```

---

## Before You Start

### Verify PostgreSQL is Running

```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Start if not running
sudo systemctl start postgresql
```

### File System Check

Ensure you have CSV data files in `/data/`:

```bash
cd /home/nils/Projects/RWD/PD_CDC_underlying_cause_of_death
ls -la data/ | head

# Should show 55+ CSV files (Multiple Cause of Death, ...)
```

---

## Installation

### Step 1: Set Up Python Virtual Environment

The recommended approach uses a Python virtual environment to isolate dependencies:

```bash
cd /home/nils/Projects/RWD/PD_CDC_underlying_cause_of_death

# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

# Verify installation
python -c "import psycopg2, pandas; print('✓ Dependencies installed')"
```

**On Windows:**
```bash
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Alternative Installation Methods:**

<details>
<summary><b>Option B: System-wide (requires venv or --break-system-packages)</b></summary>

```bash
pip install --user -r requirements.txt
```
</details>

<details>
<summary><b>Option C: Using apt (Debian/Ubuntu only)</b></summary>

```bash
sudo apt-get install python3-psycopg2 python3-pandas python3-plotly
```
</details>

---

## Quick Start (5 Minutes)

### Step 2: Create Database and Load Data

```bash
# Ensure virtual environment is activated
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Create database with --setup (creates PostgreSQL role and database)
# This requires sudo access; use --drop to rebuild existing database
python src/create_database.py --setup --drop
```

**What this command does:**
1. Creates a PostgreSQL user (role) if needed
2. Creates the `cdc_mortality` database
3. Drops old tables if `--drop` is used
4. Creates normalized schema (8 dimensions + 1 fact table)
5. Loads all 55 CSV files from `/data/`
6. Displays summary statistics

**Expected output:**
```
INFO: Creating PostgreSQL role (if needed)...
INFO: Creating database 'cdc_mortality'...
INFO: Creating normalized schema...
INFO: Processing Multiple Cause of Death, 2018-2024, Single Race_national_year.csv...
INFO:   Loaded 7 rows
INFO: Processing Multiple Cause of Death, 2018-2024, Single Race_state_year.csv...
INFO:   Loaded 408 rows
...
INFO: Successfully loaded 1,900,000+ total rows
INFO:   Years: 2018-2024
INFO:   States: 51 (50 + DC)
INFO:   Data files: 55 CSV files
```

**Alternative: If database already exists (no sudo needed):**

```bash
# Just load the schema and data (no role/database creation)
python src/create_database.py --drop
```

**Specify a custom database name:**

```bash
python src/create_database.py --setup --database my_custom_db
```

### Step 3: Query the Data (Verify It Works)

```bash
# Keep virtual environment activated

python3 << 'EOF'
from src.query_database import MortalityQuery

# Connect to database
q = MortalityQuery("cdc_mortality")

# Example: Deaths by state in 2024
df = q.deaths_by_state_year(year=2024)
print("\nTop 10 States by Deaths (2024):")
print(df[['state_name', 'deaths', 'crude_rate']].head(10))

# Close connection
q.close()
EOF
```

**Expected output:**
```
Top 10 States by Deaths (2024):
        state_name  deaths  crude_rate
0       California   12345        10.5
1           Texas    11234         9.8
2         Florida   10123         8.9
...
```

---

## Verify Installation

### Check Database Exists

```bash
# Should return: cdc_mortality
psql -l | grep cdc_mortality
```

### Count Loaded Rows

```bash
# Should show ~1,900,000 rows
psql -d cdc_mortality -c "SELECT COUNT(*) as total_rows FROM mortality_facts;"
```

### Check Dimension Tables

```bash
psql -d cdc_mortality << EOF
SELECT 
    (SELECT COUNT(*) FROM dim_year) as years,
    (SELECT COUNT(*) FROM dim_state) as states,
    (SELECT COUNT(*) FROM dim_sex) as sexes,
    (SELECT COUNT(*) FROM dim_underlying_cause) as causes;
EOF
```

Expected output:
```
 years | states | sexes | causes
-------+--------+-------+--------
     7 |     51 |     3 |  5000+
```

### List Available States (Python)

```python
from src.query_database import MortalityQuery
q = MortalityQuery("cdc_mortality")
dims = q.get_available_dimensions()
print("Available states:")
print(dims['states'])
q.close()
```

### Run Quick Test Script

Create `test_install.py`:

```python
#!/usr/bin/env python3
"""Quick test of database installation."""

from src.query_database import MortalityQuery
import sys

try:
    print("Testing database connection...")
    q = MortalityQuery("cdc_mortality")
    
    print("✓ Connected to cdc_mortality database")
    
    # Test a query
    df = q.deaths_by_state_year(year=2024)
    print(f"✓ Query successful: {len(df)} records for 2024")
    
    # Show available dimensions
    dims = q.get_available_dimensions()
    print(f"✓ Available dimensions:")
    for key, values in dims.items():
        print(f"  - {key}: {len(values)} values")
    
    print("\n✓ Installation successful!")
    q.close()
    sys.exit(0)
    
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)
```

Run it:

```bash
python3 test_install.py
```

---

## Configuration (Optional)

### Environment Variables

Control PostgreSQL connection settings:

```bash
export PGHOST=localhost
export PGPORT=5432
export PGUSER=your_username
export PGPASSWORD=your_password  # Not recommended for security

# Then run commands as normal
python src/create_database.py --drop
psql -d cdc_mortality
```

### Create .pgpass for Password-Less Connection (Optional)

Avoid entering password repeatedly:

```bash
# Create ~/.pgpass file
cat > ~/.pgpass << 'EOF'
localhost:5432:*:username:password
EOF

# Make it readable only by you (security requirement)
chmod 600 ~/.pgpass

# Now psql and Python will use this for authentication
psql -d cdc_mortality  # No password prompt
```

---

### Common Use Cases

#### 1. Deaths by State (2024)
```python
from src.query_database import MortalityQuery
q = MortalityQuery("cdc_mortality")

# Get 2024 data
df = q.deaths_by_state_year(year=2024)
print(df[['state_name', 'deaths', 'population', 'crude_rate']])

q.close()
```

#### 2. Trends Over Time (Single State)
```python
# Deaths by year for New York
df = q.query_facts(
    filters={"state_name": "New York"},
    group_by=["year"],
    aggregations={"deaths": "sum", "crude_rate": "avg"}
)
print(df.sort_values("year"))
```

#### 3. Deaths by Sex
```python
# 2024 breakdown by sex
df = q.crude_rates_by_sex(year=2024)
print(df[['sex_name', 'deaths', 'crude_rate', 'age_adjusted_rate']])
```

#### 4. Top Causes of Death
```python
# Top 10 causes in 2024
df = q.crude_rates_by_cause(year=2024, limit=10)
print(df[['underlying_cause_name', 'deaths', 'crude_rate']])
```

#### 5. Deaths by Race/Ethnicity
```python
# 2024 by race
df = q.crude_rates_by_race(year=2024)
print(df[['race_name', 'deaths', 'crude_rate']])
```

#### 6. Export to CSV
```python
# Save results
df = q.deaths_by_state_year(year=2024)
df.to_csv("deaths_by_state_2024.csv", index=False)
print("Saved to deaths_by_state_2024.csv")
```

### SQL Queries

If you prefer raw SQL:

```bash
psql -d cdc_mortality << 'EOF'
-- Deaths by state, top 10
SELECT state_name, SUM(deaths) as total_deaths
FROM mortality_with_dimensions
WHERE year = 2024
GROUP BY state_name
ORDER BY total_deaths DESC
LIMIT 10;
EOF
```

---

## Troubleshooting

### "FATAL: role does not exist"

**Problem:** PostgreSQL role not set up correctly

**Solution:**
```bash
# Use --setup to create the role
python src/create_database.py --setup --drop
```

### "psycopg2 not found"

**Problem:** Python dependencies not installed

**Solution:**
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### "Could not connect to database"

**Problem:** PostgreSQL not running

**Solution:**
```bash
# Check PostgreSQL service
psql --version

# Start PostgreSQL (varies by OS)
# macOS: brew services start postgresql
# Ubuntu: sudo systemctl start postgresql
# Windows: Search "Services" → Start PostgreSQL
```

### "CDC footer marker not found"

**Problem:** CSV files are corrupted or incomplete

**Solution:**
```bash
# Verify CSV files in data/
ls -la data/ | head

# Download fresh CSV files from CDC if needed
# Then reload:
python src/create_database.py --drop
```

### "Database already exists"

**Problem:** Database exists but schema is old

**Solution:**
```bash
# Rebuild with --drop flag
python src/create_database.py --setup --drop
```

### Python "ModuleNotFoundError"

**Problem:** Python path incorrect or dependencies missing

**Solution:**
```bash
# From project root directory
cd /home/nils/Projects/RWD/PD_CDC_underlying_cause_of_death

# Check Python path
python -c "import sys; print(sys.path)"

# Reinstall requirements
pip install --force-reinstall -r requirements.txt
```

---

## Available Python Query Methods

```python
from src.query_database import MortalityQuery
q = MortalityQuery("cdc_mortality")

# Basic queries
q.deaths_by_state_year(year=None, state_name=None)
q.crude_rates_by_sex(year=None, state_name=None)
q.crude_rates_by_race(year=None, state_name=None)
q.crude_rates_by_age_group(age_group_type="10", year=None, state_name=None)
q.crude_rates_by_cause(year=None, state_name=None, limit=20)
q.crude_rates_by_education(year=None, state_name=None)

# Advanced queries
q.query_facts(filters={}, group_by=[], aggregations={})
q.get_available_dimensions()

# Always close when done
q.close()
```

---

## Next Steps

### For Data Exploration
1. Run the common use cases above
2. Modify queries to explore your questions
3. Export results to CSV for further analysis

### For Deep Dive
1. Read [DATABASE.md](DATABASE.md) - Database schema and design
2. Read [README.md](README.md) - Project overview and analysis
3. Explore `notebooks/` for complete analytical examples

### For Advanced Users
1. Write custom SQL in `psql` command line
2. Build Python scripts using `src/query_database.py`
3. Contribute to analysis in `notebooks/`

### Dataset Details
- **Source:** CDC Wonder (Multiple Cause of Death)
- **Coverage:** 2018-2024
- **Geography:** 50 US states + DC
- **Measures:** Deaths, population, crude rates, age-adjusted rates
- **Dimensions:** Year, state, sex, race, age group, education, cause

---

## Quick Reference

| Task | Command |
|------|---------|
| Activate environment | `source .venv/bin/activate` |
| Load database | `python src/create_database.py --setup --drop` |
| Query with Python | `python3` → `from src.query_database import MortalityQuery` |
| Query with SQL | `psql -d cdc_mortality` |
| Get help | `python src/create_database.py --help` |
| Deactivate env | `deactivate` |

---

## Common Python Patterns

### Pattern 1: Simple Query + Print
```python
from src.query_database import MortalityQuery
q = MortalityQuery("cdc_mortality")
df = q.deaths_by_state_year(year=2024)
print(df)
q.close()
```

### Pattern 2: Filter + Aggregate + Export
```python
q = MortalityQuery("cdc_mortality")
df = q.query_facts(
    filters={"year": 2024, "state_name": "New York"},
    group_by=["sex_name"],
    aggregations={"deaths": "sum", "crude_rate": "avg"}
)
df.to_csv("ny_2024_by_sex.csv")
q.close()
```

### Pattern 3: Trend Analysis
```python
q = MortalityQuery("cdc_mortality")
df = q.query_facts(
    filters={"state_name": "California"},
    group_by=["year", "sex_name"],
    aggregations={"deaths": "sum", "population": "sum"}
)
df.to_csv("ca_trends.csv")
q.close()
```

---

## Support

- **Setup issues:** See [Troubleshooting](#troubleshooting) above
- **Database structure:** See [DATABASE.md](DATABASE.md)
- **Project context:** See [README.md](README.md)
- **Example analyses:** See `notebooks/` directory

---

**Ready to analyze?** Start with the Quick Start section and run your first query!

