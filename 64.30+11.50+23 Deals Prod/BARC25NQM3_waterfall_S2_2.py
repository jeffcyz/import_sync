import gf
import fs

from asap2_obj import logreport, monthly_processing
from asap2_obj import deal, groups, period, bonds, schedules, accounts
from asap2_obj import pay, alloc_loss_sequentially, alloc_loss_prorata
from asap2_obj import pay_interest_sequentially, pay_interest_prorata, pay_past_interest_prorata
from asap2_obj import pay_deferred_int_sequentially, pay_deferred_int_prorata
from asap2_obj import pay_prin_sequentially, pay_prin_prorata, pay_past_prin_sequentially
from asap2_obj import a1a, a1a_a, a1b, a1b_a
from asap2_obj import a1, a2, a3, m1, b1, b2, b3, xs, sa, pt, r
from asap2_obj import a1_a, a2_a, a3_a, m1_a, b1_a, b2_a, b3_a, xs_a, sa_a, pt_a
from asap2_obj import oadate

#!/usr/bin/env IronPython 2.7.2
#!/usr/bin/env python3.4.1
# -*- coding: utf-8 -*-

"""
Purpose
----
    W. Wang modeled 02/2024, modified 07/04 for BARC25NQM3
    Currently using 1.0 variable naming
Update
----
    2025-07-09 add a1a, a1a_a, a1b, a1b_a
    2025-08-19 add Interest Carryover Amount and placed correctly in wfall
    2026-12-22 [S2.2] Map group 1 default interest to ANCI_DEFI.
    Remove the S2.1 snapshot and all forced SA and default interest amounts.
    The current SA payment uses the group and manual inputs for each period.
    Search [S2.2] for the source, MECF, results and wire diagnostics.
    2026-12-21 [S2] Separate CDA cash, ordinary PDA and current loss coverage.
    Trace [S2] for changes. Workbook references are to the proposed Wkst layout.
    Inputs: PreCurrDeferredPrinCash = current confirmed collection (positive),
    PreCurrDeferredPrinLoss = noncash, TrailingRealLoss = signed loss (+) /
    recovery (-). Check the source mapping before running a distribution.
    Default: CDA is included in legacy remittance. See S2_INPUTS_BY_PERIOD
    for an already-net feed or a confirmed exception. No ETI payment targets
    are used in the waterfall.
"""

__author__ = "Jeff.Chen"
__date__ = "2025/07/04"
__version__ = "1.1.2"  # [S2.2] BARC25NQM3 default interest mapping.

import logging

def get_var_names(
        obj_list# : List[Any]
        ,scope # : Dict[str, Any]
): # -> List[str]:
    """
    Retrieves the names of variables in a given scope that reference specific objects.
    """
    names = []
    for obj in obj_list:
        for name, val in scope.items():
            if val is obj:
                names.append(name)
                break  # Move to the next object once a name is found
    return names

# the deal is different from BACR24NQM2 , no PT1 

# SA is in exchange combination as well

logreport(1)
g = globals()
printer = gf.Printer(g)

#===============================================================================
#                              MONTHLY PROCESSING                              
#===============================================================================
printer.header("MONTHLY PROCESSING")

# Configure logging with the desired format
logging.basicConfig(
    # %(lineno)d only print 1
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.DEBUG
)
# Create a logger (optional, defaults to root logger if not specified)
logger = logging.getLogger(__name__)

_info = (logger.info if logger else print)
_debug = (logger.debug if logger else print)
_warn = (logger.warning if logger else print)

p_acct = printer.accounting

grp = groups['1'].periodics[period]
sub_pool1 = groups['1'].subpools['1'].periodics[period]

if monthly_processing == 1:
    WAC1 = grp.CurrWac
    NetWaPtr1 = grp.CurrNetWAC
    NextNetWaPtr1 = grp.NextNetWAC
    MServFee1 = grp.CurrMasterServFee
    ServFee1 = grp.CurrSubServFee
    TrustFee1 = grp.CurrTrustFee
    CustodialFee1 = grp.OtherFee2
    IntAdj1 = grp.OtherInt
    StopAdvInt1 = grp.StopAdvInt
    RelActSf1 = grp.ReliefActsFall
    NetPPIS1 = grp.PPIS
    PPIE = grp.PPIE
    SchedPrin1 = grp.SchPrin
    PrepayPrin1 = grp.Prepayment
    RepurchPrin1 = grp.RepurchasePrin
    CurtAdjPrin1 = grp.CurtailAdj
    OtherPrin1 = grp.OtherPrin
    CurtPrin1 = grp.Curtailment
    AdjPrin1 = grp.AdjPrin
    LiqPrin1 = grp.LiquidPrin
    DelLess1UpbBal1 = grp.Sub30DayDelinqBal
    Del1UpbBal1 = grp.Day30DelinqBal
    Del2UpbBal1 = grp.Day60DelinqBal
    Del3UpbBal1 = grp.Day90DelinqBal
    Del4UpbBal1 = grp.Day120DelinqBal
    Del5UpbBal1 = grp.Day150DelinqBal
    Del6UpbBal1 = grp.Plus180DelinqBal
    For1UpbBal1 = grp.ForeclosureBal
    For2UpbBal1 = grp.Foreclosure60PlusBal
    Reo1UpbBal1 = grp.REOBal
    Reo2UpbBal1 = grp.REO60PlusBal
    Bk1UpbBal1 = grp.BankruptcyBal
    Bk2UpbBal1 = grp.Bankruptcy60PlusBal
    ModBalance12Month1 = grp.ModTrigAmt
    RealLossInt1 = grp.RealLossInt
    RealLossPrin1 = grp.RealLossPrin
    RealLossTotal1 = grp.RealLossTotal
    TrailingLoss1 = grp.TrailingRealLoss
    ModIntLoss1 = grp.IntForgiven
    ModBalance12Month1 = grp.ModTrigAmt
    NonRecovAdvInt1 = grp.NonRecovAdvInt
    NonRecovAdvPrin1 = grp.NonRecovAdvPrin
    PrepayPen1 = grp.PrepayPenalty
    NonRecovAdvInt1 = grp.NonRecovAdvInt
    NonRecovAdvPrin1 = grp.NonRecovAdvPrin
    #_BegIntBearPrinBal = grp.Other18
    BegIntBearPrinBal = grp.BegIntBearingBal #_

    EndIntBearPrinBal = grp.EndIntBearingBal
    
    #_VarBegDate = grp.Other1
    #_VarEndDate = grp.Other2
    #_FixBegDate = grp.Other3
    #_FixEndDate = grp.Other4

    FixBegDate = deal.critical_dates['FixBegDate'] #_ added
    FixEndDate = deal.critical_dates['FixEndDate'] #_ added
    VarBegDate = deal.critical_dates['VarBegDate'] #_ added
    VarEndDate = deal.critical_dates['VarEndDate']  #_ added

    #_BegDefPrinBal1 = grp.Other11
    BegDefPrinBal1 = grp.TotalDeferredPrinBegBal #_ added

    #_EndDefPrinBal1 = grp.Other12
    EndDefPrinBal1  = grp.TotalDeferredPrinEndBal #_added
    
    #_BegPreCutoffDefAmt1 = grp.Other41
    BegPreCutoffDefAmt1= grp.PreDeferredPrinBegBal+ grp.PostDeferredIntBegBal #_ added

    #_EndPreCutoffDefAmt1 = grp.Other42
    EndPreCutoffDefAmt1 = grp.PreDeferredPrinEndBal+ grp.PostDeferredIntEndBal #_added

    # [S2] Keep the two pre-cutoff fields distinct. A balance decline, a
    # trailing loss or a write-off alone never authorizes an XS cash payment.
    DeferredPrinAmt1 = grp.PreCurrDeferredPrinCash
    DefPrinLoss1 = grp.PreCurrDeferredPrinLoss
    NewDeferredPrin1 = grp.PostDeferredPrinBegBal
    AdvCorpCurr1 = grp.AdvCorpCurr
    AdvEscrowCurr1 = grp.AdvEscrowCurr
    PreExistCorp1 = grp.Other31
    SecondMonthInt = grp.OtherInt
    #_ExessServFee = grp.CollatAdminFee
    ExessServFee = grp.ExcessServFee #_ANCI_ESSVSF in loan level
    AggServFee = grp.OtherFee1
    PreExistEscrow1 = grp.Other32
    ServAmt = grp.CollatAdminFee
    IntAdj1 = grp.OtherInt
    
    #_ExessServFee = grp.CollatAdminFee
    #_ExessServFee = grp.CollatAdminFee

    # [S2.2] BARC25NQM3 default interest is in Group 1 ANCI_DEFI.
    # Read the current period directly, including zero. No fallback or
    # addition from a second ancillary field. Wkst!B69 / Col Sum!AV4.
    DefaultInt = grp.ANCI_DEFI
    LoanFee = grp.ServFee

# initialize user variables
if period == 1:
    # FixBegDate = 45644; # closing date 12/18/2024
    CumAppliedRealLoss = 0
    # unpaidNetWACShtfl_a1 = 0
    unpaidNetWACShtfl_a1a = 0
    unpaidNetWACShtfl_a1b = 0
    unpaidNetWACShtfl_a2 = 0
    unpaidNetWACShtfl_a3 = 0
    unpaidNetWACShtfl_m1 = 0
    unpaidNetWACShtfl_b1 = 0
    NetWacShrtFlReserve = 0
    priorExcessReserveBal = 0 # ww added 202402
    TrustFee1 -= 0.05 #_ Fee rounding issue?
    

#===============================================================================
#                             Priority of Payments                             
#===============================================================================
printer.header('Priority of Payments')

# Init bonds obj
bonds_all = [a1a, a1b, a1, a2, a3, m1, b1, b2, b3, sa, xs, pt]
bonds_offer_i = [a1a, a1b, a2, a3, m1, b1, b2, b3] # Offered onds
bonds_offer_a = [a1a_a, a1b_a, a2_a, a3_a, m1_a, b1_a, b2_a, b3_a]
bonds_fixed = [a1a, a1b, a2, a3, m1]
bonds_net = [b1, b2, b3]
bonds_snr = [a1a, a1b, a2, a3]
bonds_ex_1 = [a1a, a1b]
bonds_ex_1_a = [a1a_a, a1b_a]
# bonds_ex_2 = [a1a, a1b, a1, a2, a3, m1, b1, b2, b3, sa, xs, pt]
bonds_ex_2 = [a1, a2, a3, m1, b1, b2, b3, sa, xs, pt]

bonds_all_str = get_var_names(bonds_all, g)
bonds_offer_i_str = get_var_names(bonds_offer_i, g)
bonds_offer_a_str = get_var_names(bonds_offer_a, g)
bonds_fixed_str = get_var_names(bonds_fixed, g)
bonds_net_str = get_var_names(bonds_net, g)
bonds_snr_str = get_var_names(bonds_snr, g)
bonds_ex_1_str = get_var_names(bonds_ex_1, g)
bonds_ex_2_str = get_var_names(bonds_ex_2, g)

#-------------------------------------------------------------------------------
#                              Beg/Orig Balances                               
#
printer.subheader('Beg/Orig Balances')

SnrNoteAmt = sum(b.b_bal for b in bonds_snr)
OrigPrincipalBal = deal.collateral_payment.orig_col_bal
BegPrincipalBal = deal.collateral_payment.col_bal_prev
EndPrincipalBal = deal.collateral_payment.col_bal
BegPreCutoffDefAmt1 = max(0, BegPrincipalBal - BegIntBearPrinBal) # delete once collateral team can map this off the DGS file

for line in p_acct(
    ['BegPrincipalBal', 'EndPrincipalBal', 'BegPreCutoffDefAmt1']
).splitlines():
    _info(line)

#-------------------------------------------------------------------------------
#                                 Accrual Days                                 
#
printer.subheader('Accrual Days')

AccrualDays = 30

#-------------------------------------------------------------------------------
#                   Servicer Advances - Manual Entries Here                    
#
printer.subheader('Servicer Advances - Manual Entries Here')

# [S2.2] Retain the original group plus manual SA input. The same
# amount reduces IDA and funds SA. No proof override or fixed amount.
ServAdv = AdvCorpCurr1 + AdvEscrowCurr1
GroupPreExistingAdv = max(0, -PreExistCorp1 - PreExistEscrow1)
PreExistingServAdv = GroupPreExistingAdv + PreExistAdv_Input
netServAdv = ServAdv - PreExistingServAdv

# InitialPeriodAdj is manual input
InitialPeriodAdj = 0
ServAmt -= InitialPeriodAdj 

# IntAdjustment is manual input
IntAdjustment = 0
IntAdj1 += + IntAdjustment 

svcr_buckets = [
     'AdvCorpCurr1'
    ,'AdvEscrowCurr1'
    ,'ServAdv'

    ,'PreExistCorp1'
    ,'PreExistEscrow1'
    ,'PreExistAdv_Input'
    ,'PreExistingServAdv'
    ,'netServAdv'

    ,'PrepayPen1'
    ,'ServAmt'
]
print_lines_a = p_acct(svcr_buckets).splitlines()
for line in print_lines_a:
    _info(line)

#-------------------------------------------------------------------------------
#                              Fees and Expenses                               
#
printer.subheader('Fees and Expenses')

# Master Serv Fee, min($1,500, 0.0166% * Stated Prin Bal)
# Indenture Trustee Fee Min($1,500, 0.0206% * Stated Prin Bal)
# Owner Trustee Fee $833.33,
# Custodian Fee Rate 0.005% * Stated Prin Bal

