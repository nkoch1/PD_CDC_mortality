-- ============================================================================
-- SAMPLE QUERIES FOR CDC MORTALITY DATABASE
-- ============================================================================
-- This file demonstrates common queries on the normalized mortality schema.
-- All queries use the mortality_with_dimensions view which joins all dimensions.

-- ============================================================================
-- 1. BASIC AGGREGATIONS
-- ============================================================================

-- Total deaths by year (national level)
SELECT 
    y.year,
    SUM(f.deaths) as total_deaths,
    SUM(f.population) as total_population,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year IS NOT NULL
GROUP BY y.year
ORDER BY y.year DESC;

-- Deaths by state and year (top 5 states by deaths in 2024)
SELECT 
    s.state_name,
    y.year,
    SUM(f.deaths) as total_deaths,
    SUM(f.population) as total_population,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_year y ON f.year_id = y.year_id
LEFT JOIN dim_state s ON f.state_id = s.state_id
WHERE y.year = 2024 AND s.state_name IS NOT NULL
GROUP BY s.state_name, y.year
ORDER BY total_deaths DESC
LIMIT 5;

-- ============================================================================
-- 2. DEMOGRAPHIC BREAKDOWNS
-- ============================================================================

-- Deaths by sex (2024)
SELECT 
    sx.sex_name,
    SUM(f.deaths) as total_deaths,
    SUM(f.population) as total_population,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate,
    ROUND(COUNT(*) FILTER (WHERE f.deaths IS NOT NULL)::numeric / 
          COUNT(*)::numeric * 100, 2) as coverage_pct
FROM mortality_facts f
LEFT JOIN dim_sex sx ON f.sex_id = sx.sex_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND sx.sex_name IS NOT NULL
GROUP BY sx.sex_name
ORDER BY total_deaths DESC;

-- Deaths by age group (2024, 10-year groups)
SELECT 
    ag10.age_group_10_name,
    SUM(f.deaths) as total_deaths,
    SUM(f.population) as total_population,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_age_group_10 ag10 ON f.age_group_10_id = ag10.age_group_10_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND ag10.age_group_10_name IS NOT NULL
GROUP BY ag10.age_group_10_name
ORDER BY ag10.age_group_10_name;

-- Deaths by race (2024)
SELECT 
    r.race_name,
    SUM(f.deaths) as total_deaths,
    SUM(f.population) as total_population,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_race r ON f.race_id = r.race_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND r.race_name IS NOT NULL
GROUP BY r.race_name
ORDER BY total_deaths DESC;

-- Deaths by education level (2024)
SELECT 
    e.education_name,
    SUM(f.deaths) as total_deaths,
    SUM(f.population) as total_population,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_education e ON f.education_id = e.education_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND e.education_name IS NOT NULL
GROUP BY e.education_name
ORDER BY total_deaths DESC;

-- ============================================================================
-- 3. CAUSE OF DEATH ANALYSIS
-- ============================================================================

-- Top 10 underlying causes of death (2024)
SELECT 
    uc.underlying_cause_name,
    SUM(f.deaths) as total_deaths,
    ROUND(SUM(f.deaths)::numeric / 
          (SELECT SUM(deaths) FROM mortality_facts f2 
           LEFT JOIN dim_year y2 ON f2.year_id = y2.year_id 
           WHERE y2.year = 2024)::numeric * 100, 2) as pct_total,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_underlying_cause uc ON f.underlying_cause_id = uc.underlying_cause_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND uc.underlying_cause_name IS NOT NULL
GROUP BY uc.underlying_cause_name
ORDER BY total_deaths DESC
LIMIT 10;

-- Top causes of death by state (California, 2024)
SELECT 
    uc.underlying_cause_name,
    SUM(f.deaths) as total_deaths,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_underlying_cause uc ON f.underlying_cause_id = uc.underlying_cause_id
LEFT JOIN dim_state s ON f.state_id = s.state_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND s.state_name = 'California' AND uc.underlying_cause_name IS NOT NULL
GROUP BY uc.underlying_cause_name
ORDER BY total_deaths DESC
LIMIT 10;

-- ============================================================================
-- 4. TREND ANALYSIS
-- ============================================================================

-- Death rate trends by sex (2018-2024)
SELECT 
    sx.sex_name,
    y.year,
    SUM(f.deaths) as total_deaths,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_sex sx ON f.sex_id = sx.sex_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE sx.sex_name IS NOT NULL AND y.year IS NOT NULL
GROUP BY sx.sex_name, y.year
ORDER BY sx.sex_name, y.year;

-- Death rate trends by state (compare 2018 vs 2024)
SELECT 
    s.state_name,
    y.year,
    SUM(f.deaths) as total_deaths,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_state s ON f.state_id = s.state_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE s.state_name IS NOT NULL AND y.year IN (2018, 2024)
