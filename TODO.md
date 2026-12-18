# ASAP2 — Fix Invalid PROD SQL Connection String

## Working Directory

33.12+010-10 deal_code_push_pull

## Current Runtime Evidence

main.py now successfully completes local configuration
validation but fails during SQL database connection.

The actual logging shows:

[INFO] Target: environment=PROD server=<prod server,port>
       database=ASAP
       (Windows authentication; login timeout 15s,
       query timeout 60s, MultiSubnetFailover=Yes)

[INFO] ODBC driver: ODBC Driver 17 for SQL Server

[ERROR] Database connectivity error:
SQLSTATE 08001
Connection string is not valid [87]
Login timeout expired

## Primary Objective

Identify and fix the invalid PROD SQL connection string.

Successfully validate the database connection through main.py.

This is a targeted debugging task, not an architecture redesign.

## Known PROD SQL Server

mss-na-2178-aol.nam.nsroot.net,2431

## Phase 1: Verify the Effective Server Value

Determine whether:

<prod server,port>

is:

1. An intentionally redacted value used only for logging; or
2. An unresolved placeholder actually passed to pyodbc.connect().

Trace the effective server value through:

- config.json
- asap2_config.json
- db/.env
- ASAP2_PROD_DB_SERVER environment variable
- src/config.py
- src/exporter.py
- db/export_rules.py
- pyodbc.connect()

Inspect the actual runtime value locally using repr()
where necessary.

Check for:

- Unresolved placeholders
- Incorrect environment variable names
- Missing environment variables
- Extra quotation marks
- Leading or trailing whitespace
- Hidden characters
- Incorrect port formatting
- Duplicate separators
- Incorrect config precedence
- Stale module-level defaults

Never expose credentials or an unsanitized connection string.

## Phase 2: Restore the Original Working Connection Settings

The original db/export_rules.py was previously capable of
successfully connecting to SQL Server.

Locate and inspect the previously working implementation
from Git history or project backups.

Compare the original and refactored connection settings:

- SQL Server
- Port
- Database
- ODBC driver
- Windows Integrated Authentication
- Trusted_Connection
- MultiSubnetFailover
- Encrypt
- Certificate settings
- Connection string construction

Preserve the previously working and company-approved settings.

Do not assume the database name is ASAP without verification.

Do not downgrade security settings or introduce new
authentication methods.

The main application should change where configuration
values come from, not the original working SQL connection behavior.

## Phase 3: Fix Configuration Validation

Add early validation of effective database connection settings.

Reject the following before calling pyodbc.connect():

- Empty server names
- Unresolved placeholders such as <prod server,port>
- Unresolved ${ENV_VAR} expressions
- Missing required environment variables
- Malformed server or port settings
- Missing database names

Raise a clear and actionable configuration error.

Invalid configuration must not consume the entire database
connection timeout before failing.

## Phase 4: Run and Debug

First validate TCP connectivity to the known PROD server
and port if necessary.

Then execute:

.\.venv\Scripts\python.exe -u main.py validate --environment PROD --check-db

If using system Python, execute:

python -u main.py validate --environment PROD --check-db

Read the actual runtime logs.

If the connection fails:

1. Identify the immediate confirmed cause.
2. Implement the narrowest clean fix.
3. Run main.py again.
4. Repeat until successful or until a confirmed external
   infrastructure or permission issue prevents progress.

Do not use Selenium.

Do not fall back to Selenium.

Do not modify PROD database records.

Do not claim success based only on standalone execution
of db/export_rules.py.

## Phase 5: Report Startup Performance Separately

Current startup measurements:

- Module imports: 52.3 seconds
- Configuration loading: 4.6 seconds
- Local validation: 22.7 seconds

Identify the likely source of these delays using appropriate
timing diagnostics.

Do not perform a broad performance refactor until SQL
connectivity has been restored.

## Acceptance Criteria

- The actual PROD SQL Server is correctly resolved.
- Port 2431 is preserved.
- Unresolved configuration placeholders are rejected.
- Previously working connection settings are preserved.
- main.py successfully completes DB connection validation.
- No Selenium fallback is used.
- No production data is modified.
- All changes remain within the existing project architecture.

## Final Report

Provide:

1. Confirmed root cause.
2. Whether <prod server,port> was a log redaction or an
   actual unresolved configuration value.
3. Configuration source and precedence.
4. Original versus corrected connection settings.
5. Files and functions changed.
6. Exact validation command.
7. Actual validation result.
8. Remaining startup performance findings.

Inspect, debug, fix, execute, and verify.
Do not stop at recommendations.
