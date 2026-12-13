"""
Create a PostgreSQL database with normalized schema and load CDC mortality data.

This script:
1. Creates a normalized star schema with dimension and fact tables
2. Discovers all CSV files in /data/ (excluding subfolders)
3. Extracts dimensions from each file
4. Loads data into the appropriate dimension and fact tables
5. Validates data integrity
"""

import argparse
import csv
import getpass
import logging
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Optional

import psycopg2
from psycopg2.extras import execute_values

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
SQL_DIR = PROJECT_ROOT / "sql"

# Common columns present in all files
COMMON_COLUMNS = {
    "Notes",
    "Deaths",
    "Population",
    "Crude Rate",
    "Crude Rate Lower 95% Confidence Interval",
    "Crude Rate Upper 95% Confidence Interval",
    "Crude Rate Standard Error",
    "Age Adjusted Rate",
    "Age Adjusted Rate Lower 95% Confidence Interval",
    "Age Adjusted Rate Upper 95% Confidence Interval",
    "Age Adjusted Rate Standard Error",
}

# Column name to database mapping
COLUMN_MAPPING = {
    "Year": ("dim_year", "year", "year_code"),
    "State": ("dim_state", "state_name", "state_code"),
    "Sex": ("dim_sex", "sex_name", "sex_code"),
    "Education": ("dim_education", "education_name", "education_code"),
    "Ten-Year Age Groups": ("dim_age_group_10", "age_group_10_name", "age_group_10_code"),
    "Five-Year Age Groups": ("dim_age_group_5", "age_group_5_name", "age_group_5_code"),
    "Single Race 6": ("dim_race", "race_name", "race_code"),
    "Underlying Cause of death": ("dim_underlying_cause", "underlying_cause_name", "underlying_cause_code"),
}

# Mapping from CSV column names to code column names
CODE_COLUMNS = {
    "Year": "Year Code",
    "State": "State Code",
    "Sex": "Sex Code",
    "Education": "Education Code",
    "Ten-Year Age Groups": "Ten-Year Age Groups Code",
    "Five-Year Age Groups": "Five-Year Age Groups Code",
    "Single Race 6": "Single Race 6 Code",
    "Underlying Cause of death": "Underlying Cause of death Code",
}


@dataclass(frozen=True)
class CSVFile:
    """Represents a CDC mortality CSV file."""
    path: Path
    columns: list[str]
    dimensions: dict[str, tuple[str, str]]  # {col_name: (value, code)}


def prepare_export(source: Path, destination: Path) -> tuple[int, list[str]]:
    """
    Prepare export by removing CDC footer and validating structure.
    
    Returns: (row_count, header_list)
    """
    footer_found = False
    with source.open("rb") as source_file, destination.open("wb") as destination_file:
        for line in source_file:
            if line.rstrip(b"\r\n") in (b'"---"', b"---"):
                footer_found = True
                break
            destination_file.write(line)

    if not footer_found:
        raise ValueError(f"{source.name}: CDC footer marker not found")

    with destination.open(encoding="utf-8-sig", newline="") as data_file:
        reader = csv.reader(data_file, strict=True)
        try:
            header = next(reader, None)
            if not header:
                raise ValueError(f"{source.name}: empty file")

            count = 0
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(
                        f"{source.name}: record ending at line {reader.line_num} has "
                        f"{len(row)} columns; expected {len(header)}"
                    )
                count += 1
        except csv.Error as error:
            raise ValueError(
                f"{source.name}: invalid CSV near line {reader.line_num}: {error}"
            ) from error

    if count == 0:
        raise ValueError(f"{source.name}: no data rows before the CDC footer")
    
    return count, header


def admin_command(program: str) -> list[str]:
    """Build a command to run as postgres user via sudo."""
    command = ["sudo", "-A", "-u", "postgres", program, "-w", "-U", "postgres"]
    for variable, option in (("PGHOST", "-h"), ("PGPORT", "-p")):
        value = os.environ.get(variable)
        if value:
            command.extend((option, value))
    return command


