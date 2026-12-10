import logging


def Logger(
    level=logging.INFO,
    formatter_string=(
        "%(asctime)s - %(name)s - %(levelname)s "
        "- Line %(lineno)d - %(message)s"
    ),
    name="asap_waterfall"
):
    """
    Creates an ASAP-compatible logger with line number.
    """

    class ASAPHandler(logging.Handler):

        def emit(self, record):
            try:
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

    # Create ASAP-compatible handler
    handler = ASAPHandler()
    handler.setLevel(level)

    # Configure formatter
    formatter = logging.Formatter(
        formatter_string,
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)

    # Register handler
    logger.addHandler(handler)

    return logger