_info(p_acct('MServFee1'))

IndentTrustFee1 = max(1500, TrustFee1)
MServFee1 = MServFee1 + mi_MSFee_adj
OwnTrustFee = 833.33

_info(p_acct('MServFee1'))

#_ in-House Legal Services Invoice Approved by Barclays reduced serv wire,  ww added in 202406 
MServExp_Input= payment_inputs["MServExp_Input"].InputValue

_info(p_acct('MServExp_Input'))

# Extraordinary Trust Expense
ExtTrustExp = (
    TrustExp_Input + IssuerExp_Input + OwnTrustExp_Input 
    + CustodialExp_Input + ServExp_Input + legal_exp
) # more needs to be included

# Mortgage Loans that are 60 or days Delinquent
# _Delinq60Bal            = Del2UpbBal1 + Del3UpbBal1    + Del4UpbBal1 + Del5UpbBal1 + Del6UpbBal1
# _+ Bk2UpbBal1  + Bk3UpbBal1     + Bk4UpbBal1  + Bk5UpbBal1  + Bk6UpbBal1
# _+ For2UpbBal1 + For3UpbBal1 + For4UpbBal1 + For5UpbBal1 + For6UpbBal1
# _+ Reo2UpbBal1 + Reo3UpbBal1 + Reo4UpbBal1 + Reo5UpbBal1 + Reo6UpbBal1;
Delinq60Bal = Del2UpbBal1 + Del3UpbBal1 + Del4UpbBal1 + Del5UpbBal1 + Del6UpbBal1 + Bk2UpbBal1 + For2UpbBal1 + Reo2UpbBal1
# File Reviewer Fee
# FileReviewerFee    = 575; # or based on review trigger notice per review agreement??

# If Period <= 60
# FileReviewerFee    = 1675;
# Else
# If (EndPrincipalBal > 0.20 * OrigPrincipalBal) AND (Delinq60Bal < .05 * EndPrincipalBal)
# FileReviewerFee    = 1250;
# Else
# FileReviewerFee    = 0;
# Endif;
# Endif;

FileReviewerFee = 0
# # File Reviewer Fee Rate
# FileReviewerFeeRate    = FileReviewerFee * 12 / BegIntBearPrinBal;
# 
# print "FileReviewerFeeRate", FileReviewerFeeRate, "FileReviewerFee", FileReviewerFee;

# Net Servicing Fee??

# LoanDataAgentFee #_ not in BARC24NQM3
# LoanDataAgentFee = round( 0.005 * BegPrincipalBal/1200,2)

# CompInt            = max(-ServFee1 + NetPPIS1,0);

# AggServFee1                = max(ServFee1 - CompInt,0); #??

# Print "CompInt", CompInt;
_info(p_acct('CustodialFee1'))

# ## Custody Fee
CustodialFee1 = round(0.005 * BegPrincipalBal / 1200, 2)
_info(p_acct('CustodialFee1'))

# ## Aggregate Serv Fee
# AggServFee = Round(0.25 * BegIntBearPrinBal / 1200, 2);

#_Servicing Administrator Fee 
ServAdminFee = 0 * round(0.01 * BegPrincipalBal / 1200, 2) #_Fee added 202407, NonQM3 doesn't have
# ServAdminFee = round(0.05 * BegPrincipalBal / 1200, 2) #_Fee added following receipt of written notice from the Controlling Holder

OverPaytoSrv =0 #_ added 202501  for BARC24NQM4 SEND OVERPAYMENT BACK TO THE SERVICER ( MR COOPER)
SurvFee = 0 #_ added 202501 per invoices

# ###############################
# Class AIOS Distribution Amount
# ###############################

# ExcessServStrip             = AggServFee - ServFee1;
# RptNetExcessServStrip         = ExcessServStrip;
# bondcpn[aios]                = ExcessServStrip * 1200 / b_bal[aios];
# int_due[aios]                = ExcessServStrip;
# Print "ExcessServStrip", ExcessServStrip;
# Servicer Advance (reimbursement)
ServAdv = AdvCorpCurr1 + AdvEscrowCurr1

# Print "FileReviewerFee", FileReviewerFee;

fees_buckets = [
    'AggServFee'
    ,'ServFee1'
    ,'MServFee1'
    ,'ExtTrustExp'
    ,'OwnTrustFee'
    ,'CustodialFee1'
    ,'IndentTrustFee1'
]
print_lines_a = p_acct(fees_buckets).splitlines()
for line in print_lines_a:
    _info(line)


#-------------------------------------------------------------------------------
#                                 NetWAC Rate                                  
#
printer.subheader('NetWAC Rate')
# Mortgage Note Interest Rate
GrossInt = WAC1 * BegPrincipalBal / 1200
# MortgageInt            = GrossInt - RelActSf1;

# Net WAC Rate
# NetWACRate    = 1200 * (GrossInt - MServFee1 - NetPPIS1 - ExtTrustExp - AggServFee - IndentTrustFee1 - CustodialFee1 - OwnTrustFee - FileReviewerFee) / BegIntBearPrinBal; # BegIntBearPrinBal=stated prin bal?  based on stated prin bal for this deal
#_NetWACRate = 1200 * (GrossInt - MServFee1 - ServFee1 - NetPPIS1 - ExtTrustExp - IndentTrustFee1 - CustodialFee1 - OwnTrustFee - FileReviewerFee-LoanDataAgentFee ) / BegPrincipalBal # BegIntBearPrinBal < .stated prin bal?  based on stated prin bal for this deal
#_NetWACRate = 1200 * (GrossInt - MServFee1 - ServFee1 - NetPPIS1 - ExtTrustExp - IndentTrustFee1 - CustodialFee1 - OwnTrustFee - FileReviewerFee-MServExp_Input-ServAdminFee) / BegPrincipalBal #_ww updated 202406 BegIntBearPrinBal<>stated prin bal?  based on stated prin bal for this deal

NetInt = (
    GrossInt - MServFee1 - ServFee1 - ExtTrustExp - IndentTrustFee1 
    - CustodialFee1 - OwnTrustFee - FileReviewerFee 
    - MServExp_Input - ServAdminFee
)
NetWACRate = 1200 * NetInt / BegPrincipalBal #_ removed ppis 202504

for line in printer.text(
    ['NetWACRate', 'WAC1']
).splitlines():
    _info(line)

import inspect
def _get_value_from_call_stack(varname, max_depth=10):
    frame = inspect.currentframe().f_back
    depth = 0
    while frame and depth < max_depth:
        if varname in frame.f_locals:
            return frame.f_locals[varname]
        frame = frame.f_back
        depth += 1
    return None
_debug(p_acct("Acutal GrossInt", _get_value_from_call_stack('GrossInt')))

rate_buckets = [
    'BegPrincipalBal'
    ,'GrossInt'
    ,'MServFee1'
    ,'ServFee1'
    ,'ExtTrustExp'
    ,'IndentTrustFee1'
    ,'CustodialFee1'
    ,'OwnTrustFee'
    ,'FileReviewerFee'
    ,'MServExp_Input'
    ,'ServAdminFee'
    ,'AggServFee'
    ,'NetInt'
    ,'BegIntBearPrinBal'
]
print_lines_a = p_acct(rate_buckets).splitlines()
for line in print_lines_a:
    _info(line)


#-------------------------------------------------------------------------------
#                               Interest Buckets                               
#
printer.subheader('Interest Buckets')

# [S2.2] Keep default interest outside IDA. Deduct SA exactly once.
InterestBeforeSA = (
    deal.collateral_payment.gross_int - MServFee1 - NetPPIS1 - AggServFee
    - IndentTrustFee1 - CustodialFee1 - OwnTrustFee - FileReviewerFee
    - ExtTrustExp - StopAdvInt1 + IntAdj1 + ServAdv
    - MServExp_Input - ServAdminFee + ExessServFee
)
IntRemittanceAmt = InterestBeforeSA - PreExistingServAdv
RptIntRemittanceAmt = IntRemittanceAmt

rate_buckets = [
    ('Gross_Int[Total]', deal.collateral_payment.gross_int)
    ,'MServFee1'
    ,'NetPPIS1'
    ,'AggServFee'
    ,'IndentTrustFee1'
    ,'ExessServFee'
    ,'CustodialFee1'
    ,'OwnTrustFee'
    ,'FileReviewerFee'
    ,'ExtTrustExp'
    ,'StopAdvInt1'
    ,'IntAdj1'
    ,'ServAdv'
    ,'PreExistingServAdv'
    ,'IntRemittanceAmt'
]
print_lines_a = p_acct(rate_buckets).splitlines()
for line in print_lines_a:
    _info(line)


#-------------------------------------------------------------------------------
#                              Principal Buckets                               
#
printer.subheader('Principal Buckets')

# [S2] Principal inputs. Preserve the existing ASAP signs, including AdjPrin.
# LegacyPrinCash1 is the old remittance BEFORE separating any embedded CDA.
# It already deducts TrailingLoss1. Do not deduct the same loss a second time.
LegacyPrinCash1 = (
    SchedPrin1 + PrepayPrin1 + CurtPrin1 + CurtAdjPrin1 + LiqPrin1
    + RepurchPrin1 - NonRecovAdvPrin1 - RealLossPrin1 - TrailingLoss1 - AdjPrin1
)

# [S2] Input mapping, in dollars. Unspecified keys use the periodic feed.
# This deal's scenario assumes the receipt is embedded in legacy cash.
# [S2.2] For an already-net feed use 'embedded': 0 for the affected period.
# 'cash' replaces the periodic amount only for a verified mapping correction.
# 'loss_adj' REPLACES the signed trailing component of the coverage target.
# Do not add it on top of TrailingLoss1. No keys are carried to a later period.
# [S2.2] Keep the S2 CDA options independent of SA and default interest.
# Only verified CDA mapping exceptions belong in the dictionary below.
S2_INPUTS_BY_PERIOD = {}
S2Inputs = S2_INPUTS_BY_PERIOD.get(period, {})
if any(key not in ('cash', 'embedded', 'loss_adj') for key in S2Inputs):
    raise ValueError('[S2] Unknown key in period-specific CDA mapping')
CDACash1 = S2Inputs.get('cash', DeferredPrinAmt1 or 0)            # Wkst B32
CDAInPDA1 = S2Inputs.get('embedded', CDACash1)                  # Wkst B34
EligibleLossAdj1 = S2Inputs.get('loss_adj', TrailingLoss1)      # Wkst B35
if not 0 <= CDAInPDA1 <= CDACash1:
    raise ValueError('[S2] Require 0 <= embedded CDA <= actual CDA cash')
if CDAInPDA1 > max(0, LegacyPrinCash1):
    raise ValueError('[S2] Embedded CDA exceeds available principal cash')
if S2Inputs:
    _warn('[S2] Review period-specific cash/loss mapping: %s' % S2Inputs)

# [S2] Only embedded cash is removed from PDA. A separately remitted amount
# was never in LegacyPrinCash1. Together the two sources enter the wire once.
CDASeparate1 = CDACash1 - CDAInPDA1
PrinRemittanceAmt = LegacyPrinCash1 - CDAInPDA1                  # Wkst B41
RptPrinRemittanceAmt = PrinRemittanceAmt
# [S2] Wkst B36. Principal losses only. A negative trailing recovery offsets
# current losses. Neither CDA cash nor DefPrinLoss1 is an automatic add-on.
CurrentRealizedLoss1 = max(0, RealLossPrin1 + EligibleLossAdj1)
if CDACash1 == 0 and TrailingLoss1 != 0:
    _warn('[S2] Trailing activity with zero CDA receipt. Check PreCurrDeferredPrinCash if CDA was collected.')
RptSchedPrin1 = SchedPrin1

prin_buckets = [
    'SchedPrin1'
    ,'PrepayPrin1'
    ,'RepurchPrin1'
    ,'CurtPrin1'
    ,'CurtAdjPrin1'
    ,'NonRecovAdvPrin1'
    ,'AdjPrin1'
    ,'LiqPrin1'
    ,'RealLossPrin1'
    ,'TrailingLoss1'
    # [S2] Reconcile Wkst B32/B34/B35/B36/B41 separately.
    ,'LegacyPrinCash1'
    ,'CDACash1'
    ,'DefPrinLoss1'
    ,'CDAInPDA1'
    ,'CDASeparate1'
    ,'EligibleLossAdj1'
    ,'CurrentRealizedLoss1'
    ,'PrinRemittanceAmt'
]
print_lines_a = p_acct(prin_buckets).splitlines()
for line in print_lines_a:
    _info(line)

# [S2.2] Trace live sources without substituting any proof values.
_info('[S2.2] SOURCE period=%s ANCI_DEFI=%s Other31=%s Other32=%s '
      'PreExistAdv_Input=%s SA=%s ServAdv=%s BeforeSA=%s IDA=%s '
      'PDA=%s CDA=%s LossTarget=%s Premium=%s' %
      (period, DefaultInt, PreExistCorp1, PreExistEscrow1, PreExistAdv_Input,
       PreExistingServAdv, ServAdv, InterestBeforeSA, RptIntRemittanceAmt,
       RptPrinRemittanceAmt, CDACash1, CurrentRealizedLoss1, PrepayPen1))


#-------------------------------------------------------------------------------
#                              Pass Through Rates                              
#
printer.subheader('Pass Through Rates')

