import sys
import traceback

try:
    raise Exception("Line Test A")
except Exception:
    tb = sys.exc_info()[2]
    print("Traceback Line A: {}".format(tb.tb_lineno))

try:
    raise Exception("Line Test B")
except Exception:
    tb = sys.exc_info()[2]
    print("Traceback Line B: {}".format(tb.tb_lineno))


def test_line():
    print("Function Frame A: {}".format(sys._getframe().f_lineno))
    print("Function Frame B: {}".format(sys._getframe().f_lineno))


test_line()

try:
    frame = sys._getframe()
    print("Filename: {}".format(frame.f_code.co_filename))
    print("First Line: {}".format(frame.f_code.co_firstlineno))
    print("Last Instruction: {}".format(frame.f_lasti))
except Exception as e:
    print(str(e))
