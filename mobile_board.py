import sys
import logging

logger = gf.Logger(level=logging.DEBUG)

_info = logger.info
_debug = logger.debug
_warn = logger.warning

# ============================================================
# LINE NUMBER TRACING
# ============================================================

target_file = sys._getframe().f_code.co_filename


def trace_lines(frame, event, arg):
    if frame.f_code.co_filename == target_file:
        return trace_lines

    return None


def test_logging():
    _info("Function Test A")
    _debug("Function Test B")
    _warn("Function Test C")


# Enable tracing
if sys.gettrace() is not None:
    print("Existing tracer detected. Test skipped.")

else:
    current_frame = sys._getframe()
    previous_trace = current_frame.f_trace

    try:
        sys.settrace(trace_lines)

        # Enable tracing for the current script frame
        current_frame.f_trace = trace_lines

        print("Current Frame: {}".format(
            sys._getframe().f_lineno
        ))

        _info("Top Level Test A")
        _debug("Top Level Test B")
        _warn("Top Level Test C")

        test_logging()

    finally:
        current_frame.f_trace = previous_trace
        sys.settrace(None)