# a1_rate = 5.444
a1a_rate = 5.64
a1b_rate = 5.64
a2_rate = 5.793
a3_rate = 5.945
m1_rate = 6.372

if period > 48: #_
    a1a_rate = a1a_rate+1
    a1a_rate = a1b_rate+1
    a2_rate = a2_rate+1
    a3_rate = a3_rate+1

#_if period > 48:
    #_a1.bondcpn = min(a1_rate + 1, NetWACRate)

    #_a2.bondcpn = min(a2_rate + 1, NetWACRate)
    #_a3.bondcpn = min(a3_rate + 1, NetWACRate)
#_else:

a1a.bondcpn = min(a1a_rate, NetWACRate)
a1b.bondcpn = min(a1b_rate, NetWACRate)
a2.bondcpn = min(a2_rate, NetWACRate)
a3.bondcpn = min(a3_rate, NetWACRate)
m1.bondcpn = min(m1_rate, NetWACRate)

b1.bondcpn = NetWACRate
b2.bondcpn = NetWACRate
b3.bondcpn = NetWACRate


for b in bonds_offer_i_str:
    bond_obj = g[b]
    bond_obj_a = g[f'{b}_a']

    # Active/Inactive Classes
    bond_obj_a.bondcpn = bond_obj.bondcpn

    # Certificate Accrued Interest
    bond_obj.int_due = round(
        bond_obj.b_bal * bond_obj.bondcpn * AccrualDays / 36000, 2
    )

    # Certificate Accrued Interest - active
    bond_obj_a.int_due = round(
        bond_obj_a.b_bal * bond_obj_a.bondcpn * AccrualDays / 36000, 2
    )

    # Interest Carryover Amount
    bond_obj.cils_outstanding += bond_obj.cils_outstanding * bond_obj.bondcpn * AccrualDays / 36000

    # Certificate Accrued Interest - active
    bond_obj_a.cils_outstanding += bond_obj_a.cils_outstanding * bond_obj_a.bondcpn * AccrualDays / 36000


#_ for base/uncapped rate reporting fro active certs only
    # bp = bonds[f'{b}_a'].periodics[period]
    # setattr(bp, 'BaseRate', a1_rate)

for b in bonds_fixed_str:
    # bp = bonds[f'{b}_a'].periodics[period] # for obj not for str
    # setattr(bp, 'BaseRate', g[f'{b}_rate'])
    bonds[f'{b}_a'].periodics[period].BaseRate = g[f'{b}_rate']

for b in bonds_net_str:
    bonds[f'{b}_a'].periodics[period].BaseRate = NetWACRate

#-------------------------------------------------------------------------------
#                              Net WAC Shortfall                               
#
printer.subheader('Net WAC Shortfall')

# current period Net WAC Shortfall
# Turn into dict/list in the future
for b in bonds_fixed_str:
    b_obj = g[b]
    g[f'currNetWACShtfl_{b}'] = round(
        max(
            0, g[f'{b}_rate'] - b_obj.bondcpn
        ) * b_obj.b_bal * AccrualDays / 36000, 2
    )

    # interest accrued on unpaid Net WAC Shortfall
    g[f'intNetWACShtfl_{b}'] = round(
        g[f'unpaidNetWACShtfl_{b}'] * g[f'{b}_rate'] * AccrualDays / 36000, 2
    )

    g[f'unpaidNetWACShtfl_{b}'] += g[f'intNetWACShtfl_{b}']

    g[f'NetWACShtfl_{b}'] = g[f'currNetWACShtfl_{b}'] + g[f'unpaidNetWACShtfl_{b}']

NetWACShtfl_a = sum(g[f'NetWACShtfl_{b}'] for b in bonds_snr_str)

# total interest payable
for b in bonds_fixed_str:
    g[
        f'TotIntPay_{b}'
    ] = g[b].int_due + g[f'NetWACShtfl_{b}']

for b in bonds_net_str:
    g[f'TotIntPay_{b}'] = g[b].int_due


#-------------------------------------------------------------------------------
#                       Class XS Interest Payment Amount                       
#
printer.subheader('Class XS Interest Payment Amount')

# Class XS Accrual Rate
int_due_total = sum(b.int_due for b in bonds_offer_i)
int_due_total_a = sum(b.int_due for b in bonds_offer_a)

ClassXSAccrualRate = max(
    0, BegPrincipalBal * NetWACRate * AccrualDays / 36000 - int_due_total
) / BegPrincipalBal * 36000 / AccrualDays

ClassXSIntPmtAmt = xs.b_bal * ClassXSAccrualRate * AccrualDays / 36000

xs.bondcpn = ClassXSAccrualRate

for line in printer.num(
    ['BegPrincipalBal', 'NetWACRate']
).splitlines():
    _info(line)


# Class XS_a Accrual Rate
ClassXSaAccrualRate = max(
    0, BegPrincipalBal * NetWACRate * AccrualDays / 36000 - int_due_total_a
) / BegPrincipalBal * 36000 / AccrualDays

ClassXSaIntPmtAmt = xs_a.b_bal * ClassXSaAccrualRate * AccrualDays / 36000

# This somehow not writing into it
xs_a.bondcpn = ClassXSaAccrualRate
# This will work
bonds['xs'].periodics[period].BaseRate = xs_a.bondcpn = bonds['xs_a'].periodics[period].BaseRate = xs.bondcpn

for b in bonds:
    _info("int. due | " + p_acct(b.name, b.int_due))

#_ for base/uncapped rate reporting
bonds['xs_a'].periodics[period].BaseRate = xs_a.bondcpn

for line in printer.num(['ClassXSaIntPmtAmt', 'ClassXSAccrualRate']).splitlines():
    _info(line)

_debug(printer.num('xs Rate', xs.bondcpn))
_debug(printer.num('xs Rate', bonds['xs'].periodics[period].BaseRate))
_debug(printer.num('xs_a Rate', xs_a.bondcpn))
_debug(printer.num('xs_a Rate', bonds['xs_a'].periodics[period].BaseRate))

# [S2] Wkst D83. Premium is included in the entitlement once. The CDA
# portion is added after Net WAC, at the same step as its dedicated cash.
ClassXSIntPmtAmt += PrepayPen1


#-------------------------------------------------------------------------------
#                          Interest Carryover Amount                           
#
printer.subheader('Interest Carryover Amount')

'''
for b in bonds:
    _info("cils o/s | " + p_acct(b.name, b.cils_outstanding))

    g[f'cils_int_{b}'] = b.cils_outstanding * b.bondcpn * AccrualDays / 36000

    bonds[b.name].periodics[period].DeferredIntAccrued = round(
        g[f'cils_int_{b}'], 2
    )

    _info("cils int | " + p_acct(
        b.name, bonds[b.name].periodics[period].DeferredIntAccrued
    ))
'''

#-------------------------------------------------------------------------------
#                          Delinquency Trigger Event                           
#
printer.subheader('Delinquency Trigger Event')
# -------------------------------------------
# Jan 2025 through Dec 2027 15.00% (1-24)
# Jan 2028 through Dec 2028 15.00% (25-36)
# Jan 2029 through Dec 2029 20.00% 37-60)
# Jan 2030 and thereafter 25.00% (>= 61)

# -------------------------------------------
if period >= 61:
    DelinqPctThreshold = 0.25
elif period >= 37:
    DelinqPctThreshold = 0.20
elif period >= 25:
    DelinqPctThreshold = 0.15
else:
    DelinqPctThreshold = 0.15

if period == 1:
    SixtyDayPlusDel = [0] * 7

if monthly_processing == 1:
    Count = 6
    TotSixtyDayPlusDel = 0
    while Count > 1:
        SixtyDayPlusDel[Count] = SixtyDayPlusDel[Count - 1]
        TotSixtyDayPlusDel = TotSixtyDayPlusDel + SixtyDayPlusDel[Count]
        Count = Count - 1
    
    # _SixtyDayPlusDel[1]         = (Del2UpbBal1     + Del3UpbBal1    + Del4UpbBal1 + Del5UpbBal1 + Del6UpbBal1
    # _+ Bk2UpbBal1  + Bk3UpbBal1     + Bk4UpbBal1  + Bk5UpbBal1  + Bk6UpbBal1
    # _+ For2UpbBal1 + For3UpbBal1 + For4UpbBal1 + For5UpbBal1 + For6UpbBal1
    # _+ Reo2UpbBal1 + Reo3UpbBal1 + Reo4UpbBal1 + Reo5UpbBal1 + Reo6UpbBal1
    # _+ ModBalance12Month1) / EndPrincipalBal;
    SixtyDayPlusDel[1] = (Del2UpbBal1 + Del3UpbBal1 + Del4UpbBal1 + Del5UpbBal1 + Del6UpbBal1 + Bk2UpbBal1 + For2UpbBal1 + Reo2UpbBal1 + ModBalance12Month1) / EndPrincipalBal
    TotSixtyDayPlusDel = TotSixtyDayPlusDel + SixtyDayPlusDel[1]
    SixMoRolDelAvg = TotSixtyDayPlusDel / min(period, 6)
else:
    SixMoRolDelAvg = 0

if SixMoRolDelAvg > DelinqPctThreshold:
    DelinqTriggerEvent = 1 # Trigger Event
else:
    DelinqTriggerEvent = 0

for line in printer.num(
    ['TotSixtyDayPlusDel', 'SixMoRolDelAvg', 'ModBalance12Month1']
).splitlines():
    _info(line)


#-------------------------------------------------------------------------------
#                        Cumulative Loss Trigger Event                         
#
printer.subheader('Cumulative Loss Trigger Event')

if period >= 61:
    LossPctThreshold = 0.08
elif period >= 49:
    LossPctThreshold = 0.06
elif period >= 37:
    LossPctThreshold = 0.03
else:
    LossPctThreshold = 0.02
        
if period == 1:
   CumRealLoss1=0 #_

# [S2] Loan trigger history stays on reported losses. Extra principal and
# a transfer of cash to XS do not reverse or increase reported loan losses.
CumRealLoss1 = CumRealLoss1 + RealLossTotal1 + TrailingLoss1

if CumRealLoss1 / OrigPrincipalBal > LossPctThreshold:
    CumLossTriggerEvent = 1 # Trigger Event
else:
    CumLossTriggerEvent = 0

#-------------------------------------------------------------------------------
#                                 Credit Event                                 
#
if CumLossTriggerEvent == 1 or DelinqTriggerEvent == 1 or SnrNoteAmt == 0:
    CreditEvent = 1
else:
    CreditEvent = 0

#-------------------------------------------------------------------------------
#                           Class B-3 Trigger Event                            
#

# If b_bal[A1] = 0 AND NetWACShtfl = 0
# B3trigger = 1;
# Else
# B3trigger = 0;
# Endif;

#===============================================================================
#                      Payments - Indenture Section 3.03                       
#===============================================================================
printer.header('Payments - Indenture Section 3.03')

#-------------------------------------------------------------------------------
#                (b) Payment of the Interest Remittance Amount                 
#
printer.subheader('(b) Payment of the Interest Remittance Amount')

for b in bonds_offer_i:
    IntRemittanceAmt = pay_interest_sequentially(b, IntRemittanceAmt)
    IntRemittanceAmt = pay_deferred_int_sequentially(b, IntRemittanceAmt)

# (viii) Excess Cashflow
MonthlyExcessCF = max(IntRemittanceAmt, 0)

_info(p_acct('MonthlyExcessCF'))

# for reporting
RptSrIntPaidFromIDA = sum(b.int_paid + b.cils_paid for b in bonds_snr)
RptM1IntPaidFromIDA = m1.int_paid + m1.cils_paid
RptB1IntPaidFromIDA = b1.int_paid + b1.cils_paid
RptB2IntPaidFromIDA = b2.int_paid + b2.cils_paid
RptB3IntPaidFromIDA = b3.int_paid + b3.cils_paid


#-------------------------------------------------------------------------------
#                (c) Payment of the Principal Remittance Amount                
#
printer.subheader('(b) Payment of the Principal Remittance Amount')

