import sys

print(sys.version)

try:
    print("Frame Line A: {}".format(sys._getframe().f_lineno))
    print("Frame Line B: {}".format(sys._getframe().f_lineno))
    print("Frame Line C: {}".format(sys._getframe().f_lineno))
except Exception as e:
    print("Frame detection failed: {}".format(e))

_info("Line Number Test A")
_info("Line Number Test B")
_info("Line Number Test C")
