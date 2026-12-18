# Task: Fix ASAP2 DB Configuration and Validation Startup Issues

## Working Directory

33.12+010-10 deal_code_push_pull

## Current Issues

1. PROD database connection settings currently depend on
   environment variables that must be manually configured
   before running main.py.

2. Running:

   python main.py validate --environment PROD

   hangs for more than four minutes without producing output.

3. The root cause of the hang has not been established.

## Known PROD Database Settings

Server:
mss-na-2178-aol.nam.nsroot.net,2431

Database:
Verify the actual database name from existing working
configuration. Do not assume ASAP is correct without evidence.

## Phase 1: Inspect and Diagnose

Inspect:

- main.py
- config.json
- asap2_config.json
- src/config.py
- src/batch_runner.py
- src/script_manager.py
- src/exporter.py
- db/export_rules.py
- db/.env
- db/query_scripts.sql
- requirements.txt

Trace the complete startup sequence.

Identify whether the hang occurs during:

- Python interpreter startup
- Module imports
- Network-drive file access
- Configuration loading
- Logging initialization
- Database connection
- Selenium initialization
- Interactive input
- Another blocking operation

Do not assume that the network drive is the root cause.

Use timing measurements, unbuffered output, and Python
faulthandler where appropriate.

## Phase 2: Centralize DB Configuration

Establish a single authoritative DB configuration flow.

Requirements:

1. All non-sensitive runtime settings should be controlled
   through the existing canonical JSON configuration.

2. DEV and PROD must have separate DB connection settings.

3. Support environment variables for credentials and optional
   connection-setting overrides.

4. Load db/.env centrally during configuration initialization
   if appropriate.

5. Do not scatter load_dotenv() or os.getenv() calls across
   unrelated modules.

6. Preserve the existing architecture:

   main.py
       -> src/batch_runner.py
       -> src/script_manager.py
       -> src/exporter.py
       -> db/export_rules.py

7. Pass explicit, resolved connection settings into
   db/export_rules.py.

8. Do not rely on stale module-level defaults.

9. Never log passwords, tokens, or sensitive credentials.

10. Validate required settings before attempting a connection.

11. Fail immediately if PROD settings are missing or invalid.
    Never silently use DEV settings instead.

## Phase 3: Fix Validation Behavior

Enforce the following command semantics:

### Local configuration validation

python main.py validate --environment PROD

This command must:

- Load and validate configuration.
- Validate required local files.
- Validate environment selection.
- Validate applicable configuration structure.
- Not connect to SQL Server.
- Not initialize Selenium.
- Not require interactive user input.

### Database validation

python main.py validate --environment PROD --check-db

This command must:

- Perform local configuration validation.
- Connect to the selected PROD database.
- Perform a minimal read-only connection test.
- Close the connection properly.
- Report success or failure clearly.

Do not modify any production data.

## Phase 4: Improve Startup Logging

Initialize logging as early as practical.

Produce progress messages similar to:

[INFO] Application starting
[INFO] Loading configuration
[INFO] Configuration loaded
[INFO] Selected environment: PROD
[INFO] Validating local configuration
[INFO] Local validation completed
[INFO] Checking database connection
[INFO] Database connection established
[INFO] Validation completed

Include elapsed time for expensive operations.

If --check-db is not provided, do not print database
connection messages or attempt a connection.

## Phase 5: Timeout and Error Handling

Add configurable timeout handling where appropriate:

- Database connection timeout: 15 seconds
- SQL query timeout: 60 seconds

Ensure:

- No indefinite waiting.
- No silent exception handling.
- No unnecessary Selenium fallback.
- Clear error messages.
- Proper resource cleanup.

Use timeout mechanisms supported by the existing DB driver.
Do not assume connection and query timeouts are interchangeable.

## Phase 6: Test and Debug

Support both execution methods:

With VENV:

.\.venv\Scripts\python.exe -u main.py validate --environment PROD

Without VENV:

python -u main.py validate --environment PROD

Use the available interpreter with the required dependencies.

Run local validation first.

Then, if the database and credentials are available, run the
read-only DB connection validation.

Debug iteratively until a verified result is obtained or a
genuine external dependency prevents further progress.

## Acceptance Criteria

- Configuration is centralized.
- PROD uses the correct SQL Server.
- DEV and PROD settings cannot be accidentally mixed.
- Local validation does not connect to SQL.
- Local validation does not initialize Selenium.
- Database validation is explicitly controlled by --check-db.
- Startup progress is visible.
- Database timeout behavior is implemented.
- DB-only export remains accessible through main.py.
- No Selenium fallback is introduced.
- Existing import/export functionality is preserved.

Do not redesign unrelated parts of the project.

Inspect, diagnose, implement, test, debug, and verify.
Do not stop at recommendations.