if CreditEvent == 0: # Credit Event not in effect (i)
    # (A)
    PrinRemittanceAmt = pay_interest_sequentially(a1a, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a1a, PrinRemittanceAmt)

    PrinRemittanceAmt = pay_interest_sequentially(a1b, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a1b, PrinRemittanceAmt)

    # (B)
    PrinRemittanceAmt = pay_interest_sequentially(a2, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a2, PrinRemittanceAmt)

    PrinRemittanceAmt = pay_interest_sequentially(a3, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a3, PrinRemittanceAmt)

    # [S2] Wkst AG73:AG76. Only ordinary PDA participates in this split.
    # Keep the existing sequential credit-event branch below intact.
    PrinRemittanceAmt = pay_prin_prorata(bonds_snr, PrinRemittanceAmt)

    # (D) - (E)
    PrinRemittanceAmt = pay_interest_sequentially(m1, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(m1, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_prin_sequentially([m1], PrinRemittanceAmt)

    # (F) - (G) - (H) - (I)
    # (J) - (K)
    # pay Class B-3 first, will calculate  Remaining Net Wac Shortfall amount  after priority payment per 3.03(d)(iii) from Monthly
    # Excess Cashflow, then adjust Class B-3 payment per3.03(c)(i)(J) section
    for b in bonds_net:
        PrinRemittanceAmt = pay_interest_sequentially(b, PrinRemittanceAmt)
        PrinRemittanceAmt = pay_deferred_int_sequentially(b, PrinRemittanceAmt)
        PrinRemittanceAmt = pay_prin_sequentially([b], PrinRemittanceAmt)

else: # Credit Event is in effect (ii)
    # (A)
    PrinRemittanceAmt = pay_interest_sequentially(a1a, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a1a, PrinRemittanceAmt)

    PrinRemittanceAmt = pay_interest_sequentially(a1b, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a1b, PrinRemittanceAmt)

    # (B)
    PrinRemittanceAmt = pay_interest_sequentially(a2, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a2, PrinRemittanceAmt)

    # (C)
    PrinRemittanceAmt = pay_prin_sequentially([a1a], PrinRemittanceAmt)
    PrinRemittanceAmt = pay_prin_sequentially([a1b], PrinRemittanceAmt)

    # (D)
    PrinRemittanceAmt = pay_prin_sequentially([a2], PrinRemittanceAmt)

    # (E)
    PrinRemittanceAmt = pay_interest_sequentially(a3, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(a3, PrinRemittanceAmt)

    # (F)
    PrinRemittanceAmt = pay_prin_sequentially([a3], PrinRemittanceAmt)

    # (G)-(H)
    PrinRemittanceAmt = pay_interest_sequentially(m1, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_deferred_int_sequentially(m1, PrinRemittanceAmt)
    PrinRemittanceAmt = pay_prin_sequentially([m1], PrinRemittanceAmt)

    # (I)-(J)-(K)-(L) (M)-(N)
    # (pay Class B-3 first, will calculate  Remaining Net Wac Shortfall amount  after priority payment per 3.03(d)(iii) from Monthly
    # Excess Cashflow, then adjust Class B-3 payment per 3.03(c)(ii)(J)
    for b in bonds_net:
        PrinRemittanceAmt = pay_interest_sequentially(b, PrinRemittanceAmt)
        PrinRemittanceAmt = pay_deferred_int_sequentially(b, PrinRemittanceAmt)
        PrinRemittanceAmt = pay_prin_sequentially([b], PrinRemittanceAmt)

# 3.03 (i) (c) (L) / 3.03(c) (ii) (O)  calculate the excess cash flow

MonthlyExcessCF = MonthlyExcessCF + PrinRemittanceAmt
#_RptMonthlyExcessCF = MonthlyExcessCF

# may not be needed if waterfall reporting is not required
# for reporting
RptSrIntPaidFromPDA = a1a.int_paid + a1b.int_paid + a2.int_paid + a3.int_paid - RptSrIntPaidFromIDA
RptM1IntPaidFromPDA = m1.int_paid - RptM1IntPaidFromIDA
RptB1IntPaidFromPDA = b1.int_paid - RptB1IntPaidFromIDA
RptB2IntPaidFromPDA = b2.int_paid - RptB2IntPaidFromIDA
RptB3IntPaidFromPDA = b3.int_paid - RptB3IntPaidFromIDA

RptSrPrinPaidFromPDA = a1a.prin_paid + a1b.prin_paid + a2.prin_paid + a3.prin_paid
RptM1PrinPaidFromPDA = m1.prin_paid
RptB1PrinPaidFromPDA = b1.prin_paid
RptB2PrinPaidFromPDA = b2.prin_paid
RptB3PrinPaidFromPDA = b3.prin_paid


#-------------------------------------------------------------------------------
#                    (d) Payment of Monthly Excess Cashflow                    
#
printer.subheader('(d) Payment of Monthly Excess Cashflow')
# [S2] Wkst AR73. Unused interest and principal are already in the pool.
# Default interest and the reserve withdrawal can fund principal. Hold the
# premium until BA73 and the CDA receipt until BA83.
ExcessReserveAcctBegBal = priorExcessReserveBal
ExcessReserveAcctWithdrawal = ExcessReserveAcctBegBal
# [S2.2] Add ANCI_DEFI once to MECF before the extra principal cap.
# Premium and CDA stay in their existing downstream steps.
UnusedPrincipalForMECF = PrinRemittanceAmt
UnusedInterestForMECF = max(IntRemittanceAmt, 0)
MonthlyExcessCF += DefaultInt + ExcessReserveAcctWithdrawal
RptMonthlyExcessCF = MonthlyExcessCF
_info(p_acct('RptMonthlyExcessCF'))

# [S2] (i) Wkst AP:AQ:AR. One cap for all classes, A1A through B3.
# Record actual cash used separately from the helper's unspent limit.
extraPDA = max(0, min(CurrentRealizedLoss1, MonthlyExcessCF))
(extraPDARemaining,), MonthlyExcessCF = pay_prin_sequentially(
    bonds_offer_i, until_amt=extraPDA, pda=MonthlyExcessCF
)
RptExtraPDAPaid = RptMonthlyExcessCF - MonthlyExcessCF
RptMECFAfterCurrent = MonthlyExcessCF
_info(p_acct('extraPDA'))
_info(p_acct('RptExtraPDAPaid'))
_info(p_acct('RptMECFAfterCurrent'))
# [S2.2] Show the cap and remaining cash before any prior-loss payments.
_info('[S2.2] MECF unusedIDA=%s unusedPDA=%s default=%s reserve=%s '
      'available=%s limit=%s paid=%s afterCurrent=%s' %
      (UnusedInterestForMECF, UnusedPrincipalForMECF, DefaultInt,
       ExcessReserveAcctWithdrawal, RptMonthlyExcessCF, extraPDA,
       RptExtraPDAPaid, RptMECFAfterCurrent))

# [S2] (ii)(A) AS:AU and (ii)(B) AV:AX. Use opening applied losses
# only. A current-period bond write-down is determined after distributions.
PriorAppliedRL = max(0, CumAppliedRealLoss)
(PriorPaydownRemaining,), MonthlyExcessCF = pay_prin_sequentially(
    bonds_offer_i, until_amt=PriorAppliedRL, pda=MonthlyExcessCF
)
RptPriorPaydown = RptMECFAfterCurrent - MonthlyExcessCF
BeforeReimbursement = MonthlyExcessCF
MonthlyExcessCF = pay_past_prin_sequentially(bonds_offer_i, MonthlyExcessCF)
RptPriorReimbursement = BeforeReimbursement - MonthlyExcessCF

# [S2] Wkst BA73 = AX81 + B67. Premium first becomes available here.
MonthlyExcessCF += PrepayPen1

# (iii) Net WAC Shortfall Reserve Account
NetWACShtfl = NetWACShtfl_a + g[f'NetWACShtfl_m1']

# [S2] Reset period activity even when no shortfall is due. Preserve the
# outstanding balance variables, which carry to the following period.
RptNetWACShtflResAcct = 0
for b in bonds_fixed_str:
    g[f'NetWACShtflPaid_{b}'] = 0
   
if NetWACShtfl > 0:
    MonthlyExcessCF, (NetWACShtfl,), NetWacShrtFlReserve = pay(
        MonthlyExcessCF, until_amt=NetWACShtfl, to=NetWacShrtFlReserve
    ) # NetWacShrtFlReserve is Net WAC Shortfall Reserve Account

    RptNetWACShtflResAcct = NetWacShrtFlReserve # for account reporting for later remaining calculation
    for b in bonds_fixed_str:
        g[f'unpaidInt_Due_{b}'] = g[b].fresh_cils
        g[b].int_due += g[f'NetWACShtfl_{b}']

    # NetWACShtflPay_a1    =NetWACShtfl_a1;
    # NetWacShrtFlReserve     = NetWacShrtFlReserve - NetWACShtflPay_a1;

    # PAY_PRORATA TO a1a,a1b DUE_AMOUNTS NetWACShtfl_a1a, NetWACShtfl_a1b UNTIL NetWACShtfl FROM NetWacShrtFlReserve;

    # PAY TO NetWACShtfl_a2 UNTIL NetWACShtfl FROM NetWacShrtFlReserve;
    # PAY TO NetWACShtfl_a3 UNTIL NetWACShtfl FROM NetWacShrtFlReserve;

    # pro rata to a1a and a1b, sequential to the rest

    NetWacShrtFlReserve = pay_interest_sequentially(
        bonds_fixed, NetWacShrtFlReserve
    )

    for b in bonds_fixed_str:
        b_obj = g[b]
        g[f'NetWACShtflPaid_{b}'] = b_obj.last_int_paid

        g[f'unpaidNetWACShtfl_{b}'] = max(
            0, g[f'TotIntPay_{b}'] - b_obj.int_paid - g[f'unpaidInt_Due_{b}']
        )

        # adjust Int_Due to prevent cils due to unpaid NetWACShftl
        b_obj.int_due -= g[f'unpaidNetWACShtfl_{b}']


# Adj payment to class B-3 per Sec 3.03(b)(vii),3.03(c)(i)(J),and(ii)(M) - Use Int&Cils paid to B3 to cover Cap Carryover of a1,a2,a3,m1 if any remaining unpaid after Sect(d)(iii) above

# Calculate remaining Net WAC shortfall unpaid

NetWACShtflRemaining = max(NetWACShtfl_a - RptNetWACShtflResAcct, 0)
# NetWACShtflRemaining=unpaidNetWACShtfl_a1a+unpaidNetWACShtfl_a1b +unpaidNetWACShtfl_a2+unpaidNetWACShtfl_a3

B3IntAndCilsPaid = b3.int_paid + b3.cils_paid # paid in 3.03(b)(c)

if period >48 and NetWACShtflRemaining > 0 and B3IntAndCilsPaid > 0:

    NetWACShtflResAcctfromB3 = 0

    B3IntPaid = b3.int_paid

    # Cils_Outstanding[b3] is decreasing by cils_paid[b3]
    B3Unpaid = b3.int_due - b3.int_paid + b3.cils_outstanding

    B3IntAndCilsPaid, (NetWACShtflRemaining,), NetWACShtflResAcctfromB3 = pay(
        B3IntAndCilsPaid
        ,until_amt=NetWACShtflRemaining
        ,to=NetWACShtflResAcctfromB3
    )

    RptNetWACShtflResAcctfromB3 = NetWACShtflResAcctfromB3

    for line in p_acct(
        ['NetWACShtfl_a1a', 'NetWACShtfl_a1b', 'NetWACShtfl_a2', 'NetWACShtfl_a3']
    ).splitlines():
        _info(line)

    for b in bonds_fixed_str:
        b_obj = g[b]
        g[f'NetWACShtfl_{b}'] -= g[f'NetWACShtflPaid_{b}']

        b_obj.int_due += g[f'NetWACShtfl_{b}']
        g[f'unpaidInt_Due_{b}'] = b_obj.fresh_cils

    for line in p_acct(
        ['NetWACShtfl_a1a', 'NetWACShtfl_a1b', 'NetWACShtfl_a2', 'NetWACShtfl_a3']
    ).splitlines():
        _info(line)

    NetWACShtflResAcctfromB3 = pay_interest_sequentially(
        bonds_fixed, NetWACShtflResAcctfromB3
    )

    for b in bonds_fixed_str:
        b_obj = g[b]
        g[f'NetWACShtflPaidbyB3_{b}'] = b_obj.last_int_paid

        g[f'unpaidInt_Due_{b}'] = max(
            0, g[f'TotIntPay_{b}'] - b_obj.int_paid - g[f'unpaidInt_Due_{b}']
        )

        # adjust Int_Due to prevent cils due to unpaid NetWACShftl
        b_obj.int_due -= g[f'unpaidNetWACShtfl_{b}']
    

    # reduce  class B3 Int_Due, Interest Remittance Amount that would otherwise be used to pay the Interest Payment Amount or any Interest
    # Shortfall to the Class B-3 that is deposited into Net Wac Shortfall reserve account and paid to Class A (per payment priority Sec 3.03)  should NOT be counted as part of interest shortfall for class B-3 and will NOT be reimbursed to Class B-3.

    NetWacShtflPaidbyB3_int = -1 * min(sum(
        g[f'NetWACShtflPaidbyB3_{b}'] for b in bonds_fixed_str
    ), B3IntPaid)
        
    NetWacShtflPaidbyB3_cils = -1 * (sum(
        g[f'NetWACShtflPaidbyB3_{b}'] for b in bonds_fixed_str
    ) + NetWacShtflPaidbyB3_int)

    NetWacShtflPaidbyB3_int = pay_interest_sequentially(b3, NetWacShtflPaidbyB3_int) # decrease class B3 int paid  in 3.03(b) (c) above by a negative amount
    NetWacShtflPaidbyB3_cils = pay_deferred_int_sequentially(b3, NetWacShtflPaidbyB3_cils) # decrease class B3 int paid  in 3.03(b) (c) above by a negative amount

    # or adjust int paid to B-3 ?
    # int_paid[b3] = int_paid[b3]+NetWacShtflPaidbyB3_int
    # Cils_Outstanding[b3] = Cils_Outstanding[b3] - NetWacShtflPaidbyB3_cils

    b3.int_due = b3.int_due + NetWacShtflPaidbyB3_int
    # Cils_Outstanding[b3] = Cils_Outstanding[b3] +   NetWacShtfPaidbyB3_cils; # not needed since cils is a dynamaic value

# [S2] (iv) Wkst BA83 and D83. Only the XS step receives the CDA cash.
# Floor the non-CDA entitlement before adding the dedicated receipt so that
# a large Net WAC shortfall cannot reduce the CDA component.
RptNetWACPaid = sum(g[f'NetWACShtflPaid_{b}'] for b in bonds_fixed_str)
ClassXSIntPmtAmt = max(0, ClassXSIntPmtAmt - RptNetWACPaid) + CDACash1
xs.int_due = ClassXSIntPmtAmt
RptXSAvailable = MonthlyExcessCF + CDACash1
MonthlyExcessCF = pay_interest_sequentially(xs, RptXSAvailable)
MonthlyExcessCF = pay_deferred_int_sequentially(xs, MonthlyExcessCF)
RptXSIntPaid = xs.int_paid
RptPrepayPen1 = PrepayPen1
# [S2.2] Source reporting only. The cash has already entered MECF.
rptdefaultint = DefaultInt
_info("int. due | " + p_acct('xs', xs.int_due))
_info(p_acct('RptXSAvailable'))
_info(p_acct('RptXSIntPaid'))

# (v) fifth, to the transaction parties, on a pro rata basis, any fees, expenses or indemnification amounts
# not previously paid due to application of the Annual Cap;

# 3.03(d)(vi) Remaining to Excess Reserve Account #ww added 202402
ExcessReserveAcctDeposit = MonthlyExcessCF
MonthlyExcessCF = MonthlyExcessCF - ExcessReserveAcctDeposit

# Excess Reserve Balance Activity #ww added 202402
# ***************************
ExcessReserveAcctEndBal = ExcessReserveAcctBegBal - ExcessReserveAcctWithdrawal + ExcessReserveAcctDeposit

priorExcessReserveBal = ExcessReserveAcctEndBal

# to Class R
r.int_due = MonthlyExcessCF
MonthlyExcessCF = pay_interest_sequentially(r, MonthlyExcessCF)

# for reporting
RptSrPrinPaidFromMECF = sum(b.prin_paid for b in bonds_snr) - RptSrPrinPaidFromPDA
RptM1PrinPaidFromMECF = m1.prin_paid - RptM1PrinPaidFromPDA
RptB1PrinPaidFromMECF = b1.prin_paid - RptB1PrinPaidFromPDA
RptB2PrinPaidFromMECF = b2.prin_paid - RptB2PrinPaidFromPDA
RptB3PrinPaidFromMECF = b3.prin_paid - RptB3PrinPaidFromPDA

RptPrinPaidFromMECF = RptSrPrinPaidFromMECF + RptM1PrinPaidFromMECF + RptB1PrinPaidFromMECF + RptB2PrinPaidFromMECF + RptB3PrinPaidFromMECF

# ***************************************
# 3.03 (k) class SA payment updated ww 202309
# ***************************************
# Class SA Monthly Remittance Amount
# [S2.2] Pay the SA amount already set aside from IDA.
ClassSAMonthlyRemitAmt = PreExistingServAdv

ClassSAMonthlyRemitAmt = pay_prin_sequentially([sa], ClassSAMonthlyRemitAmt)


#===============================================================================
#       Allocation of Losses, Subsequent Recoveries, etc Indenture 3.21        
#===============================================================================
printer.header('Allocation of Losses, Subsequent Recoveries, etc Indenture 3.21')

# [S2] Wkst B70. After all cash payments, compare the eight offered
# balances with pool UPB. Include A1A and A1B, exclude A1, PT, XS and SA.
# Write down the residual deficit in reverse order. Extra PDA is already
# reflected in currb_bal and must not be subtracted from the deficit again.
RptCertBegBal = sum(b.b_bal for b in bonds_offer_i)
AppliedRealLoss = max(0, sum(b.currb_bal for b in bonds_offer_i) - EndPrincipalBal)
RptAppliedRealLoss = AppliedRealLoss
AppliedRealLoss = alloc_loss_sequentially(
    [b3, b2, b1, m1, a3, a2, a1b, a1a], AppliedRealLoss
)

# (b) Note Write-up Amounts and Subsequent Recoveries
CertEndBal = sum(b.currb_bal for b in bonds_offer_i)
# [S2] Wkst B65. A cash reimbursement has already reduced outstanding
# CPLS. Limit noncash write-ups to outstanding losses and surplus UPB.
# CDA receipts are excluded from pool UPB and do not reduce it again.
OutstandingBeforeWriteup = sum(max(0, b.cpls_outstanding) for b in bonds_offer_i)
NoteWriteupAmt = min(OutstandingBeforeWriteup, max(0, EndPrincipalBal - CertEndBal))

# [S2] Apply negative losses senior first. Measure the realized movement
# on the bond, independently of the helper's return convention.
WriteupLeft = NoteWriteupAmt
for b in bonds_offer_i_str:
    WriteupForClass = min(max(0, g[b].cpls_outstanding), WriteupLeft)
    g[f'NoteWriteupAmt_{b}'] = -WriteupForClass
    if WriteupForClass > 0:
        CPLSBeforeWriteup = g[b].cpls_outstanding
        alloc_loss_sequentially(g[b], -WriteupForClass)
        WriteupForClass = CPLSBeforeWriteup - g[b].cpls_outstanding
        g[f'NoteWriteupAmt_{b}'] = -WriteupForClass
        WriteupLeft = max(0, WriteupLeft - WriteupForClass)

# [S2] Wkst T85 and B28. Carry actual closing CPLS after write-ups.
# Keep the balance check independent of the wire check. Do not plug it.
RptNoteWriteupAmt = NoteWriteupAmt - WriteupLeft
CumAppliedRealLoss = sum(max(0, b.cpls_outstanding) for b in bonds_offer_i)
CertEndBal = sum(b.currb_bal for b in bonds_offer_i)
RptCertBalanceGap = CertEndBal - EndPrincipalBal
_info(p_acct('RptCertBalanceGap'))
_info(p_acct('CumAppliedRealLoss'))
# [S2.2] Trace the actual payout and loss, including any opening gap.
_info('[S2.2] RESULT A1A=%s XS=%s SA=%s applied=%s B3loss=%s '
      'openingCertMinusPool=%s closingCertMinusPool=%s' %
      (a1a.prin_paid, xs.int_paid, sa.prin_paid, RptAppliedRealLoss,
       b3.fresh_cpls, RptCertBegBal - BegPrincipalBal, RptCertBalanceGap))

_info(p_acct(
    'EndPrincipalBal - CertEndBal', EndPrincipalBal - CertEndBal
))
_info(p_acct('EndPrincipalBal'))


#===============================================================================
#                             Set notional balance                             
#===============================================================================
printer.header('Set notional balance')

# *********************
xs_prin = max(0, xs.b_bal - EndPrincipalBal)
_info(p_acct('xs_b_bal_total', xs.b_bal))
_info(p_acct('xs_prin'))

xs_prin = pay_prin_sequentially([xs], xs_prin)


#===============================================================================
#                          Exchangeable Combinations                           
#===============================================================================
printer.header('Exchangeable Combinations')

#-------------------------------------------------------------------------------
#                    Ex_combo 1: a1a, a1b exchanged for a1                     
#
printer.subheader('Ex_combo 1: a1a, a1b exchanged for a1')

# GET TOTAL 
IntPaid_a = sum(b.int_paid for b in bonds_ex_1)
CilsPaid_a = sum(b.cils_paid for b in bonds_ex_1)
CplsPaid_a = sum(b.cpls_paid for b in bonds_ex_1)
PrinPaid_a = sum(b.prin_paid for b in bonds_ex_1) - CplsPaid_a
Loss_a = sum(b.fresh_cpls for b in bonds_ex_1)
NoteWriteupAmt_pt = sum(g[f'NoteWriteupAmt_{b}'] for b in bonds_ex_1_str)

a1.int_due = sum(b.int_due for b in bonds_ex_1)

_info("int. due | " + p_acct('a1', a1.int_due))
_info(p_acct('CilsPaid_a'))

IntPaid_a = pay_interest_prorata(a1, by='intdue', ida=IntPaid_a)
CilsPaid_a = pay_deferred_int_sequentially(a1, ida=CilsPaid_a)

_info("cils paid | " + p_acct('a1', a1.cils_paid))

# PAY_PAST_INTEREST_PRORATA TO pt BY_CILS FROM CilsPaid_a; # ww removed 202401
PrinPaid_a = pay_prin_sequentially([a1], PrinPaid_a)
CplsPaid_a = pay_past_prin_sequentially(a1, CplsPaid_a)
Loss_a = alloc_loss_prorata(a1, Loss_a)

NetWACShtflPaid_a1 = sum(g[f'NetWACShtflPaid_{b}'] for b in bonds_ex_1_str)
currNetWACShtfl_a1 = sum(g[f'currNetWACShtfl_{b}'] for b in bonds_ex_1_str)
intNetWACShtfl_a1 = sum(g[f'intNetWACShtfl_{b}'] for b in bonds_ex_1_str)

_info("int. paid | " + p_acct('a1', a1.int_paid))
_info("prin paid | " + p_acct('a1', a1.prin_paid))
_info("int. due | " + p_acct('a1', a1.int_due))

#-------------------------------------------------------------------------------
#                           Ex_combo 1: Active Certs                           
#
printer.subheader('Ex_combo 1: Active Certs')

for b in bonds_ex_1_str:
    b_obj = g[b]
    b_a_obj = g[f'{b}_a']

    g[f'{b}_pct'] = b_a_obj.origb_bal / b_obj.origb_bal

    b_obj = g[b]
    b_a_obj = g[f'{b}_a']

    _pct = g[f'{b}_pct']
    _debug(printer.num(f'{b}_pct', _pct))

    active = 'a'

    g[f'IntPaid_{active}'] = b_obj.int_paid * _pct
    g[f'CilsPaid_{active}'] = b_obj.cils_paid * _pct
    g[f'CplsPaid_{active}'] = b_obj.cpls_paid * _pct
    g[f'PrinPaid_{active}'] = b_obj.prin_paid * _pct - g[f'CplsPaid_{active}']
    g[f'Loss_{active}'] = g[b].fresh_cpls * _pct

    g[f'IntPaid_{active}'] = pay_interest_prorata(
        b_a_obj, by='intdue', ida=g[f'IntPaid_{active}']
    )
    g[f'CilsPaid_{active}'] = pay_past_interest_prorata(
        b_a_obj, by='cils', ida=g[f'CilsPaid_{active}']
    )
    g[f'PrinPaid_{active}'] = pay_prin_sequentially(
        [b_a_obj], g[f'PrinPaid_{active}']
    )
    g[f'CplsPaid_{active}'] = pay_past_prin_sequentially(
        b_a_obj, g[f'CplsPaid_{active}']
    )
    g[f'Loss_{active}'] = alloc_loss_prorata(
        b_a_obj, g[f'Loss_{active}']
    )
    g[f'SchedPrinAmt{b}'] = b_obj.prin_paid * _pct

SchedPrinAmta1 = sum(g[f'SchedPrinAmt{b}'] for b in bonds_ex_1_str)

#-------------------------------------------------------------------------------
#           Ex_combo 2: Offerred Bonds, SA, XS exchanged for cls PT            
#
printer.subheader('Ex_combo 2: Offerred Bonds, SA, XS exchanged for cls PT')

# [S2] PT receives the combined XS payment through xs.int_paid.
# Do not append CDA to either PT or the active certificates a second time.
IntDue_a = int_due_total + xs.int_due
IntPaid_a = sum(b.int_paid for b in bonds_offer_i) + xs.int_paid
CilsPaid_a = sum(b.cils_paid for b in bonds_offer_i) + xs.cils_paid
CplsPaid_a = sum(b.cpls_paid for b in bonds_offer_i)
PrinPaid_a = sum(b.prin_paid for b in bonds_offer_i) + sa.prin_paid - CplsPaid_a
Loss_a = sum(b.fresh_cpls for b in bonds_offer_i)
NoteWriteupAmt_pt = sum(
    g[f'NoteWriteupAmt_{b}'] for b in bonds_offer_i_str
)

pt.int_due = IntDue_a #_ww added 202406

_info("int. due | " + p_acct('pt', pt.int_due))
_info(p_acct('CilsPaid_a'))

IntPaid_a = pay_interest_prorata(pt, by='intdue', ida=IntPaid_a)
CilsPaid_a = pay_deferred_int_sequentially(pt, ida=CilsPaid_a) #_ ww added 202406

_info("cils paid | " + p_acct('pt', pt.cils_paid))

# PAY_PAST_INTEREST_PRORATA TO pt BY_CILS FROM CilsPaid_a; # ww removed 202401
PrinPaid_a = pay_prin_sequentially([pt], PrinPaid_a)
CplsPaid_a = pay_past_prin_sequentially(pt, CplsPaid_a)
Loss_a = alloc_loss_prorata(pt, Loss_a)

_info("int. paid | " + p_acct('pt', pt.int_paid))
_info("prin paid | " + p_acct('pt', pt.prin_paid))

# Exchange_combination = 2: class a1 & a2 & a3, m1, b1, b2, b3, XS can be exchanged for class PT1 #_ Added 202405

#IntPaid_a = a1.int_paid + a2.int_paid + a3.int_paid + m1.int_paid + b1.int_paid + b2.int_paid + b3.int_paid + xs.int_paid
#_IntPaid_a = IntPaid_a + a1.cils_paid + a2.cils_paid + a3.cils_paid + m1.cils_paid + b1.cils_paid + b2.cils_paid + b3.cils_paid + xs.cils_paid # ww added cils payment 202401

#CilsPaid_a = a1.cils_paid + a2.cils_paid + a3.cils_paid + m1.cils_paid + b1.cils_paid + b2.cils_paid + b3.cils_paid + xs.cils_paid
#CplsPaid_a = a1.cpls_paid + a2.cpls_paid + a3.cpls_paid + b1.cpls_paid + b2.cpls_paid + b3.cpls_paid + m1.cpls_paid
#PrinPaid_a = a1.prin_paid + a2.prin_paid + a3.prin_paid + b1.prin_paid + b2.prin_paid + b3.prin_paid + m1.prin_paid  - CplsPaid_a # NO SA class
#Loss_a = a1.fresh_cpls + a2.fresh_cpls + a3.fresh_cpls + b1.fresh_cpls + b2.fresh_cpls + b3.fresh_cpls + m1.fresh_cpls
#NoteWriteupAmt_pt = NoteWriteupAmt_a1 + NoteWriteupAmt_a2 + NoteWriteupAmt_a3 + NoteWriteupAmt_b1 + NoteWriteupAmt_b2 + NoteWriteupAmt_b3 + NoteWriteupAmt_m1

#pt1.int_due = IntPaid_a #_ww added 202406

_info("int. due | " + p_acct('pt', pt.int_due))

#IntPaid_a = pay_interest_prorata(pt1, by='intdue', ida=IntPaid_a)
#CilsPaid_a = pay_deferred_int_sequentially(pt1, ida=CilsPaid_a) #_ ww added 202406
#print( 'line 1119 pt1.cils_paid' , pt1.cils_paid )
# PAY_PAST_INTEREST_PRORATA TO pt BY_CILS FROM CilsPaid_a; # ww removed 202401
#PrinPaid_a = pay_prin_sequentially([pt1], PrinPaid_a)
#CplsPaid_a = pay_past_prin_sequentially(pt1, CplsPaid_a)
#Loss_a = alloc_loss_prorata(pt1, Loss_a)

# Following the proof

#-------------------------------------------------------------------------------
#                           Ex_combo 2: Active Certs                           
#
printer.subheader('Ex_combo 2: Active Certs')

for b in bonds_ex_2_str:
    b_obj = g[b]
    b_a_obj = g[f'{b}_a']

    #if b in ['a1']:
    #    g[f'{b}_pct'] = (
    #        sum(b.origb_bal for b in bonds_ex_1_a) + a1_a.origb_bal
    #    ) / a1.origb_bal
    #else:
    g[f'{b}_pct'] = b_a_obj.origb_bal / b_obj.origb_bal

    _pct = g[f'{b}_pct']
    _debug(printer.num(f'{b}_pct', _pct))

    # [S2] Pass the updated XS and PT through the live exchange fractions.
    # No fixed 95/5 percentage and no second addition of CDACash1.
    if b in ['a1','xs','pt']:
        b_a_obj.int_due = b_obj.int_due * _pct

    active = 'a'

    g[f'IntPaid_{active}'] = b_obj.int_paid * _pct
    _debug(p_acct(
        f'IntPaid_{active}', g[f'IntPaid_{active}']
    ))
    
    g[f'CilsPaid_{active}'] = b_obj.cils_paid * _pct
    g[f'CplsPaid_{active}'] = b_obj.cpls_paid * _pct
    g[f'PrinPaid_{active}'] = b_obj.prin_paid * _pct - g[f'CplsPaid_{active}']

    print_lines_a = p_acct(
            [
                (f'CplsPaid_{active}', g[f'CplsPaid_{active}'])
                ,(f'PrinPaid_{active}', g[f'PrinPaid_{active}'])
                ,(f'int_due | {b}', b_obj.int_due)
                ,(f'int_due | {b}_a', b_a_obj.int_due)
                # ,(f'Sfall Check | {b}', bonds[b].periodics[period].TotalShortFalls)
            ]
        ).splitlines()
    for line in print_lines_a:
        _debug(line)

    g[f'Loss_{active}'] = g[b].fresh_cpls * _pct

    g[f'IntPaid_{active}'] = pay_interest_prorata(
        b_a_obj, by='intdue', ida=g[f'IntPaid_{active}']
    )
    _debug(p_acct(f'IntPaid_{active}_paid', b_a_obj.int_paid))

    g[f'CilsPaid_{active}'] = pay_past_interest_prorata(
        b_a_obj, by='cils', ida=g[f'CilsPaid_{active}']
    )
    g[f'PrinPaid_{active}'] = pay_prin_sequentially(
        [b_a_obj], g[f'PrinPaid_{active}']
    )
    g[f'CplsPaid_{active}'] = pay_past_prin_sequentially(
        b_a_obj, g[f'CplsPaid_{active}']
    )
    g[f'Loss_{active}'] = alloc_loss_prorata(
        b_a_obj, g[f'Loss_{active}']
    )
    g[f'SchedPrinAmt{b}'] = b_obj.prin_paid * _pct

bonds['pt_a'].periodics[period].TotalDeferredInt = bonds['pt'].periodics[period].TotalDeferredInt * g['pt_pct']
#bonds['pt1_a'].periodics[period].TotalDeferredInt = bonds['pt1'].periodics[period].TotalDeferredInt * pt1_percent #_added 202405

#SchedPrinAmtpt1 = pt1.prin_paid * pt1_percent # added in 202405

_info(p_acct('SchedPrinAmtpt'))

# pass through the bal adj to pt per the amended doc ww 202402

AddBal_pt_a = g['SchedPrinAmtpt'] - pt_a.prin_paid
#AddBal_pt1_a = SchedPrinAmtpt1 - pt1_a.prin_paid
#fs.output(' '.join(map(str, ('AddBal_pt_a', AddBal_pt_a))))

pt_a.addlb_bal = -AddBal_pt_a
#pt1_a.addlb_bal = -AddBal_pt1_a


#===============================================================================
#                              REPORTING WRAP UP                               
#===============================================================================
printer.header('REPORTING WRAP UP')

# [S2] Use actual cash paid, including Net WAC and carryover, rather
# than accrued interest. Exclude exchange mirrors and XS notional changes.
IntPaid = sum(b.int_paid + b.cils_paid for b in bonds_offer_i)
IntPaid += xs.int_paid + xs.cils_paid + r.int_paid
PrinPaid = sum(b.prin_paid for b in bonds_offer_i) + sa.prin_paid

# * May not need to report sched/unsched breakdown going forward
# #**********************************
# # SCHED PRIN/UNSCHED PRIN BREAKDOWN 
# #**********************************
# If CreditEvent = 0 #Prior to Credit Event
#     SchedPrin_a            = (prin_paid[a1] + prin_paid[a2] + prin_paid[a3]) * SchedPrin1 / (RptPrinRemittanceAmt + RptPrinPaidFromMECF);
#     SchedPrinAmta1         = min(prin_paid[a1], b_bal[a1] / (b_bal[a1] + b_bal[a2] + b_bal[a3]) * SchedPrin_a);
#     SchedPrinAmta2        = min(prin_paid[a2], b_bal[a2] / (b_bal[a1] + b_bal[a2] + b_bal[a3]) * SchedPrin_a);
#     SchedPrinAmta3         = min(prin_paid[a3], SchedPrin_a - SchedPrinAmta1 - SchedPrinAmta2);
#     
#     SchedPrinAmt        = max(0, SchedPrin1 - SchedPrinAmta1 - SchedPrinAmta2 - SchedPrinAmta3);
#     SchedPrinAmtm1        = min(prin_paid[m1], SchedPrinAmt);
#     SchedPrinAmtb1        = min(prin_paid[b1], SchedPrinAmt - SchedPrinAmtm1);
#     SchedPrinAmtb2        = min(prin_paid[b2], SchedPrinAmt - SchedPrinAmtm1 - SchedPrinAmtb1);
#     SchedPrinAmtb3        = min(prin_paid[b3], SchedPrinAmt - SchedPrinAmtm1 - SchedPrinAmtb1 - SchedPrinAmtb2);
# Else 
#     # need to update xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
#     SchedPrin_a            = (prin_paid[a1] + prin_paid[a2]) * SchedPrin1 / (RptPrinRemittanceAmt + RptPrinPaidFromMECF);
#     SchedPrinAmta1         = min(prin_paid[a1], b_bal[a1] / (b_bal[a1] + b_bal[a2]) * SchedPrin_a);
#     SchedPrinAmta2        = min(prin_paid[a2], SchedPrin_a - SchedPrinAmta1);
#     SchedPrinAmta3        = min(prin_paid[a3], SchedPrin1 - SchedPrinAmta1 - SchedPrinAmta2);
# 
#     SchedPrinAmt        = max(0, SchedPrin1 - SchedPrinAmta1 - SchedPrinAmta2 - SchedPrinAmta3);
#     SchedPrinAmtm1        = min(prin_paid[m1], SchedPrinAmt);
#     SchedPrinAmtb1        = min(prin_paid[b1], SchedPrinAmt - SchedPrinAmtm1);
#     SchedPrinAmtb2        = min(prin_paid[b2], SchedPrinAmt - SchedPrinAmtm1 - SchedPrinAmtb1);
#     SchedPrinAmtb3        = min(prin_paid[b3], SchedPrinAmt - SchedPrinAmtm1 - SchedPrinAmtb1 - SchedPrinAmtb2);
# Endif;
# 
# UnschedPrinAmta1    = Prin_paid[a1] - SchedPrinAmta1; 
# UnschedPrinAmta2    = Prin_paid[a2] - SchedPrinAmta2;
# UnschedPrinAmta3    = Prin_paid[a3] - SchedPrinAmta3; 
# UnschedPrinAmtm1    = Prin_paid[m1] - SchedPrinAmtm1;  
# UnschedPrinAmtb1    = Prin_paid[b1] - SchedPrinAmtb1;  
# UnschedPrinAmtb2    = Prin_paid[b2] - SchedPrinAmtb2;   
# UnschedPrinAmtb3    = Prin_paid[b3] - SchedPrinAmtb3;

#===============================================================================
#                              Debugging Section                               
#===============================================================================
printer.header('Debugging Section')
# ### Reporting Output ###

for b in bonds_all_str:
    b_obj = g[b]
    b_obj_a = g[f'{b}_a']
    bp = bonds[b].periodics[period]
    bp_a = bonds[f'{b}_a'].periodics[period]

    bp.IntReducPPIS = round(0, 2)
    bp.ReliefActIntShortfall = round(0, 2)
    bp.AccrualDays = AccrualDays

    #_bonds['a1'].periodics[period].CumYieldMaintPd = round(FixBegDate, 2)
    #_bonds['a1'].periodics[period].BegUnpaidIntBal = round(FixEndDate, 2)
    # Update_Bond_History For_Bond a1        SchedPrin: SchedPrinAmta1;
    # Update_Bond_History For_Bond a1        UnSchedPrin: UnSchedPrinAmta1;
    # _update for Basis Risk

    bp.IntPaid = round(
        round(b_obj.int_paid - g.get(f'NetWACShtflPaid_{b}',0), 2), 2
    ) # _update for Basis Risk reporting
    bp.IntAccrued = round(
        round(b_obj.int_due - g.get(f'currNetWACShtfl_{b}',0), 2), 2
    ) # _update for Basis Risk reporting

    # _ replace BasisRisk with BasisRiskAccrued
    bp.BasisRiskAccrued = round(
        round(g.get(f'currNetWACShtfl_{b}',0), 2), 2
    )

    # _Update_Bond_History For_Bond a1        BasisRiskOut: NetWACShtfl_a1;
    # _Update_Bond_History For_Bond a1        BasisRisk: currNetWACShtfl_a1;
    bp.BasisRiskPaid = round(g.get(f'NetWACShtflPaid_{b}',0), 2)

    # _Update_Bond_History For_Bond a1        BasisRiskOutPaid: NetWACShtflPaid_a1;
    bp.BasisRiskOutAccrued = round(g.get(f'NetWACShtflPaid_{b}',0), 2)
    # _Update_Bond_History For_Bond a1        TotalBasisRiskOut: unpaidNetWACShtfl_a1;

    ### Active/Non-Active ###

    # Update_Bond_History For_Bond a1_a     IntReducPPIS: PPISa1;
    # Update_Bond_History For_Bond a1_a    ReliefActIntShortfall: RelActSfa1;
    bp_a.AccrualDays = AccrualDays
    #_bonds['a1_a'].periodics[period].CumYieldMaintPd = round(FixBegDate, 2)
    #_bonds['a1_a'].periodics[period].BegUnpaidIntBal = round(FixEndDate, 2)
    bp_a.SchedPrin = round(g[f'SchedPrinAmt{b}'], 2)
    # Update_Bond_History For_Bond a1_a        UnSchedPrin: UnSchedPrinAmta1;
    # _update for Basis Risk
    bp_a.IntPaid = round(
        round(b_obj_a.int_paid - g.get(f'NetWACShtflPaid_{b}',0), 2), 2
    ) # _update for Basis Risk reporting
    bp_a.IntAccrued = round(
        round(b_obj_a.int_due - g.get(f'currNetWACShtfl_{b}',0), 2), 2
    ) # _update for Basis Risk reporting

    # _ replace BasisRisk with BasisRiskAccrued
    bp_a.BasisRiskAccrued = round(
        round(g.get(f'currNetWACShtfl_{b}',0), 2), 2
    )
    # fs.output(' '.join(map(str, ('line 1501 int_due[a1_a] ', a1_a.int_due))))
    # _Update_Bond_History For_Bond a1_a        BasisRiskOut: NetWACShtfl_a1;
    # _Update_Bond_History For_Bond a1_a        BasisRisk: currNetWACShtfl_a1;
    bp_a.BasisRiskPaid = round(g.get(f'NetWACShtflPaid_{b}',0), 2)
    # _Update_Bond_History For_Bond a1_a        BasisRiskOutPaid: NetWACShtflPaid_a1;
    bp_a.BasisRiskOutAccrued = round(g.get(f'intNetWACShtfl_{b}',0), 2)
    # _Update_Bond_History For_Bond a1_a        TotalBasisRiskOut: unpaidNetWACShtfl_a1;

bonds['sa_a'].periodics[period].UnSchedPrin = round(sa.prin_paid, 2)

# ## Added because Record Date is not last day of the month ###  GF
if period == 1:
    for b in bonds_all_str: # 07/14/2025
        bonds[b].periodics[period].RecordDate = oadate(45852)
        bonds[f'{b}_a'].periodics[period].RecordDate = oadate(45852)

#_ residual bond accrual reporting
bonds['r'].periodics[period].AccrualDays = 0
bonds['sa'].periodics[period].AccrualDays = 0 #_

#_ for notional bond balance validation issue
gf.AdjustNotionalBalPrinPaid(bonds)

dw = deal.write_specific_data

# Distribution Summary - Dollars
dw('Distribution Summary', 1, period, 'D', 1, 1, 'N')

# Distribution Summary - Factors
dw('Distribution Summary (Factors)', 1, period, 'E', 1, 1, '')

# Interest Distribution Detail
dw('Interest Distribution Detail', 1, period, 'G', 1, 1, '')

# Principal Distribution Detail
dw('Principal Distribution Detail', 5, period, 'H', 1, 1, '')

# Collateral Summary
dw('Collateral Summary', 1, period, 'C', 1, 1, '')

# Delinquency Information
dw('Delinquency Information', 1, period, 'K', 1, 1, '13')

# Delinquency History
dw('Delinquency History', 1, period, '@', 1, 1, '')

# Realized Loss Detail
dw('Realized Loss Detail', 1, period, 'L', 1, 1, '')

# REO Detail
dw('REO Detail', 1, period, 'R', 1, 1, '')

# Voluntary Prepayment Detail
dw('Voluntary Prepayment Detail', 1, period, 'V', 1, 1, '')

# Class Rating Detail
# Write_Deal_Specific_Data("Class Rating Detail", 1, Period, "T", 1, 1, "");

# Standard Prepayment and Default Information
dw('Standard Collateral Prepayment', 1, period, 'U', 1, 1, '')

# Reconciliation Detail
dw('Reconciliation Detail', 1, period, '=', 1, 1, '')

# Distribution Waterfall Detail
# Write_Deal_Specific_Data("Section 4.02 Distributions", 1, Period, "=", 1, 1, "");

# Account Information Detail
dw('Account Information Detail', 0, period, '?', 1, 1, '')

# Mod Detail
dw('Mod Detail', 0, period, '^', 1, 1, '')

# Stop Advance Detail
# Write_Deal_Specific_Data("Stop Advance Detail", 0, Period, "~", 1, 1, "");

# Stratification Detail
# Write_Deal_Specific_data("Ending Scheduled Balance", 1, Period, "*", 1, 1.01, "0000K2000K0100K20");#1st 4 digits = start #; M = Million, K = Thousands, P = Percent, I = Integer
# Write_Deal_Specific_data("Loan Rate", 1, Period, "*", 1, 1.06, "0500P0900P0025P15");#2nd 4 digits = end #; 3rd 4 digits = incremental increase
# last 2 digits = # of rows


#===============================================================================
#                            Reconciliation Detail                             
#===============================================================================
printer.header('Reconciliation Detail')
# If Period = 1
# IntAdj1        = IntAdj1 + MServFee1 + ServFee1;
# IntAdj1        = IntAdj1 + ServFee1;
# MServFee1     = MServFee1 * 2;
# ServFee1     = ServFee1 * 2;
# print "IntAdj1", IntAdj1, "MServFee1", MServFee1, "ServFee1", ServFee1;
# Endif;

#-------------------------------------------------------------------------------
#                               Source of Funds                                
#

# Interest Funds Available
# If Period = 1
dw('Scheduled Interest', deal.collateral_payment.gross_int + ServFee1, period, '=', 1, 1.01, '\#022')
# Endif;

# Write_Deal_Specific_Data("Scheduled Interest", (Gross_Int[Total]), Period, "=", 1, 1.01, "\#022");
dw('Relief Act Shortfall', -RelActSf1, period, '=', 1, 1.03, '\#022')
dw('Losses in Excess of Principal Balance', -RealLossInt1, period, '=', 1, 1.05, '\#022')
dw('Servicer Advances', ServAdv, period, '=', 1, 1.06, '\#022')
# Write_Deal_Specific_Data("Servicing Fee on Stop Advance Loans", (ExessServFee), Period, "=", 1, 1.07, "\#022");
dw('Servicing Fee on Stop Advance Loans', ExessServFee, period, '=', 1, 1.07, '\#022') # ww updated 202408
# Write_Deal_Specific_Data("Compensating Interest", (-CompInt), Period, "=", 1, 1.08, "\#022"); no Compensating Interest fro the deal
dw('Net Prepayment Interest Shortfalls', -NetPPIS1, period, '=', 1, 1.09, '\#022')
dw('Stop Advance Interest', -StopAdvInt1, period, '=', 1, 1.10, '\#022')

# If Period = 1
dw('Other Interest Amounts', (IntAdj1), period, '=', 1, 1.11, '\#022') #_ ww updated 202404
# Endif;

# Write_Deal_Specific_Data("Other Interest Amounts", (IntAdj1), Period, "=", 1, 1.11, "\#022");

# Principal Funds Available
dw('Scheduled Principal', RptSchedPrin1, period, '=', 1, 2.01, '\#022')
dw('Curtailments', CurtPrin1, period, '=', 1, 2.02, '\#022')
dw('Curtailments Adjustments', CurtAdjPrin1, period, '=', 1, 2.025, '\#022')
dw('Prepayments in Full', PrepayPrin1, period, '=', 1, 2.03, '\#022')
dw('Liquidation Principal', LiqPrin1, period, '=', 1, 2.04, '\#022')
dw('Repurchased Principal', RepurchPrin1, period, '=', 1, 2.05, '\#022')
#_dw('Other Principal', AdjPrin1, period, '=', 1, 2.07, '\#022')
dw('Other Principal', -AdjPrin1, period, '=', 1, 2.07, '\#022') #_ ww testing
dw('Principal Losses and Forgiveness', -RealLossPrin1, period, '=', 1, 2.08, '\#022')
dw('Subsequent Recoveries / (Losses)', -TrailingLoss1, period, '=', 1, 2.09, '\#022')
# [S2] Offset the embedded piece in principal sources. Report the full
# receipt once under Other below, including any separately remitted part.
if CDAInPDA1:
    dw('CDA cash transferred out of principal', -CDAInPDA1, period, '=', 1, 2.10, r'\#022')

# Scheduled Fees
dw('Master Servicing Fee', MServFee1, period, '=', 1, 6.01, '\#022')
dw('Servicing Fee', ServFee1, period, '=', 1, 6.02, '\#022')
dw('Indenture Trustee Fee', IndentTrustFee1, period, '=', 1, 6.04, '\#022')
dw('Owner Trustee Fee', OwnTrustFee, period, '=', 1, 6.05, '\#022')
dw('Custodial Fee', CustodialFee1, period, '=', 1, 6.06, '\#022')
dw('File Reviewer Fee', FileReviewerFee, period, '=', 1, 6.07, '\#022')
# dw('Loan Data Agent Fee', LoanDataAgentFee, period, '=', 1, 6.08, '\#022') #_ removed 202407 not in this deal
dw('Servicing Administrator Fee', ServAdminFee, period, '=', 1, 6.08, '\#022') #_ ww added 202407

#-------------------------------------------------------------------------------
#                             Allocation of Funds                              
#
printer.subheader('Allocation of Funds')
# Additional Fees, Expenses, etc.
#_dw('Extraordinary Trust Expenses', ExtTrustExp, period, '=', 1, 7.01, '\#022')
dw('Extraordinary Trust Expenses', ExtTrustExp+MServExp_Input, period, '=', 1, 7.01, '\#022') #_ww updated 202406
# Write_Deal_Specific_Data("Servicer Fees", ServFeePaid, Period, "=", 1, 7.02, "\#022");
dw('Other Expenses', 0, period, '=', 1, 7.03, '\#022')

# Distribution to Certificateholders
dw('Interest Distribution', IntPaid, period, '=', 1, 8.01, '#2000110')
dw('Principal Distribution', PrinPaid, period, '=', 1, 8.02, '#2000110')
dw('Deposit to the Excess Reserve Account', ExcessReserveAcctDeposit, period, '=', 1, 8.03, '#2000110') # ww added 202402


#===============================================================================
#                              Collateral Summary                              
#===============================================================================
printer.header('Collateral Summary')

# Available Principal
dw('Scheduled Principal', RptSchedPrin1, period, 'P', 1, 1.11, '\#022')
dw('Curtailments', CurtPrin1, period, 'P', 1, 1.12, '\#022')
dw('Curtailments Adjustments', CurtAdjPrin1, period, 'P', 1, 1.13, '\#022')
dw('Prepayments in Full', PrepayPrin1, period, 'P', 1, 1.14, '\#022')
dw('Liquidation Principal', LiqPrin1, period, 'P', 1, 1.15, '\#022')
dw('Repurchased Principal', RepurchPrin1, period, 'P', 1, 1.16, '\#022')
# [S2] Consistent cash signs for Other Principal and embedded CDA.
dw('Other Principal', -AdjPrin1, period, 'P', 1, 1.17, r'\#022')
if CDAInPDA1:
    dw('CDA cash transferred out of principal', -CDAInPDA1, period, 'P', 1, 1.18, r'\#022')
dw('Principal Losses and Forgiveness', -RealLossPrin1, period, 'P', 1, 1.19, '\#022')
dw('Subsequent Recoveries / (Losses)', -TrailingLoss1, period, 'P', 1, 1.195, '\#022')
dw('Principal Losses and Forgiveness', RealLossPrin1, period, 'P', 1, 1.21, '\#022')
dw('Losses in Excess of Principal Balance', RealLossInt1, period, 'P', 1, 1.23, '\#022')
dw('Subsequent (Recoveries) / Losses', TrailingLoss1, period, 'P', 1, 1.24, '\#022')
dw('Cumulative Realized Losses', CumRealLoss1, period, 'P', 1, 1.31, '\#022')

# Available Interest
dw('Scheduled Interest', (deal.collateral_payment.gross_int + ServFee1), period, 'I', 1, 1.11, '\#022')
print('line 1872 deal.collateral_payment.gross_int + ServFee1',(deal.collateral_payment.gross_int + ServFee1))
print('line 1872 deal.collateral_payment.gross_int ',deal.collateral_payment.gross_int )
print('line 1872 ServFee1',ServFee1)

dw('Master Servicing Fee', MServFee1, period, 'I', 1, 1.31, '\#022')
# Write_Deal_Specific_Data("Servicing Fee on Stop Advance Loans", (-ExessServFee), Period, "I", 1, 1.32, "\#022");
dw('Servicing Fee on Stop Advance Loans', -ExessServFee, period, 'I', 1, 1.32, '\#022') #_ ww updated 202408
dw('Indenture Trustee Fee', IndentTrustFee1, period, 'I', 1, 1.34, '\#022')
dw('Owner Trustee Fee', OwnTrustFee, period, 'I', 1, 1.35, '\#022')
dw('Custodial Fee', CustodialFee1, period, 'I', 1, 1.36, '\#022')
dw('File Reviewer Fee', FileReviewerFee, period, 'I', 1, 1.365, '\#022')
# dw('Loan Data Agent Fee', LoanDataAgentFee, period, 'I', 1, 1.37, '\#022') #_ removed in 202407, not in this deal
dw('Net Prepayment Interest Shortfall', NetPPIS1, period, 'I', 1, 1.375, '\#022')
dw('Relief Act Shortfall', RelActSf1, period, 'I', 1, 1.38, '\#022')
#_dw('Extraordinary Trust Expenses', ExtTrustExp, period, 'I', 1, 1.39, '\#022')
dw('Extraordinary Trust Expenses', ExtTrustExp+MServExp_Input, period, 'I', 1, 1.39, '\#022')#_ ww updated 202406
dw('Losses in Excess of Principal Balance', RealLossInt1, period, 'I', 1, 1.40, '\#022')
dw('Servicer Advance', -ServAdv, period, 'I', 1, 1.41, '\#022')
dw('Servicing Fee', ServFee1, period, 'I', 1, 1.42, '\#022')
dw('Stop Advance Interest', StopAdvInt1, period, 'I', 1, 1.43, '\#022')
# Write_Deal_Specific_Data("Other Interest Amounts", (-IntAdj1), Period, "I", 1, 1.44, "\#022");
dw('Other Interest Amounts', (-IntAdj1), period, 'I', 1, 1.44, '\#022') #_ ww updated 202404
dw('Servicing Administrator Fee', ServAdminFee, period, 'I', 1, 1.45, '\#022') #_ ww added 202407
dw('Loan Fee', LoanFee, period, 'I', 1, 1.46, '\#022') #_ Jeff added 202510

# Other #
dw('Prepayment Premiums', RptPrepayPen1, period, '=', 1, 3.03, '\#022')
dw('Withdrawal from Excess Reserve Account', ExcessReserveAcctWithdrawal, period, '=', 1, 3.04, '\#022') # ww added 202403
dw('Default Interest', DefaultInt, period, '=', 1, 3.05, '\#022') #_ ww added 202410
# [S2] Offset the reclassification above. The embedded part nets to zero.
if CDACash1:
    dw('CDA cash for Class XS', CDACash1, period, '=', 1, 3.06, r'\#022')


#===============================================================================
#                              Other Information                               
#===============================================================================
printer.header('Other Information')

# Relief Act Shortfalls
dw('Other Information', '', period, 'M', 1, 3.01, 'HD100110')

# amounts made, reimbursed and outstanding
dw('Servicing Advances reimbursed', -AdvCorpCurr1, period, 'M', 1, 3.03, '#2020000') # to the extent Servicers have reported
dw('Escrow Advances reimbursed', -AdvEscrowCurr1, period, 'M', 1, 3.05, '#2020000') # to the extent Servicers have reported
# Write_Deal_Specific_Data("P&I Advances", , Period, "M", 1, 3.05, "#2020000");# to the extent Servicers have reported (loan level??)

# Write_Deal_Specific_Data("xx", 0, Period, "M", 1, 3.06, "#2020000");
dw('Monthly Excess Cashflow', RptMonthlyExcessCF, period, 'M', 1, 3.07, '#2020000')
dw('Class SA Monthly Remittance Amount', sa.prin_paid, period, 'M', 1, 3.08, '#2020000')


dw('Delinquency Trigger Event in effect?', DelinqTriggerEvent, period, 'M', 1, 3.09, 'YN020000')
dw('Cumulative Loss Trigger Event in effect?', CumLossTriggerEvent, period, 'M', 1, 3.10, 'YN020000')
dw('Credit Event in effect?', CreditEvent, period, 'M', 1, 3.11, 'YN020000')

dw('Net WAC Rate', NetWACRate, period, 'M', 1, 3.12, '%6020000')
# Write_Deal_Specific_Data(" ", "", Period, "M", 1, 5.51, "BL210000");

# need to add bond level NetWAC Shtl reporting
# dw('A-1 Net WAC Shortfalls', NetWACShtfl_a1, period, 'M', 1, 3.20, '#2020000')
dw('A-1A Net WAC Shortfalls', NetWACShtfl_a1a, period, 'M', 1, 3.20, '#2020000')
dw('A-1B Net WAC Shortfalls', NetWACShtfl_a1b, period, 'M', 1, 3.21, '#2020000')

dw('A-2 Net WAC Shortfalls', NetWACShtfl_a2, period, 'M', 1, 3.22, '#2020000')
dw('A-3 Net WAC Shortfalls', NetWACShtfl_a3, period, 'M', 1, 3.23, '#2020000')
dw('A-M1 Net WAC Shortfalls', NetWACShtfl_m1, period, 'M', 1, 3.24, '#2020000')
# [S2] Memo only. The following values do not create additional wires.
dw('CDA cash received', CDACash1, period, 'M', 1, 3.30, '#2020000')
dw('CDA included in legacy principal', CDAInPDA1, period, 'M', 1, 3.31, '#2020000')
dw('CDA write-off (noncash)', DefPrinLoss1 or 0, period, 'M', 1, 3.32, '#2020000')
dw('Ordinary PDA', RptPrinRemittanceAmt, period, 'M', 1, 3.33, '#2020000')
dw('Current loss coverage target', CurrentRealizedLoss1, period, 'M', 1, 3.34, '#2020000')
dw('Extra principal paid - current', RptExtraPDAPaid, period, 'M', 1, 3.35, '#2020000')
dw('MECF after current loss coverage', RptMECFAfterCurrent, period, 'M', 1, 3.36, '#2020000')
dw('Prior applied loss paydown', RptPriorPaydown, period, 'M', 1, 3.37, '#2020000')
dw('Prior applied loss reimbursement', RptPriorReimbursement, period, 'M', 1, 3.38, '#2020000')
dw('XS interest paid including CDA', RptXSIntPaid, period, 'M', 1, 3.39, '#2020000')
dw('New applied loss', RptAppliedRealLoss, period, 'M', 1, 3.40, '#2020000')
dw('Note write-up', RptNoteWriteupAmt, period, 'M', 1, 3.41, '#2020000')
dw('Closing applied losses', CumAppliedRealLoss, period, 'M', 1, 3.42, '#2020000')
dw('Closing certificates less pool', RptCertBalanceGap, period, 'M', 1, 3.43, '#2020000')

# Excess Reserv Account Reporting ww added 202402
dw('Excess Reserve Account', '', period, 'M', 1, 5.01, 'HD100110')
dw('Beginning Balance', ExcessReserveAcctBegBal, period, 'M', 1, 5.02, '#2020000')
dw('Withdrawal Amount', -ExcessReserveAcctWithdrawal, period, 'M', 1, 5.03, '#2020000')
dw('Deposit Amount', ExcessReserveAcctDeposit, period, 'M', 1, 5.04, '#2020000')
dw('Ending Balance', ExcessReserveAcctEndBal, period, 'M', 1, 5.05, '#2020000')


#-------------------------------------------------------------------------------
#                             Exchanges reporting                              
#
printer.subheader('Exchanges reporting')

if period ==1:
   exchange_combination = 123
else:
   exchange_combination = 0 #_ ww updated in 202409

if exchange_combination == 0:
    dw('Please note: No exchanges of Initial Exchangeable Certificates or Exchangeable Certificates', '', period, 'M', 1, 10.02, 'HD000110')
    if period == 1:
        dw('have taken place since the Closing Date.', '', period, 'M', 1, 10.025, 'HD100110')
    else:
        dw('have taken place since the preceding Distribution Date.', '', period, 'M', 1, 10.025, 'HD100110')
    
else:
    if period == 1:
        dw('Please note the following exchanges have taken place on or prior to the Closing Date:', '', period, 'M', 1, 10.02, 'HD100110')
    else:
        dw('Please note the following exchanges have taken place since the preceding Distribution Date:', '', period, 'M', 1, 10.02, 'HD100110')
    
    if exchange_combination == 123: # denotes the specific combination describe below (A portion/100%)
        dw('5% of the Initial Exchangeable', '', period, 'M', 1, 10.035, 'HD020000')
        dw('Certificates have been exchanged for Exchangeable Class PT', '', period, 'M', 1, 10.036, 'HD020000')
        dw('74% of the Initial Exchangeable', '', period, 'M', 1, 11.035, 'HD020000')
        dw(
            'Certificates have been exchanged for Exchangeable Class A1', '', period, 'M', 1, 11.036, 'HD020000'
        )
        #dw('95% of the Initial Exchangeable', '', period, 'M', 1, 10.037, 'HD020000')
        #dw('Certificates have been exchanged for Exchangeable Class PT1', '', period, 'M', 1, 10.038, 'HD020000')

        # Write_Deal_Specific_Data("and 100% of Class A-15-B.", "", Period, "M", 1, 10.037, "HD020000");
        # Write_Deal_Specific_Data("57.53% of Class A-18, 57.53% of Class A-19 and 24.12% of Class A-X-2.", "", Period, "M", 1, 10.038, "HD020000");
        # Write_Deal_Specific_Data("21.00% of Class A-26, 21.00% of Class A-27, 27.24% of Class A-X-4 ", "", Period, "M", 1, 10.039, "HD020000");
    

    # If exchange_combination = 345 # denotes the specific combination describe below (A portion/100%)
    # Write_Deal_Specific_Data("An exchange of Combinations 3, 4 and 5: $25,000,000 of Class A-3-A and A-3-X", "", Period, "M", 1, 10.035, "HD020000");
    # Write_Deal_Specific_Data("have been exchanged for $25,000,000 of Class A-3.", "", Period, "M", 1, 10.036, "HD020000");
    # Endif;

gf.rpt_AdjustPaidOffBond(bonds) # ww added 202405

#===============================================================================
#                                PROFILE Coding                                
#===============================================================================
printer.header('PROFILE Coding')

fs.output(' '.join(map(str, ('IntPaid', IntPaid, 'PrinPaid', PrinPaid, 'RptIntRemittanceAmt', RptIntRemittanceAmt, 'RptPrepayPen1', RptPrepayPen1))))
fs.output(' '.join(map(str, ('RptPrinRemittanceAmt', RptPrinRemittanceAmt, 'RptIntRemittanceAmt', RptIntRemittanceAmt))))
fs.output(' '.join(map(str, ('IndentTrustFee1', IndentTrustFee1, 'OwnTrustFee', OwnTrustFee, 'CustodialFee1', CustodialFee1, 'FileReviewerFee', FileReviewerFee))))

DistAmt = IntPaid + PrinPaid + ExcessReserveAcctDeposit # ww updated 202402
# [S2] Include cash only once. Build the source independently from the
# legacy feed plus any separate receipt. Compare with ordinary PDA + CDA.
RptPrincipalSourceDiff = (LegacyPrinCash1 + CDASeparate1
                          - RptPrinRemittanceAmt - CDACash1)
_info(p_acct('RptPrincipalSourceDiff'))
SrvWire = (
    LegacyPrinCash1 + CDASeparate1 + RptIntRemittanceAmt + RptPrepayPen1
    + IndentTrustFee1 + OwnTrustFee + CustodialFee1 + FileReviewerFee
    + ExtTrustExp + sa.prin_paid + ServAdminFee + rptdefaultint
)

_info(p_acct('SrvWire'))

CashIn = SrvWire+ExcessReserveAcctWithdrawal #_ww updated 202403
CashOut = DistAmt + IndentTrustFee1 + OwnTrustFee + CustodialFee1 + FileReviewerFee + ExtTrustExp+ ServAdminFee
CashCheck = CashIn - CashOut
# [S2.2] Compare SrvWire to the actual remittance for this period.
# Internal CashCheck alone cannot detect a missing cash source.
_info('[S2.2] WIRE DefaultInt=%s SA=%s SrvWire=%s CashOut=%s CashCheck=%s' %
      (rptdefaultint, sa.prin_paid, SrvWire, CashOut, CashCheck))
# [S2] Expose sub-dollar differences without changing the existing
# PROFILE posting tolerance. Never adjust XS to force a zero difference.
if abs(CashCheck) >= 0.005 or abs(RptPrincipalSourceDiff) >= 0.005:
    _warn('[S2] Check cash and principal sources: %s / %s' %
          (CashCheck, RptPrincipalSourceDiff))
Cycle = 0

if CashCheck < 1 and CashCheck > -1 and CashIn > 0:
    dw('Wire_Received_1', SrvWire, period, '$', 1, Cycle, 'BL210000')
    dw('Wire_Paid_1', OverPaytoSrv, period, '$', 1, Cycle, 'BL210000') #_ added 202501 for BARC24NQM4 SEND OVERPAYMENT BACK TO THE SERVICER ( MR COOPER)
    dw('Acct_Addition_4', ExcessReserveAcctWithdrawal, period, '$', 1, Cycle, 'BL210000') # withdrawal from ExcessReserveAccount
    dw('Acct_Addition_5', RptNetWACShtflResAcct, period, '$', 1, Cycle, 'BL210000') # withdrawal from NetWacshortfallAccount
    dw('Fee_Trustee_21', IndentTrustFee1, period, '$', 1, Cycle, 'BL210000')
    dw('Fee_Trustee_22', OwnTrustFee, period, '$', 1, Cycle, 'BL210000')
    dw('Misc_Expense_1', FileReviewerFee, period, '$', 1, Cycle, 'BL210000') #_AMOUNTS TO FILE REVIEWER(MISSION GLOBAL)
    dw('Fee_Custody_1', CustodialFee1, period, '$', 1, Cycle, 'BL210000')
    dw('Misc_Expense_3', SurvFee, period, '$', 1, Cycle, 'BL210000') #_AMOUNTS TO RATING AGENCY (FITCH) FOR SURVEILLANCE FEE added in 202501
    dw('Acct_Addition_1', ExcessReserveAcctDeposit, period, '$', 1, Cycle, 'BL210000') # deposit to ExcessReserveAccount ww added 202402
    dw('Acct_Addition_2', RptNetWACShtflResAcct, period, '$', 1, Cycle, 'BL210000') # deposit to NetWacshortfallAccount
    dw('Acct_Addition_3', RptNetWACShtflResAcct, period, '$', 1, Cycle, 'BL210000') # withdrawal from NetWacshortfallAccount to Excess Reserve
    dw('Pmt_P&I_1', DistAmt-RptNetWACShtflResAcct-ExcessReserveAcctWithdrawal- ExcessReserveAcctDeposit, period, '$', 1, Cycle, 'BL210000') #_BARC25NQM1 P&I PMT TO INVESTORS ( FROM PAYMENT ACC)
    dw('Pmt_P&I_2', ExcessReserveAcctWithdrawal, period, '$', 1, Cycle, 'BL210000') #_ BARC25NQM1 P&I PMT TO INVESTORS ( FROM EXCESS RESERVE)
    dw('Pmt_P&I_3', RptNetWACShtflResAcct, period, '$', 1, Cycle, 'BL210000') #_BARC25NQM1 P&I PMT TO INVESTORS ( FROM NET WAC SHORTFALL)
    # dw('Misc_Expense_2', ServAdminFee, period, '$', 1, Cycle, 'BL210000') #_ AMOUNTS TO SERVICING ADMINISTRATOR Added in 202407

    # Write_Deal_Specific_Data("Acct_Addition_3", RptNetWACShtflResAcct, Period, "$", 1, Cycle, "BL210000");

for line in p_acct(
    ['CashIn', 'CashOut', 'CashCheck']
).splitlines():
    _info(line)
