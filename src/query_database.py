"""
Query utilities for CDC mortality database.

Provides convenient functions to query the normalized mortality database
and return results as pandas DataFrames.

Usage examples:
    >>> from query_database import MortalityQuery
    >>> q = MortalityQuery("cdc_mortality")
    
    # Deaths by state and year
    >>> df = q.deaths_by_state_year(state_name="California")
    
    # Crude rates by sex
    >>> df = q.crude_rates_by_sex(year=2024)
    
    # Custom query
    >>> df = q.query_facts(
    ...     filters={"year": [2023, 2024], "state_name": "New York"},
    ...     group_by=["year", "sex_name"],
    ...     aggregations={"deaths": "sum", "population": "sum"}
    ... )
"""

from typing import Optional, Dict, List, Any
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2 import extensions, sql

DEFAULT_DATABASE = "cdc_mortality"

# Return NUMERIC columns as floats rather than decimal.Decimal so results work
# with numpy/pandas arithmetic.
_NUMERIC_AS_FLOAT = extensions.new_type(
    extensions.DECIMAL.values,
    "NUMERIC_AS_FLOAT",
    lambda value, cursor: float(value) if value is not None else None,
)


def connect(database: str = DEFAULT_DATABASE, user: Optional[str] = None):
    """Open a connection to the PostgreSQL mortality database."""
    params = {"database": database}
    if user:
        params["user"] = user
    conn = psycopg2.connect(**params)
    extensions.register_type(_NUMERIC_AS_FLOAT, conn)
    return conn


def _frame(conn, query: str, params: Any = None) -> pd.DataFrame:
    with conn.cursor() as cur:
        cur.execute(query, params)
        columns = [col.name for col in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=columns)


def read_sql(
    query: str,
    params: Any = None,
    database: str = DEFAULT_DATABASE,
    user: Optional[str] = None,
) -> pd.DataFrame:
    """Run a query against the mortality database and return a DataFrame."""
    conn = connect(database, user)
    try:
        return _frame(conn, query, params)
    finally:
        conn.close()


