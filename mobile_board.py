# Net prepayment interest shortfall (PPIS) and compensating interest
# Preserve the current period's grp.PPIS before applying the pool adjustment.
BasePPIS1 = NetPPIS1

# Enter only the incremental compensating interest adjustment from Wire Info.
# Keep the wire sign. Negative reduces remittance, positive increases it.
# Exclude the master servicing fee and any amount already in grp.PPIS or IntAdj1.
try:
    PoolPPISAdj = payment_inputs["NetPPIS1_Input"].InputValue
except KeyError:
    # A missing input definition warrants a warning. Keep the base PPIS.
    _warn("NetPPIS1_Input missing for period {0}. Using grp.PPIS only.".format(period))
    PoolPPISAdj = 0

# A blank current value means no adjustment for this payment date.
if PoolPPISAdj is None or PoolPPISAdj == "":
    PoolPPISAdj = 0

# IntRemitAmt subtracts NetPPIS1, so the cash effect is -BasePPIS1 + PoolPPISAdj.
# Both PPIS report lines use this result. Do not post the adjustment again.
NetPPIS1 = BasePPIS1 - PoolPPISAdj
