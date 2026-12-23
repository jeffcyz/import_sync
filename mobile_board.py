BasePPIS1 = NetPPIS1

try:
    PoolPPISAdj = payment_inputs["NetPPIS1_Input"].InputValue
except KeyError:
    _warn("NetPPIS1_Input missing for period {0}. Using grp.PPIS only.".format(period))
    PoolPPISAdj = 0

if PoolPPISAdj is None or PoolPPISAdj == "":
    PoolPPISAdj = 0

NetPPIS1 = BasePPIS1 - PoolPPISAdj
