import sys


def trace_lines(frame, event, arg):

    if frame.f_code.co_name != "test_line":
        return None

    if event == "line":
        print("TRACE LINE: {}".format(frame.f_lineno))

    return trace_lines


def test_line():
    a = 100
    b = 200
    c = a + b
    print("Result: {}".format(c))


try:
    if sys.gettrace() is not None:
        print("Existing tracer detected. Test skipped.")
    else:
        try:
            sys.settrace(trace_lines)
            test_line()
        finally:
            sys.settrace(None)

except Exception as e:
    print("Trace test failed: {}".format(e))


#######################



import logging


def Logger(
    level=logging.INFO,
    formatter_string=(
        "%(asctime)s - %(name)s - %(levelname)s "
        "- Line %(source_line)s - %(message)s"
    ),
    name="asap_waterfall"
):
    """
    ASAP-compatible logger with source line support.
    """

    class ASAPHandler(logging.Handler):

        def emit(self, record):
            try:
                # Resolve source line number
                source_line = getattr(
                    record, "source_line", None
                )

                if source_line is None:
                    if record.lineno > 1:
                        source_line = record.lineno
                    else:
                        source_line = "N/A"

                record.source_line = source_line

                # Output to ASAP Stream
                print(self.format(record))

            except Exception as e:
                print("Logging error: {}".format(e))

    # Initialize logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.disabled = False
    logger.propagate = False

    # Remove existing handlers
    for h in list(logger.handlers):
        logger.removeHandler(h)

    # Configure handler
    handler = ASAPHandler()
    handler.setLevel(level)

    handler.setFormatter(
        logging.Formatter(
            formatter_string,
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    )

    logger.addHandler(handler)

    return logger
