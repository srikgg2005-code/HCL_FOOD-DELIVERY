# Data Verification Report — Python Pandas vs. SQL

## 1. Verification Environment & Honesty Statement

- **Verification Engine Used**: Local ANSI SQL (SQLite Star Schema proxy — Oracle DB server not running locally)
- **Oracle Status**: Oracle Database credentials/DSN not configured in environment (ORACLE_USER / ORACLE_PASSWORD / ORACLE_DSN); live Oracle execution skipped.
- **Numerical Tolerance**: `+/- 0.01`
- **How to Run Against Live Oracle DB**:
  1. Execute `sql/01_create_tables.sql` and `sql/02_load_data.sql` in Oracle SQL Developer.
  2. Set `ORACLE_USER`, `ORACLE_PASSWORD`, and `ORACLE_DSN` environment variables.
  3. Run `python python/validation.py` (uses `oracledb` thin mode).

## 2. Restaurant-Level Verification Table (8 Representative Restaurants)

| Restaurant ID | Restaurant Name | Orders | Python Avg Delivery (min) | SQL Avg Delivery (min) | Python Avg Rating | SQL Avg Rating | Status |
|---|---|---:|---:|---:|---:|---:|---|
| `REST-001` | Spice Garden Kitchen | 73 | 32.77 | 32.77 | 4.58 | 4.58 | **PASS** |
| `REST-004` | Burger Craft Co. | 51 | 47.04 | 47.04 | 3.00 | 3.00 | **PASS** |
| `REST-006` | Urban Tandoor | 69 | 34.32 | 34.32 | 4.54 | 4.54 | **PASS** |
| `REST-009` | Momo Junction | 36 | 53.00 | 53.00 | 2.81 | 2.81 | **PASS** |
| `REST-010` | Sweet Cravings Bakery | 95 | 30.49 | 30.49 | 4.69 | 4.69 | **PASS** |
| `REST-011` | Royal Mughlai Darbar | 91 | 32.79 | 32.79 | 4.58 | 4.58 | **PASS** |
| `REST-016` | Hyderabadi Zaika | 100 | 26.42 | 26.42 | 4.73 | 4.73 | **PASS** |
| `REST-019` | Noodle & Wok Express | 47 | 40.85 | 40.85 | 3.36 | 3.36 | **PASS** |

## 3. Full Dataset Check

- Verified all **25** restaurants in the cleaned dataset.
- Maximum delivery time difference: `0.000000` min.
- Maximum rating difference: `0.000100`.
- **Overall Validation Status**: **PASS (25/25 restaurants matched)**