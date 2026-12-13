-- Normalized Star Schema for CDC Mortality Data
-- This schema consolidates all filtered mortality datasets into a fact table
-- with separate dimension tables for each attribute

-- ============================================================================
-- DIMENSION TABLES
-- ============================================================================

CREATE TABLE dim_year (
    year_id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL UNIQUE,
    year_code VARCHAR(10)
);

CREATE TABLE dim_state (
    state_id SERIAL PRIMARY KEY,
    state_code VARCHAR(2),
    state_name VARCHAR(50),
    UNIQUE (state_code, state_name)
);

CREATE TABLE dim_sex (
    sex_id SERIAL PRIMARY KEY,
    sex_code VARCHAR(10),
    sex_name VARCHAR(50),
    UNIQUE (sex_code, sex_name)
);

CREATE TABLE dim_education (
    education_id SERIAL PRIMARY KEY,
    education_code VARCHAR(10),
    education_name VARCHAR(255),
    UNIQUE (education_code, education_name)
);

CREATE TABLE dim_age_group_10 (
    age_group_10_id SERIAL PRIMARY KEY,
    age_group_10_code VARCHAR(10),
    age_group_10_name VARCHAR(100),
    UNIQUE (age_group_10_code, age_group_10_name)
);

CREATE TABLE dim_age_group_5 (
    age_group_5_id SERIAL PRIMARY KEY,
    age_group_5_code VARCHAR(10),
    age_group_5_name VARCHAR(100),
    UNIQUE (age_group_5_code, age_group_5_name)
);

CREATE TABLE dim_race (
    race_id SERIAL PRIMARY KEY,
    race_code VARCHAR(10),
    race_name VARCHAR(100),
    UNIQUE (race_code, race_name)
);

CREATE TABLE dim_underlying_cause (
    underlying_cause_id SERIAL PRIMARY KEY,
    underlying_cause_code VARCHAR(10),
    underlying_cause_name VARCHAR(500),
    UNIQUE (underlying_cause_code, underlying_cause_name)
);

-- ============================================================================
-- FACT TABLE
-- ============================================================================

CREATE TABLE mortality_facts (
    fact_id BIGSERIAL PRIMARY KEY,
    
    -- Dimension foreign keys (nullable if not applicable for this record)
    year_id INTEGER REFERENCES dim_year(year_id),
    state_id INTEGER REFERENCES dim_state(state_id),
    sex_id INTEGER REFERENCES dim_sex(sex_id),
    education_id INTEGER REFERENCES dim_education(education_id),
    age_group_10_id INTEGER REFERENCES dim_age_group_10(age_group_10_id),
    age_group_5_id INTEGER REFERENCES dim_age_group_5(age_group_5_id),
    race_id INTEGER REFERENCES dim_race(race_id),
    underlying_cause_id INTEGER REFERENCES dim_underlying_cause(underlying_cause_id),
    
    -- Measures
    deaths INTEGER,
    population BIGINT,
    crude_rate NUMERIC(12, 5),
    crude_rate_lower_ci NUMERIC(12, 5),
    crude_rate_upper_ci NUMERIC(12, 5),
    crude_rate_se NUMERIC(12, 5),
    age_adjusted_rate NUMERIC(12, 5),
    age_adjusted_rate_lower_ci NUMERIC(12, 5),
    age_adjusted_rate_upper_ci NUMERIC(12, 5),
    age_adjusted_rate_se NUMERIC(12, 5),
    
    -- Metadata
    source_file VARCHAR(255),
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES
-- ============================================================================

CREATE INDEX idx_mortality_year ON mortality_facts(year_id);
CREATE INDEX idx_mortality_state ON mortality_facts(state_id);
CREATE INDEX idx_mortality_sex ON mortality_facts(sex_id);
CREATE INDEX idx_mortality_education ON mortality_facts(education_id);
CREATE INDEX idx_mortality_age_10 ON mortality_facts(age_group_10_id);
CREATE INDEX idx_mortality_age_5 ON mortality_facts(age_group_5_id);
CREATE INDEX idx_mortality_race ON mortality_facts(race_id);
CREATE INDEX idx_mortality_cause ON mortality_facts(underlying_cause_id);
CREATE INDEX idx_mortality_dimensions ON mortality_facts(year_id, state_id, sex_id);

-- ============================================================================
-- VIEWS FOR CONVENIENCE QUERIES
-- ============================================================================

CREATE VIEW mortality_with_dimensions AS
SELECT
    f.fact_id,
    y.year,
    s.state_name,
    s.state_code,
    sx.sex_name,
    sx.sex_code,
    e.education_name,
    e.education_code,
    ag10.age_group_10_name,
    ag10.age_group_10_code,
    ag5.age_group_5_name,
    ag5.age_group_5_code,
    r.race_name,
    r.race_code,
    uc.underlying_cause_name,
    uc.underlying_cause_code,
    f.deaths,
    f.population,
    f.crude_rate,
    f.crude_rate_lower_ci,
    f.crude_rate_upper_ci,
    f.crude_rate_se,
    f.age_adjusted_rate,
    f.age_adjusted_rate_lower_ci,
    f.age_adjusted_rate_upper_ci,
    f.age_adjusted_rate_se,
    f.source_file,
    f.loaded_at
FROM mortality_facts f
LEFT JOIN dim_year y ON f.year_id = y.year_id
LEFT JOIN dim_state s ON f.state_id = s.state_id
LEFT JOIN dim_sex sx ON f.sex_id = sx.sex_id
LEFT JOIN dim_education e ON f.education_id = e.education_id
LEFT JOIN dim_age_group_10 ag10 ON f.age_group_10_id = ag10.age_group_10_id
LEFT JOIN dim_age_group_5 ag5 ON f.age_group_5_id = ag5.age_group_5_id
LEFT JOIN dim_race r ON f.race_id = r.race_id
LEFT JOIN dim_underlying_cause uc ON f.underlying_cause_id = uc.underlying_cause_id;
