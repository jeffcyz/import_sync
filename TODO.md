# Task: Diagnose and Fix ASAP2 SQLSTATE 08001

## Working Directory

33.12+010-10 deal_code_push_pull

## Current Problem

Running the main application with PROD database validation
produces:

[ERROR] Configuration error: Database connection failed
(SQLSTATE 08001); check server, database, credentials,
network access and timeouts after 20.2s

The original standalone db/export_rules.py implementation
was previously able to connect to SQL Server and export scripts.

The connection failure must be investigated in the context
of the recent DB exporter and configuration refactoring.

## Primary Objective

Restore the previously working SQL connection behavior
through the normal main.py execution path.

Do not redesign the database export architecture.

## Known PROD Server

mss-na-2178-aol.nam.nsroot.net,2431

Preserve port 2431.

Do not assume the database name is ASAP.
Verify it against the previously working configuration.

## Phase 1: Inspect the Current Connection Flow

Inspect:

- main.py
- config.json
- asap2_config.json
- src/config.py
- src/exporter.py
- src/script_manager.py
- db/export_rules.py
- db/.env
- requirements.txt

Trace the actual runtime flow of:

- Environment
- Server
- Port
- Database
- ODBC driver
- Authentication method
- Trusted_Connection
- Encrypt
- Certificate validation settings
- Connection timeout

Identify the effective configuration passed to
pyodbc.connect() at runtime.

Check for:

- Missing environment variables
- Unresolved configuration placeholders
- Incorrect config precedence
- DEV/PROD settings being mixed
- Missing port
- Stale module-level defaults
- Changes to the authentication method

Do not expose passwords or other credentials.

## Phase 2: Compare Against the Previously Working Version

Locate the original working DB connection implementation
using Git history or available project backups.

Compare the original connection string construction with
the refactored implementation.

Specifically identify changes in:

- ODBC driver
- Server and port
- Database name
- Windows Integrated Authentication
- SQL Authentication
- Trusted_Connection
- Encrypt
- Certificate validation
- Connection string formatting

Preserve the previously working and company-approved
connection behavior.

The purpose of the earlier refactoring was to make the
connection parameters configurable, not to introduce a
different authentication or connection strategy.

Do not weaken TLS or certificate validation as a workaround.

## Phase 3: Diagnose Network and Driver Availability

Run the following PowerShell diagnostic:

Test-NetConnection `
    -ComputerName "mss-na-2178-aol.nam.nsroot.net" `
    -Port 2431

Check DNS resolution.

Check installed ODBC drivers using the actual Python
interpreter used to run main.py.

Support both virtual environment and system Python.

Do not hardcode a Python interpreter path into the application.

## Phase 4: Improve Database Error Diagnostics

The current error handling hides the underlying ODBC
driver error message.

Improve logging so that it provides:

- Selected environment
- Effective server
- Effective database name
- ODBC driver
- Authentication mode
- Connection timeout
- Connection elapsed time
- SQLSTATE
- Sanitized native ODBC error message

Preserve the original exception chain.

Never log passwords, tokens, credentials, or an
unsanitized connection string.

Distinguish database connectivity errors from actual
configuration validation errors.

## Phase 5: Apply the Narrowest Fix

Fix only the confirmed root cause.

Preserve the existing architecture:

main.py
    -> src/batch_runner.py
    -> src/script_manager.py
    -> src/exporter.py
    -> db/export_rules.py

Requirements:

- No Selenium fallback.
- No browser initialization for DB-only operations.
- No hardcoded deal names.
- No unrelated refactoring.
- No modification of production database records.
- No arbitrary increase of connection timeout to hide errors.

If configuration is incorrect, repair the configuration
propagation rather than bypassing it.

## Phase 6: Execute and Debug

First run:

python -u main.py validate --environment PROD

Then run:

python -u main.py validate --environment PROD --check-db

If using the project virtual environment, use:

.\.venv\Scripts\python.exe -u main.py validate --environment PROD --check-db

Use a minimal read-only SQL connection test.

If validation fails:

1. Inspect the underlying native ODBC error.
2. Identify the confirmed cause.
3. Apply the smallest necessary fix.
4. Run main.py again.
5. Repeat until successful or until a genuine external
   network, permission, or infrastructure blocker is identified.

Do not use direct execution of db/export_rules.py as a
substitute for successful execution through main.py.

## Acceptance Criteria

- PROD uses the correct server and port.
- The database name is verified.
- The previously working authentication method is preserved.
- The configured ODBC driver is available.
- Database connection settings are passed correctly.
- Native ODBC errors are visible and properly sanitized.
- main.py successfully completes DB validation,
  or reports a confirmed external blocker.
- No Selenium fallback is introduced.
- No production data is modified.

## Final Deliverables

Report:

1. Confirmed root cause.
2. Original vs. refactored connection configuration.
3. Files and functions changed.
4. Network connectivity test results.
5. Native ODBC error, if any.
6. Exact command used to validate main.py.
7. Final validation result.

Inspect, execute, debug, fix, and verify.
Do not stop at recommendations.
