import logging


def Logger(
    level=logging.INFO,
    formatter_string="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    name="asap_waterfall"
):
    """
    Creates an ASAP-compatible logger using print-based output.

    Args:
        level: Logging level.
        formatter_string: Logging format.
        name: Logger name.

    Returns:
        logging.Logger: Configured logger.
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

    # Remove existing handlers to avoid duplicate logs
    for h in list(logger.handlers):
        logger.removeHandler(h)

    # Create ASAP-compatible handler
    handler = ASAPHandler()
    handler.setLevel(level)

    # Configure formatter
    formatter = logging.Formatter(formatter_string)
    handler.setFormatter(formatter)

    # Register handler
    logger.addHandler(handler)

    return logger
