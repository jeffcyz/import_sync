import sys


def get_line_test():
    try:
        raise RuntimeError("Line probe")
    except RuntimeError:
        tb = sys.exc_info()[2]

        while tb is not None:
            print(
                "File: {} | Function: {} | Line: {}".format(
                    tb.tb_frame.f_code.co_filename,
                    tb.tb_frame.f_code.co_name,
                    tb.tb_lineno
                )
            )
            tb = tb.tb_next


print("===== TEST A =====")
get_line_test()

print("===== TEST B =====")
get_line_test()

print("===== TEST C =====")
get_line_test()

############################################


import sys
import os
import linecache

filename = sys._getframe().f_code.co_filename

print("Filename: {}".format(filename))
print("Absolute path: {}".format(os.path.abspath(filename)))
print("File exists: {}".format(os.path.isfile(filename)))

try:
    lines = linecache.getlines(filename)

    print("Total source lines: {}".format(len(lines)))

    if lines:
        print("Source code available: YES")
    else:
        print("Source code available: NO")

except Exception as e:
    print("Source detection failed: {}".format(e))