class MortalityQuery:
    """Interface for querying CDC mortality database."""
    
    def __init__(self, database: str = "cdc_mortality", user: Optional[str] = None):
        """
        Initialize database connection.
        
        Args:
            database: Database name (default: cdc_mortality)
            user: PostgreSQL user (default: current user)
        """
        self.database = database
        self.user = user
        self.conn = None
        self._connect()
    
    def _connect(self):
        """Create database connection."""
        self.conn = connect(self.database, self.user)
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def _execute_query(self, query: str, params: tuple = ()) -> pd.DataFrame:
        """Execute query and return DataFrame."""
        try:
            return _frame(self.conn, query, params)
        except Exception as e:
            raise RuntimeError(f"Query failed: {e}\nQuery: {query}") from e
    
    def deaths_by_state_year(
        self,
        state_name: Optional[str] = None,
        year: Optional[int] = None,
        order_by: str = "year DESC, state_name ASC"
    ) -> pd.DataFrame:
        """
        Get deaths by state and year.
        
        Args:
            state_name: Filter to specific state (optional)
            year: Filter to specific year (optional)
            order_by: SQL ORDER BY clause
            
        Returns:
            DataFrame with columns: year, state_name, deaths, population, crude_rate, age_adjusted_rate
        """
        query = """
        SELECT DISTINCT
            year,
            state_name,
            state_code,
            deaths,
            population,
            crude_rate,
            age_adjusted_rate
        FROM mortality_with_dimensions
        WHERE state_name IS NOT NULL
        AND age_group_10_name IS NULL
        AND age_group_5_name IS NULL
        AND underlying_cause_name IS NULL
        AND sex_name IS NULL
        """
        
        params = []
        if state_name:
            query += " AND state_name = %s"
            params.append(state_name)
        if year:
            query += " AND year = %s"
            params.append(year)
        
        query += f" ORDER BY {order_by}"
        
        return self._execute_query(query, tuple(params))
    
    def crude_rates_by_sex(
        self,
        year: Optional[int] = None,
        state_name: Optional[str] = None,
        order_by: str = "sex_name ASC"
    ) -> pd.DataFrame:
        """
        Get crude death rates by sex.
        
        Args:
            year: Filter to specific year (optional)
            state_name: Filter to specific state (optional)
            order_by: SQL ORDER BY clause
            
        Returns:
            DataFrame with columns: sex_name, year, deaths, population, crude_rate, age_adjusted_rate
        """
        query = """
        SELECT DISTINCT
            sex_name,
            sex_code,
            year,
            deaths,
            population,
            crude_rate,
            age_adjusted_rate
        FROM mortality_with_dimensions
        WHERE sex_name IS NOT NULL
        AND age_group_10_name IS NULL
        AND age_group_5_name IS NULL
        AND underlying_cause_name IS NULL
        AND state_name IS NULL
        """
        
        params = []
        if year:
            query += " AND year = %s"
            params.append(year)
        if state_name:
            query += " AND state_name = %s"
            params.append(state_name)
        
        query += f" ORDER BY {order_by}"
        
        return self._execute_query(query, tuple(params))
    
    def crude_rates_by_age_group(
        self,
        age_group_type: str = "10",
        year: Optional[int] = None,
        state_name: Optional[str] = None,
        order_by: str = "age_group_name ASC"
    ) -> pd.DataFrame:
        """
        Get crude death rates by age group.
        
        Args:
            age_group_type: "5" or "10" for 5-year or 10-year age groups
            year: Filter to specific year (optional)
            state_name: Filter to specific state (optional)
            order_by: SQL ORDER BY clause
            
        Returns:
            DataFrame with columns: age_group_name, deaths, population, crude_rate, age_adjusted_rate
        """
        if age_group_type == "5":
            age_col = "age_group_5_name"
            where_clause = "age_group_5_name IS NOT NULL AND age_group_10_name IS NULL"
        elif age_group_type == "10":
            age_col = "age_group_10_name"
            where_clause = "age_group_10_name IS NOT NULL AND age_group_5_name IS NULL"
        else:
            raise ValueError("age_group_type must be '5' or '10'")
        
        query = f"""
        SELECT DISTINCT
            {age_col} as age_group_name,
            year,
            deaths,
            population,
            crude_rate,
            age_adjusted_rate
        FROM mortality_with_dimensions
        WHERE {where_clause}
        AND sex_name IS NULL
        AND underlying_cause_name IS NULL
        AND state_name IS NULL
        """
        
        params = []
        if year:
            query += " AND year = %s"
            params.append(year)
        
        query += f" ORDER BY {order_by}"
        
        return self._execute_query(query, tuple(params))
    
    def crude_rates_by_cause(
        self,
        year: Optional[int] = None,
        state_name: Optional[str] = None,
        limit: int = 20,
        order_by: str = "deaths DESC"
    ) -> pd.DataFrame:
        """
        Get crude death rates by underlying cause.
        
        Args:
            year: Filter to specific year (optional)
            state_name: Filter to specific state (optional)
            limit: Limit results to top N causes
            order_by: SQL ORDER BY clause
            
        Returns:
            DataFrame with columns: underlying_cause_name, year, deaths, population, crude_rate, age_adjusted_rate
        """
        query = """
        SELECT DISTINCT
            underlying_cause_name,
            underlying_cause_code,
            year,
            deaths,
            population,
            crude_rate,
            age_adjusted_rate
        FROM mortality_with_dimensions
        WHERE underlying_cause_name IS NOT NULL
        AND age_group_10_name IS NULL
        AND age_group_5_name IS NULL
        AND sex_name IS NULL
        AND state_name IS NULL
        """
        
        params = []
        if year:
            query += " AND year = %s"
            params.append(year)
        
        query += f" ORDER BY {order_by}"
        query += f" LIMIT {limit}"
        
        return self._execute_query(query, tuple(params))
    
    def crude_rates_by_education(
        self,
        year: Optional[int] = None,
        state_name: Optional[str] = None,
        order_by: str = "education_name ASC"
    ) -> pd.DataFrame:
        """
        Get crude death rates by education level.
        
        Args:
            year: Filter to specific year (optional)
            state_name: Filter to specific state (optional)
            order_by: SQL ORDER BY clause
            
        Returns:
            DataFrame with columns: education_name, year, deaths, population, crude_rate, age_adjusted_rate
        """
        query = """
        SELECT DISTINCT
            education_name,
            education_code,
            year,
            deaths,
            population,
            crude_rate,
            age_adjusted_rate
        FROM mortality_with_dimensions
        WHERE education_name IS NOT NULL
        AND age_group_10_name IS NULL
        AND age_group_5_name IS NULL
        AND sex_name IS NULL
        AND underlying_cause_name IS NULL
        AND state_name IS NULL
        """
        
        params = []
        if year:
            query += " AND year = %s"
            params.append(year)
        
        query += f" ORDER BY {order_by}"
        
        return self._execute_query(query, tuple(params))
    
    def crude_rates_by_race(
        self,
        year: Optional[int] = None,
        state_name: Optional[str] = None,
        order_by: str = "race_name ASC"
    ) -> pd.DataFrame:
        """
        Get crude death rates by race.
        
        Args:
            year: Filter to specific year (optional)
            state_name: Filter to specific state (optional)
            order_by: SQL ORDER BY clause
            
        Returns:
            DataFrame with columns: race_name, year, deaths, population, crude_rate, age_adjusted_rate
        """
        query = """
        SELECT DISTINCT
            race_name,
            race_code,
            year,
            deaths,
            population,
            crude_rate,
            age_adjusted_rate
        FROM mortality_with_dimensions
        WHERE race_name IS NOT NULL
        AND age_group_10_name IS NULL
        AND age_group_5_name IS NULL
        AND sex_name IS NULL
        AND underlying_cause_name IS NULL
        AND state_name IS NULL
        """
        
        params = []
        if year:
            query += " AND year = %s"
            params.append(year)
        
        query += f" ORDER BY {order_by}"
        
        return self._execute_query(query, tuple(params))
    
    def query_facts(
        self,
        filters: Optional[Dict[str, Any]] = None,
        group_by: Optional[List[str]] = None,
        aggregations: Optional[Dict[str, str]] = None,
        order_by: Optional[str] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Custom query on mortality facts with dimensions.
        
        Args:
            filters: Dict of {column_name: value_or_list}
            group_by: List of column names to group by
            aggregations: Dict of {column_name: aggregation_function}
                         Functions: sum, avg, min, max, count, etc.
            order_by: SQL ORDER BY clause
            limit: Maximum number of rows
            
        Returns:
            DataFrame with query results
            
        Example:
            >>> q.query_facts(
            ...     filters={"year": [2023, 2024], "state_name": "New York"},
            ...     group_by=["year", "state_name"],
            ...     aggregations={"deaths": "sum", "crude_rate": "avg"}
            ... )
        """
        # Build SELECT clause
        if group_by and aggregations:
            select_parts = list(group_by)
            for col, agg in aggregations.items():
                select_parts.append(f"{agg.upper()}(f.{col}) as {col}_{agg}")
            select_clause = ", ".join(select_parts)
        else:
            select_clause = "*"
        
        query = f"SELECT {select_clause} FROM mortality_with_dimensions f"
        
        # Build WHERE clause
        params = []
        where_parts = []
        
        if filters:
            for col, value in filters.items():
                if isinstance(value, (list, tuple)):
                    placeholders = ", ".join(["%s"] * len(value))
                    where_parts.append(f"f.{col} IN ({placeholders})")
                    params.extend(value)
                else:
                    where_parts.append(f"f.{col} = %s")
                    params.append(value)
        
        if where_parts:
            query += " WHERE " + " AND ".join(where_parts)
        
        # Build GROUP BY clause
        if group_by:
            query += " GROUP BY " + ", ".join(group_by)
        
        # Build ORDER BY clause
        if order_by:
            query += f" ORDER BY {order_by}"
        
        # Build LIMIT clause
        if limit:
            query += f" LIMIT {limit}"
        
        return self._execute_query(query, tuple(params))
    
    def get_available_dimensions(self) -> Dict[str, List[str]]:
        """
        Get all available values for each dimension.
        
        Returns:
            Dict mapping dimension names to lists of values
        """
        dimensions = {}
        
        queries = {
            "years": "SELECT year FROM dim_year ORDER BY year;",
            "states": "SELECT state_name FROM dim_state WHERE state_code IS NOT NULL ORDER BY state_name;",
            "sexes": "SELECT sex_name FROM dim_sex WHERE sex_code IS NOT NULL ORDER BY sex_name;",
            "education": "SELECT education_name FROM dim_education WHERE education_code IS NOT NULL ORDER BY education_name;",
            "age_groups_10": "SELECT age_group_10_name FROM dim_age_group_10 WHERE age_group_10_code IS NOT NULL ORDER BY age_group_10_name;",
            "age_groups_5": "SELECT age_group_5_name FROM dim_age_group_5 WHERE age_group_5_code IS NOT NULL ORDER BY age_group_5_name;",
            "races": "SELECT race_name FROM dim_race WHERE race_code IS NOT NULL ORDER BY race_name;",
            "underlying_causes": "SELECT underlying_cause_name FROM dim_underlying_cause WHERE underlying_cause_code IS NOT NULL ORDER BY underlying_cause_name LIMIT 50;",
        }
        
        for key, query in queries.items():
            df = self._execute_query(query)
            col_name = df.columns[0]
            dimensions[key] = df[col_name].tolist()
        
        return dimensions


def example_queries():
    """Example usage of MortalityQuery."""
    with MortalityQuery("cdc_mortality") as q:
        print("=" * 80)
        print("Deaths by State and Year (2024)")
        print("=" * 80)
        df = q.deaths_by_state_year(year=2024)
        print(df.head(10))
        
        print("\n" + "=" * 80)
        print("Crude Rates by Sex (2024)")
        print("=" * 80)
        df = q.crude_rates_by_sex(year=2024)
        print(df)
        
        print("\n" + "=" * 80)
        print("Top 10 Causes of Death (2024)")
        print("=" * 80)
        df = q.crude_rates_by_cause(year=2024, limit=10)
        print(df)
        
        print("\n" + "=" * 80)
        print("Deaths by Age Group (2024)")
        print("=" * 80)
        df = q.crude_rates_by_age_group(age_group_type="10", year=2024)
        print(df)
        
        print("\n" + "=" * 80)
        print("Available Dimensions")
        print("=" * 80)
        dims = q.get_available_dimensions()
        for key, values in dims.items():
            print(f"{key}: {len(values)} values")


if __name__ == "__main__":
    example_queries()
