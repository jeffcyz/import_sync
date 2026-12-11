"""
Creates and configures an ASAP-compatible logger with source
line number support.

Log messages are routed to the ASAP Stream through fs.output()
instead of the standard Python logging output streams.

Args:
    level (int, optional):
        Minimum logging level. Defaults to logging.INFO.

    formatter_string (str, optional):
        Log output format, including timestamp, logger name,
        logging level, source line number, and message.

    name (str, optional):
        Logger name. Defaults to "asap_waterfall".

Returns:
    logging.Logger:
        Configured logger with an ASAP-compatible output handler.

Features:
    - Supports standard Python logging levels.
    - Routes log messages directly to the ASAP Stream.
    - Supports automatic and manually assigned source line numbers.
    - Displays "N/A" when the source line number is unavailable.
    - Removes existing handlers to prevent duplicate log messages.
    - Disables propagation to the root logger.

Notes:
    - IronPython may report line number 1 for top-level scripts.
    - Automatic line numbers depend on runtime tracing support.
    - Source line numbers can be manually assigned using
      extra={"source_line": line_number}.

Example:
    logger = gf.Logger(level=logging.DEBUG)

    _info = logger.info
    _debug = logger.debug
    _warn = logger.warning

    _info("Monthly processing started")
    _debug("Calculating asset balance")
    _warn("Missing asset information", extra={"source_line": 125})
"""


feat(logger): enhance ASAP Stream logging with source line support

- Route log output through fs.output() using a custom logging handler.
- Support automatic and manually assigned source line numbers.
- Display N/A when runtime line information is unreliable.
- Support configurable logging levels, formats, and logger names.
- Remove existing handlers to prevent duplicate log output.
- Disable root logger propagation to isolate ASAP logging.
- Document IronPython runtime limitations and usage examples.


Enhance Logger with ASAP Stream output, source line support,
configurable formatting, and duplicate handler prevention.