GROUP BY s.state_name, y.year
ORDER BY s.state_name, y.year;

-- ============================================================================
-- 5. COMPARATIVE ANALYSIS
-- ============================================================================

-- Compare death rates: Males vs Females by state (2024)
SELECT 
    s.state_name,
    SUM(f.deaths) FILTER (WHERE sx.sex_name = 'Male') as male_deaths,
    SUM(f.deaths) FILTER (WHERE sx.sex_name = 'Female') as female_deaths,
    ROUND(AVG(f.crude_rate) FILTER (WHERE sx.sex_name = 'Male'), 2) as male_crude_rate,
    ROUND(AVG(f.crude_rate) FILTER (WHERE sx.sex_name = 'Female'), 2) as female_crude_rate
FROM mortality_facts f
LEFT JOIN dim_state s ON f.state_id = s.state_id
LEFT JOIN dim_sex sx ON f.sex_id = sx.sex_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND s.state_name IS NOT NULL AND sx.sex_name IS NOT NULL
GROUP BY s.state_name
ORDER BY s.state_name;

-- Death rates by age group and sex (2024)
SELECT 
    ag10.age_group_10_name,
    sx.sex_name,
    SUM(f.deaths) as total_deaths,
    ROUND(AVG(f.crude_rate), 2) as avg_crude_rate
FROM mortality_facts f
LEFT JOIN dim_age_group_10 ag10 ON f.age_group_10_id = ag10.age_group_10_id
LEFT JOIN dim_sex sx ON f.sex_id = sx.sex_id
LEFT JOIN dim_year y ON f.year_id = y.year_id
WHERE y.year = 2024 AND ag10.age_group_10_name IS NOT NULL AND sx.sex_name IS NOT NULL
GROUP BY ag10.age_group_10_name, sx.sex_name
ORDER BY ag10.age_group_10_name, sx.sex_name;

-- ============================================================================
-- 6. DATA QUALITY CHECKS
-- ============================================================================

-- Check for missing/NULL dimensions
SELECT 
    'Year' as dimension,
    COUNT(*) FILTER (WHERE year_id IS NULL) as null_count,
    COUNT(*) as total_count,
    ROUND(100.0 * COUNT(*) FILTER (WHERE year_id IS NULL) / COUNT(*), 2) as null_pct
FROM mortality_facts
UNION ALL
SELECT 'State', COUNT(*) FILTER (WHERE state_id IS NULL), COUNT(*), 
    ROUND(100.0 * COUNT(*) FILTER (WHERE state_id IS NULL) / COUNT(*), 2)
FROM mortality_facts
UNION ALL
SELECT 'Sex', COUNT(*) FILTER (WHERE sex_id IS NULL), COUNT(*), 
    ROUND(100.0 * COUNT(*) FILTER (WHERE sex_id IS NULL) / COUNT(*), 2)
FROM mortality_facts
UNION ALL
SELECT 'Education', COUNT(*) FILTER (WHERE education_id IS NULL), COUNT(*), 
    ROUND(100.0 * COUNT(*) FILTER (WHERE education_id IS NULL) / COUNT(*), 2)
FROM mortality_facts
UNION ALL
SELECT 'Age Group (10-year)', COUNT(*) FILTER (WHERE age_group_10_id IS NULL), COUNT(*), 
    ROUND(100.0 * COUNT(*) FILTER (WHERE age_group_10_id IS NULL) / COUNT(*), 2)
FROM mortality_facts
UNION ALL
SELECT 'Underlying Cause', COUNT(*) FILTER (WHERE underlying_cause_id IS NULL), COUNT(*), 
    ROUND(100.0 * COUNT(*) FILTER (WHERE underlying_cause_id IS NULL) / COUNT(*), 2)
FROM mortality_facts
ORDER BY dimension;

-- Summary statistics by source file
SELECT 
    source_file,
    COUNT(*) as row_count,
    SUM(deaths) as total_deaths,
    ROUND(AVG(crude_rate), 2) as avg_crude_rate,
    MIN(crude_rate) as min_crude_rate,
    MAX(crude_rate) as max_crude_rate
FROM mortality_facts
WHERE source_file IS NOT NULL
GROUP BY source_file
ORDER BY source_file;

-- ============================================================================
-- 7. CONVENIENCE QUERIES USING THE VIEW
-- ============================================================================

-- Query using the mortality_with_dimensions view (simpler syntax)
SELECT 
    state_name,
    year,
    sex_name,
    SUM(deaths) as total_deaths,
    ROUND(AVG(crude_rate), 2) as avg_crude_rate
FROM mortality_with_dimensions
WHERE year = 2024 AND state_name = 'New York' AND sex_name IS NOT NULL
GROUP BY state_name, year, sex_name
ORDER BY sex_name;