def catalog_contains(query: str, value: str, *, admin: bool) -> bool:
    """Check if a database or role exists in PostgreSQL catalog."""
    command = admin_command("psql") if admin else ["psql", "-w"]
    result = subprocess.run(
        command
        + [
            "-X",
            "-v",
            "ON_ERROR_STOP=1",
            "-qAt",
            "-d",
            "postgres",
            "-v",
            f"value={value}",
            "-f",
            "-",
        ],
        input=query + "\n",
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    answer = result.stdout.strip()
    if answer not in ("t", "f"):
        raise RuntimeError(f"Unexpected PostgreSQL catalog response: {answer!r}")
    return answer == "t"


def ensure_database(database: str, *, setup: bool) -> Optional[str]:
    """Ensure database exists, optionally creating role and database."""
    if setup:
        unsupported = [
            name for name in ("PGSERVICE", "PGHOSTADDR") if os.environ.get(name)
        ]
        if unsupported or any(
            "," in os.environ.get(name, "") for name in ("PGHOST", "PGPORT")
        ):
            raise ValueError(
                "--setup requires a single PGHOST/PGPORT and does not support "
                "PGSERVICE or PGHOSTADDR; configure the role and database manually"
            )

        role = os.environ.get("PGUSER") or getpass.getuser()
        
        ROLE_EXISTS = "SELECT EXISTS (SELECT 1 FROM pg_catalog.pg_roles WHERE rolname = :'value');"
        DATABASE_EXISTS = "SELECT EXISTS (SELECT 1 FROM pg_catalog.pg_database WHERE datname = :'value');"
        
        if not catalog_contains(ROLE_EXISTS, role, admin=True):
            subprocess.run(
                admin_command("createuser") + ["--login", "--", role], check=True
            )
            logger.info(f"Created PostgreSQL role {role}.")
        
        if not catalog_contains(DATABASE_EXISTS, database, admin=True):
            subprocess.run(
                admin_command("createdb") + [f"--owner={role}", "--", database],
                check=True,
            )
            logger.info(f"Created database {database}.")
        return role

    DATABASE_EXISTS = "SELECT EXISTS (SELECT 1 FROM pg_catalog.pg_database WHERE datname = :'value');"
    if not catalog_contains(DATABASE_EXISTS, database, admin=False):
        subprocess.run(
            ["createdb", "-w", "--maintenance-db=postgres", "--", database],
            check=True,
        )
        logger.info(f"Created database {database}.")
    return None


def create_schema(conn) -> None:
    """Create normalized schema in PostgreSQL."""
    schema_file = SQL_DIR / "00_schema_normalized.sql"
    
    with schema_file.open("r") as f:
        schema_sql = f.read()
    
    with conn.cursor() as cur:
        cur.execute(schema_sql)
    
    conn.commit()
    logger.info("Created normalized schema.")


def load_dimension(conn, table: str, value: str, code: str) -> int:
    """Load or get dimension ID, returning the dimension ID."""
    with conn.cursor() as cur:
        # Determine column names based on table
        if table == "dim_year":
            cur.execute(
                f"INSERT INTO {table} (year, year_code) VALUES (%s, %s) "
                "ON CONFLICT (year) DO UPDATE SET year_code = EXCLUDED.year_code "
                "RETURNING year_id;",
                (int(value), code),
            )
        else:
            # For other tables: (name_col, code_col) pattern
            value_col = [k for k, v in COLUMN_MAPPING.items() if v[0] == table]
            if not value_col:
                raise ValueError(f"Unknown table: {table}")
            
            value_col = value_col[0]
            table_info = COLUMN_MAPPING[value_col]
            value_column = table_info[1]
            code_column = table_info[2]
            
            cur.execute(
                f"INSERT INTO {table} ({value_column}, {code_column}) VALUES (%s, %s) "
                f"ON CONFLICT ({code_column}, {value_column}) DO UPDATE "
                f"SET {value_column} = EXCLUDED.{value_column} "
                f"RETURNING {table.replace('dim_', '')}_id;",
                (value, code),
            )
        
        return cur.fetchone()[0]


def load_csv_file(conn, csv_file: CSVFile, source_file_name: str) -> int:
    """Load a single CSV file into the database."""
    rows_loaded = 0
    
    with csv_file.path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        
        for row in reader:
            # Get or create dimension IDs
            dimension_ids = {}
            dimension_names = {}
            
            for col_name, (table, value_col, _) in COLUMN_MAPPING.items():
                if col_name in csv_file.columns:
                    value = row.get(col_name, "").strip()
                    code = row.get(CODE_COLUMNS[col_name], "").strip()
                    
                    if value and value.lower() != "not stated":
                        dim_id = load_dimension(conn, table, value, code)
                        dimension_ids[f"{table.replace('dim_', '')}_id"] = dim_id
                        dimension_names[table] = value
            
            # Prepare fact table row
            # Helper to safely parse floats
            def safe_float(val):
                try:
                    return float(val) if val else None
                except (ValueError, TypeError):
                    return None
            
            # Helper to safely parse ints
            def safe_int(val):
                try:
                    return int(val) if val else None
                except (ValueError, TypeError):
                    return None
            
            fact_row = {
                "source_file": source_file_name,
                "deaths": safe_int(row.get("Deaths", "")),
                "population": safe_int(row.get("Population", "")),
                "crude_rate": safe_float(row.get("Crude Rate", "")),
                "crude_rate_lower_ci": safe_float(row.get("Crude Rate Lower 95% Confidence Interval", "")),
                "crude_rate_upper_ci": safe_float(row.get("Crude Rate Upper 95% Confidence Interval", "")),
                "crude_rate_se": safe_float(row.get("Crude Rate Standard Error", "")),
                "age_adjusted_rate": safe_float(row.get("Age Adjusted Rate", "")),
                "age_adjusted_rate_lower_ci": safe_float(row.get("Age Adjusted Rate Lower 95% Confidence Interval", "")),
                "age_adjusted_rate_upper_ci": safe_float(row.get("Age Adjusted Rate Upper 95% Confidence Interval", "")),
                "age_adjusted_rate_se": safe_float(row.get("Age Adjusted Rate Standard Error", "")),
            }
            
            # Add dimension IDs
            fact_row.update(dimension_ids)
            
            # Insert into fact table
            columns = list(fact_row.keys())
            values = [fact_row[col] for col in columns]
            
            with conn.cursor() as cur:
                placeholders = ", ".join(["%s"] * len(columns))
                column_names = ", ".join(columns)
                cur.execute(
                    f"INSERT INTO mortality_facts ({column_names}) VALUES ({placeholders});",
                    values,
                )
            
            rows_loaded += 1
    
    conn.commit()
    return rows_loaded


def database_name(value: str) -> str:
    """Validate database name."""
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,62}", value):
        raise argparse.ArgumentTypeError(
            "database name must be 1-63 letters, digits or underscores, "
            "and start with a letter or underscore"
        )
    if value in ("postgres", "template0", "template1"):
        raise argparse.ArgumentTypeError("choose a non-system database")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database",
        type=database_name,
        default="cdc_mortality",
        help="database name (default: cdc_mortality)",
    )
    parser.add_argument(
        "--setup",
        action="store_true",
        help="create a missing role and database using sudo as postgres",
    )
    parser.add_argument(
        "--drop",
        action="store_true",
        help="drop existing tables before loading (use with caution)",
    )
    args = parser.parse_args()

    try:
        if os.environ.get("SUDO_USER") and hasattr(os, "geteuid") and os.geteuid() == 0:
            raise ValueError(
                "Run this script as your regular user without sudo; "
                "--setup invokes sudo when needed."
            )
        
        # Ensure database exists
        role = ensure_database(args.database, setup=args.setup)
        
        # Connect to database
        conn_params = {"database": args.database}
        if role:
            conn_params["user"] = role
        
        with psycopg2.connect(**conn_params) as conn:
            # Drop existing tables if requested
            if args.drop:
                with conn.cursor() as cur:
                    cur.execute("DROP VIEW IF EXISTS mortality_with_dimensions CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS mortality_facts CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_underlying_cause CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_race CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_age_group_5 CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_age_group_10 CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_education CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_sex CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_state CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS dim_year CASCADE;")
                conn.commit()
                logger.info("Dropped existing tables.")
            
            # Create schema
            create_schema(conn)
            
            # Discover and load CSV files
            csv_files = sorted(DATA_DIR.glob("*.csv"))
            if not csv_files:
                raise ValueError(f"No CSV files found in {DATA_DIR}")
            
            total_rows = 0
            for csv_path in csv_files:
                logger.info(f"Processing {csv_path.name}...")
                
                # Prepare export (remove footer)
                with TemporaryDirectory(prefix="cdc_load_") as temp_dir:
                    temp_path = Path(temp_dir) / "temp.csv"
                    count, header = prepare_export(csv_path, temp_path)
                    
                    # Identify dimensions in this file
                    dimensions = {}
                    for col_name in header:
                        if col_name in COLUMN_MAPPING:
                            dimensions[col_name] = True
                    
                    # Create CSV file object
                    csv_file = CSVFile(
                        path=temp_path,
                        columns=header,
                        dimensions=dimensions,
                    )
                    
                    # Load data
                    rows_loaded = load_csv_file(conn, csv_file, csv_path.name)
                    total_rows += rows_loaded
                    logger.info(f"  Loaded {rows_loaded} rows from {csv_path.name}")
            
            # Print summary
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM mortality_facts;")
                total_in_db = cur.fetchone()[0]
            
            logger.info(f"Successfully loaded {total_in_db} total rows into database.")
            
            # Print row counts by dimension
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM dim_year;")
                logger.info(f"  Years: {cur.fetchone()[0]}")
                cur.execute("SELECT COUNT(*) FROM dim_state WHERE state_code IS NOT NULL;")
                logger.info(f"  States: {cur.fetchone()[0]}")
                cur.execute("SELECT COUNT(*) FROM dim_sex WHERE sex_code IS NOT NULL;")
                logger.info(f"  Sex categories: {cur.fetchone()[0]}")
                cur.execute("SELECT COUNT(*) FROM dim_education WHERE education_code IS NOT NULL;")
                logger.info(f"  Education levels: {cur.fetchone()[0]}")
                cur.execute("SELECT COUNT(*) FROM dim_age_group_10 WHERE age_group_10_code IS NOT NULL;")
                logger.info(f"  Age groups (10-year): {cur.fetchone()[0]}")
                cur.execute("SELECT COUNT(*) FROM dim_age_group_5 WHERE age_group_5_code IS NOT NULL;")
                logger.info(f"  Age groups (5-year): {cur.fetchone()[0]}")
                cur.execute("SELECT COUNT(*) FROM dim_race WHERE race_code IS NOT NULL;")
                logger.info(f"  Race categories: {cur.fetchone()[0]}")
                cur.execute("SELECT COUNT(*) FROM dim_underlying_cause WHERE underlying_cause_code IS NOT NULL;")
                logger.info(f"  Underlying causes: {cur.fetchone()[0]}")
    
    except (OSError, ValueError, subprocess.CalledProcessError, psycopg2.Error) as error:
        logger.error(f"Error: {error}")
        return 1
    
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
