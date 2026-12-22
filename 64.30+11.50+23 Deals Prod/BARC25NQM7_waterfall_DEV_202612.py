# BARC25NQM7 | December 2026 | DEV review copy, not a production release.
# Based on the uploaded waterfall(1).py. Test with the December Proof (1).
# For the reconciled scenario, set December NetPPIS1_Input to ZERO externally.
# The existing sign convention is retained. This file does not change any input.
# DEV-only inputs below come from the December Proof; no ETI payouts are inputs.
# Reconcile the scheduled servicing source before promoting any change.
# Review the USD 1,440 add-on against the actual invoice before reuse.
# Check Sheet1 logs, both Bond History basis fields, the external wire and XS-C.
# Period 12 is the test case. No change to the B-3 support order or PT weights.
from decimal import Decimal as _D, ROUND_HALF_UP as _HALF_UP


def _barc_share(amount, fraction=1):
    # Round once at a reporting/allocation boundary, including 6.45 x 10%.
    return float((_D(str(amount)) * _D(str(fraction))).quantize(
        _D('0.01'), rounding=_HALF_UP
    ))



import gf
import fs

from asap2_obj import logreport, monthly_processing
from asap2_obj import deal, groups, period, bonds, schedules, accounts
# from asap2_obj import pay, alloc_loss_sequentially, alloc_loss_prorata
# from asap2_obj import pay_interest_sequentially, pay_interest_prorata, pay_past_interest_prorata
# from asap2_obj import pay_deferred_int_sequentially, pay_deferred_int_prorata
# from asap2_obj import pay_prin_sequentially, pay_prin_prorata, pay_past_prin_sequentially
from asap2_obj import a1a, a1a_a, a1b, a1b_a
from asap2_obj import a1, a2, a3, m1, b1, b2, b3, xs, sa, pt, r, bx, xs1, xs2, pt1, pt2
from asap2_obj import a1_a, a2_a, a3_a, m1_a, b1_a, b2_a, b3_a, xs_a, sa_a, pt_a, bx_a, xs1_a, xs2_a, pt1_a, pt2_a
from asap2_obj import oadate

#!/usr/bin/env python3.4.1
# -*- coding: utf-8 -*-

"""
Update
----
    2026-02-20 feat(var): uses dict for assigning var, add var.startswith
    2026-02-20 feat(bond): bd.name for str, removed get_var_names()
    2026-02-20 feat(gf): gf.pay_int_and_past_int_seq(xs,MonthlyExcessCF) # curr_int_first
    2026-08-18 update(NetPPIS): added payment_inputs["NetPPIS1_Input"].InputValue
    2026-12-20 fix: SurvFee now paid on Dec
"""

__author__ = "Jeff.Chen"
__date__ = "2025/12/18"
__version__ = "1.0.0-DEV-202612-recon"

import logging

logreport(1)
g = globals()

# def main():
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
logger = gf.Logger(level=logging.DEBUG)

_info = (logger.info if logger else print)
_debug = (logger.debug if logger else print)
_warn = (logger.warning if logger else print)

p_acct = printer.accounting

grp = groups['1'].periodics[period]
sub_pool1 = groups['1'].subpools['1'].periodics[period]

if monthly_processing == 1:
    var_dict_monthly = {
        'WAC1': grp.CurrWac,
        'NetWaPtr1': grp.CurrNetWAC,
        'NextNetWaPtr1': grp.NextNetWAC,
        'MServFee1': grp.CurrMasterServFee,
        'ServFee1': grp.CurrSubServFee,
        'TrustFee1': grp.CurrTrustFee,
        'CustodialFee1': grp.OtherFee2,
        'IntAdj1': grp.OtherInt,
        'StopAdvInt1': grp.StopAdvInt,
        'RelActSf1': grp.ReliefActsFall,
        'NetPPIS1': grp.PPIS,
        'PPIE': grp.PPIE,
        'SchedPrin1': grp.SchPrin,
        'PrepayPrin1': grp.Prepayment,
        'RepurchPrin1': grp.RepurchasePrin,
        'CurtAdjPrin1': grp.CurtailAdj,
        'OtherPrin1': grp.OtherPrin,
        'CurtPrin1': grp.Curtailment,
        'AdjPrin1': grp.AdjPrin,
        'LiqPrin1': grp.LiquidPrin,
        'DelLess1UpbBal1': grp.Sub30DayDelinqBal,
        'Del1UpbBal1': grp.Day30DelinqBal,
        'Del2UpbBal1': grp.Day60DelinqBal,
        'Del3UpbBal1': grp.Day90DelinqBal,
        'Del4UpbBal1': grp.Day120DelinqBal,
        'Del5UpbBal1': grp.Day150DelinqBal,
        'Del6UpbBal1': grp.Plus180DelinqBal,
        'For1UpbBal1': grp.ForeclosureBal,
        'For2UpbBal1': grp.Foreclosure60PlusBal,
        'Reo1UpbBal1': grp.REOBal,
        'Reo2UpbBal1': grp.REO60PlusBal,
        'Bk1UpbBal1': grp.BankruptcyBal,
        'Bk2UpbBal1': grp.Bankruptcy60PlusBal,
        'ModBalance12Month1': grp.ModTrigAmt,
        'RealLossInt1': grp.RealLossInt,
        'RealLossPrin1': grp.RealLossPrin,
        'RealLossTotal1': grp.RealLossTotal,
        'TrailingLoss1': grp.TrailingRealLoss,
        'ModIntLoss1': grp.IntForgiven,
        'NonRecovAdvInt1': grp.NonRecovAdvInt,
        'NonRecovAdvPrin1': grp.NonRecovAdvPrin,
        'PrepayPen1': grp.PrepayPenalty,
        'BegIntBearPrinBal': grp.BegIntBearingBal,
        'EndIntBearPrinBal': grp.EndIntBearingBal,
        'FixBegDate': deal.critical_dates['FixBegDate'],
        'FixEndDate': deal.critical_dates['FixEndDate'],
        'VarBegDate': deal.critical_dates['VarBegDate'],
        'VarEndDate': deal.critical_dates['VarEndDate'],
        'BegDefPrinBal1': grp.TotalDeferredPrinBegBal,
        'EndDefPrinBal1': grp.TotalDeferredPrinEndBal,
        'BegPreCutoffDefAmt1': grp.PreDeferredPrinBegBal + grp.PostDeferredIntBegBal,
        'EndPreCutoffDefAmt1': grp.PreDeferredPrinEndBal + grp.PostDeferredIntEndBal,
        'DeferredPrinAmt1': grp.PreCurrDeferredPrinCash,
        'DefPrinLoss1': grp.PreCurrDeferredPrinLoss,
        'NewDeferredPrin1': grp.PostDeferredPrinBegBal,
        'AdvCorpCurr1': grp.AdvCorpCurr,
        'AdvEscrowCurr1': grp.AdvEscrowCurr,
        'PreExistCorp1': grp.Other31,
        'SecondMonthInt': grp.OtherInt,
        'ExessServFee': grp.ExcessServFee,
        'AggServFee': grp.OtherFee1,
        'PreExistEscrow1': grp.Other32,
        'ServAmt': grp.CollatAdminFee,
        'DefaultInt': grp.ANCI_DEFI,
        'LoanFee': grp.ServFee, # actrual servfee
    }
var_dict_period = {
    'CumAppliedRealLoss': 0 if period == 1 else g.get('CumAppliedRealLoss', 0),
    'unpaidNetWACShtfl_a1': 0 if period == 1 else g.get('unpaidNetWACShtfl_a1', 0),
    'unpaidNetWACShtfl_a2': 0 if period == 1 else g.get('unpaidNetWACShtfl_a2', 0),
    'unpaidNetWACShtfl_a3': 0 if period == 1 else g.get('unpaidNetWACShtfl_a3', 0),
    'unpaidNetWACShtfl_m1': 0 if period == 1 else g.get('unpaidNetWACShtfl_m1', 0),
    'unpaidNetWACShtfl_b1': 0 if period == 1 else g.get('unpaidNetWACShtfl_b1', 0),
    'NetWacShrtFlReserve': 0 if period == 1 else g.get('NetWacShrtFlReserve', 0),
    'priorExcessReserveBal': 0 if period == 1 else g.get('priorExcessReserveBal', 0),
    'TrustFee1': max(grp.CurrTrustFee - 0.05, 0) if period == 1 else grp.CurrTrustFee,
}
for dictionary in [var_dict_monthly, var_dict_period]:
    g.update(dictionary)

for line in p_acct(
    list(var_dict_monthly.keys())+list(var_dict_period.keys())
).splitlines():
    _debug(line)

#===============================================================================
#                             Priority of Payments
#===============================================================================
printer.header('Priority of Payments')

# Init bonds obj
bonds_snr = [a1, a2, a3]
bonds_net = [b2, b3]
bonds_fixed = bonds_snr + [m1] + [b1]
bonds_offer_i = bonds_fixed + bonds_net # Offered bonds
bonds_offer_a = []
for bd in bonds_offer_i:
    bonds_offer_a.append(bonds[bd.name + "_a"])
bonds_ntl = [xs1, xs2]
bonds_all = bonds_offer_i + bonds_ntl + [sa, pt1, pt2]
bonds_ex_1 = bonds_offer_i + [sa, pt1] + bonds_ntl
bonds_ex_1_a = bonds_offer_a + [sa_a, xs1_a, xs2_a, pt1_a]
bonds_ex_2 = bonds_offer_i + [sa, pt2] # + [xs1]

for bonds_ in [var for var in g if (
    var.startswith('bonds_') and isinstance(g[var], list)
    and all(not isinstance(bd, str) for bd in g[var])
)]:
    g[bonds_+'_str'] = [bd.name for bd in g[bonds_]]
    _info(bonds_ + ' = ' + str(g[bonds_+'_str']))

#-------------------------------------------------------------------------------
#                              Beg/Orig Balances
#
printer.subheader('Beg/Orig Balances')

SnrNoteAmt = sum(b.b_bal for b in bonds_snr)
col_pmt = deal.collateral_payment
OrigPrincipalBal = col_pmt.orig_col_bal
BegPrincipalBal = col_pmt.col_bal_prev
EndPrincipalBal = col_pmt.col_bal # NTL bond adjusted by a gf

# delete once collateral team can map this off the DGS file
BegPreCutoffDefAmt1 = max(0, BegPrincipalBal - BegIntBearPrinBal)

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

ServAdv = AdvCorpCurr1 + AdvEscrowCurr1
# PreExistAdv_input=0;

# PreExistAdv_input is manual input
PreExistingServAdv = max(0, -PreExistCorp1-PreExistEscrow1) + PreExistAdv_Input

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
    ,'LoanFee'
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

# DEV: isolate the period-12 pool-level fee calculation from prior periods.
# Keep an independent, validated master servicing adjustment exactly once.
IndentTrustFee1 = max(1500, TrustFee1)
if period == 12:
    # Col Sum, Sched Serv Fee for Net Wac cal (BG). Diagnostic input only.
    # Set to None to retest with grp.CurrSubServFee instead.
    _barc_proof_sched_serv_fee = 9744.81
    _info("DEV pre-normalization | master=%.2f trustee=%.2f scheduled_serv=%.2f" %
          (MServFee1, IndentTrustFee1, ServFee1))
    MServFee1 = max(1500.0, _barc_share(BegPrincipalBal, _D('0.000139') / 12))
    IndentTrustFee1 = max(1500.0, _barc_share(BegPrincipalBal, _D('0.000167') / 12))
    if _barc_proof_sched_serv_fee is not None:
        ServFee1 = _barc_proof_sched_serv_fee
    _info("DEV normalized | master=%.2f trustee=%.2f scheduled_serv=%.2f adj=%.2f" %
          (MServFee1, IndentTrustFee1, ServFee1, mi_MSFee_adj))
MServFee1 = MServFee1 + mi_MSFee_adj
OwnTrustFee = 833.33 # Final PPM p181

_info(p_acct('MServFee1'))

# in-House Legal Services Invoice Approved by Barclays reduced serv wire
MServExp_Input= payment_inputs["MServExp_Input"].InputValue

_info(p_acct('MServExp_Input'))

# Extraordinary Trust Expense
ExtTrustExp = (
    TrustExp_Input + IssuerExp_Input + OwnTrustExp_Input
    + CustodialExp_Input + ServExp_Input + legal_exp
) # more needs to be included

# DQ60+
Delinq60Bal = Del2UpbBal1 + Del3UpbBal1 + Del4UpbBal1 + Del5UpbBal1 + Del6UpbBal1 + Bk2UpbBal1 + For2UpbBal1 + Reo2UpbBal1
# File Reviewer Fee
# FileReviewerFee = 575; # or based on review trigger notice per review agreement??

FileReviewerFee = 0
# File Reviewer Fee Rate
# FileReviewerFeeRate = FileReviewerFee * 12 / BegIntBearPrinBal;
# Net Servicing Fee??

# LoanDataAgentFee #_ not in BARC24NQM3
# LoanDataAgentFee = round( 0.005 * BegPrincipalBal/1200,2)

# CompInt = max(-ServFee1 + NetPPIS1,0);
# AggServFee1 = max(ServFee1 - CompInt,0);

# Signed manual amount: a negative input REDUCES cash. Do not override it here.
_barc_ppis_raw = NetPPIS1
_barc_ppis_input = payment_inputs["NetPPIS1_Input"].InputValue
NetPPIS1 = _barc_ppis_raw - PPIE - _barc_ppis_input
_info("PPIS | raw=%.2f PPIE=%.2f signed_input=%.2f net_deduction=%.2f" %
      (_barc_ppis_raw, PPIE, _barc_ppis_input, NetPPIS1))

_info(p_acct('CustodialFee1'))

# Custody Fee
CustodialFee1 = round(0.005 * BegPrincipalBal / 1200, 2)
_info(p_acct('CustodialFee1'))

# Aggregate Serv Fee
# AggServFee = Round(0.25 * BegIntBearPrinBal / 1200, 2);

# Servicing Administrator Fee
ServAdminFee = round(0.01 * BegPrincipalBal / 1200, 2)

# Fee added following receipt of written notice from the Controlling Holder

OverPaytoSrv = 0
# Surveillance Fee that should be paid yearly in DEC
# PPM [.208]
# The December 2026 scenario retains the user-specified extra amount.
# No automatic repetition of the unconfirmed increment in a later year.
_barc_surv_extra = 1440.00 if period == 12 else 0.0
SurvFee = (32000.00 if period >= 12 and period % 12 == 0 else 0.0) + _barc_surv_extra
_info(p_acct('SurvFee'))

# ###############################
# Class AIOS Distribution Amount
# ###############################

# ExcessServStrip = AggServFee - ServFee1;
# RptNetExcessServStrip = ExcessServStrip;
# bondcpn[aios] = ExcessServStrip * 1200 / b_bal[aios];
# int_due[aios] = ExcessServStrip;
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
    ,'SurvFee'
]
print_lines_a = p_acct(fees_buckets).splitlines()
for line in print_lines_a:
    _info(line)


#-------------------------------------------------------------------------------
#                                 NetWAC Rate

printer.subheader('NetWAC Rate')
# Mortgage Note Interest Rate
GrossInt = WAC1 * BegPrincipalBal / 1200
# MortgageInt = GrossInt - RelActSf1;

NetInt = (
    GrossInt - MServFee1 - ServFee1 - ExtTrustExp - IndentTrustFee1
    - CustodialFee1 - OwnTrustFee - FileReviewerFee
    - MServExp_Input - ServAdminFee
    - SurvFee
)
NetWACRate = 1200 * NetInt / BegPrincipalBal
_info("Net WAC | NetInt=%.6f Rate=%.10f%%" % (NetInt, NetWACRate))

for line in printer.num(['WAC1','NetWACRate']).splitlines():
    _info(line)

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
print_linea = p_acct(rate_buckets).splitlines()
for line in print_linea:
    _info(line)


#-------------------------------------------------------------------------------
#                               Interest Buckets
#
printer.subheader('Interest Buckets')

IntRemitBeforeSurv = (
    deal.collateral_payment.gross_int - MServFee1 - NetPPIS1 - LoanFee
    - IndentTrustFee1 - CustodialFee1 - OwnTrustFee - FileReviewerFee
    - ExtTrustExp - StopAdvInt1 + IntAdj1 + ServAdv - PreExistingServAdv
    - MServExp_Input - ServAdminFee + ExessServFee
) # ww added ExessServFee 202408

SurvFeeFromInt = min(SurvFee, max(0, IntRemitBeforeSurv))

IntRemitAmt = IntRemitBeforeSurv - SurvFeeFromInt

RptIntRemittanceAmt = IntRemitAmt

# barc_sa_adj = 0 if period == 1 else 0
# IntRemitAmt += barc_sa_adj

rate_buckets = [
    ('SchIntGross', deal.collateral_payment.gross_int) # with Loan Fee
    ,'MServFee1'
    ,'NetPPIS1'
    ,'LoanFee'
    ,'AggServFee'
    ,'IndentTrustFee1'
    ,'CustodialFee1'
    ,'OwnTrustFee'
    ,'FileReviewerFee'
    ,'ExtTrustExp'
    ,'StopAdvInt1'
    ,'IntAdj1'
    ,'ServAdv'
    ,'PreExistingServAdv'
    ,'MServExp_Input'
    ,'ServAdminFee'
    ,'ExessServFee'
    ,'IntRemitAmt'
]
print_lines_a = p_acct(rate_buckets).splitlines()
for line in print_lines_a:
    _info(line)


#-------------------------------------------------------------------------------
#                              Principal Buckets
#
printer.subheader('Principal Buckets')

# Principal Remit Amount
PrinRemitAmtBeforeSurv = (
    SchedPrin1 + PrepayPrin1 + CurtPrin1 + CurtAdjPrin1 - TrailingLoss1
    + LiqPrin1  + RepurchPrin1 - NonRecovAdvPrin1 - RealLossPrin1 - AdjPrin1
)

SurvFeeFromPrin = min(
    max(SurvFee - SurvFeeFromInt, 0), max(0, PrinRemitAmtBeforeSurv)
)

PrinRemitAmt = PrinRemitAmtBeforeSurv - SurvFeeFromPrin

RptPrinRemittanceAmt = PrinRemitAmt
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
    ,'PrinRemitAmt'
]
print_lines_a = p_acct(prin_buckets).splitlines()
for line in print_lines_a:
    _info(line)


#-------------------------------------------------------------------------------
#                              Pass Through Rates
#
printer.subheader('Pass Through Rates')

a1_rate = 5.0530
a2_rate = 5.2550
a3_rate = 5.3550
m1_rate = 5.8970
b1_rate = 6.9770

if period > 48:
    a1_rate += 1
    a2_rate += 1
    a3_rate += 1

a1.bondcpn = min(a1_rate, NetWACRate)
a2.bondcpn = min(a2_rate, NetWACRate)
a3.bondcpn = min(a3_rate, NetWACRate)
m1.bondcpn = min(m1_rate, NetWACRate)
b1.bondcpn = min(b1_rate, NetWACRate)
b2.bondcpn = NetWACRate
b3.bondcpn = NetWACRate

for b in bonds_offer_i_str:
    bond_obj = g[b]
    bond_obj_a = g[b+'_a']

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

for b in bonds_fixed_str:
    # bp = bonds[b+'_a'].periodics[period] # for obj not for str
    # setattr(bp, 'BaseRate', g[f'{b}_rate'])
    bonds[b+'_a'].periodics[period].BaseRate = g[f'{b}_rate']

for b in bonds_net_str:
    bonds[b+'_a'].periodics[period].BaseRate = NetWACRate


#-------------------------------------------------------------------------------
#                              Net WAC Shortfall
#
printer.subheader('Net WAC Shortfall')

# current period Net WAC Shortfall
# Keep coupon accrual independent of later reserve draws or unpaid shortfalls.
_barc_regular_due = {key: g[key].int_due for key in bonds_fixed_str}
_barc_active_due = {key: g[key+'_a'].int_due for key in bonds_fixed_str}
for b in bonds_fixed_str:
    b_obj = g[b]
    g['currNetWACShtfl_'+b] = round(max(
        0, g[f'{b}_rate'] - b_obj.bondcpn
    ) * b_obj.b_bal * AccrualDays / 36000, 2)

    # interest accrued on unpaid Net WAC Shortfall
    g['intNetWACShtfl'+b] = round(
        g['unpaidNetWACShtfl_'+b] * g[f'{b}_rate'] * AccrualDays / 36000, 2
    )

    g['unpaidNetWACShtfl_'+b] += g['intNetWACShtfl'+b]

    g['NetWACShtfl_'+b] = g['currNetWACShtfl_'+b] + g['unpaidNetWACShtfl_'+b]

NetWACShtfl_a = sum(g['NetWACShtfl_'+b] for b in bonds_snr_str)

# total interest payable
for b in bonds_fixed_str:
    g['TotIntPay_'+b] = g[b].int_due + g['NetWACShtfl_'+b]

for b in bonds_net_str:
    g['TotIntPay_'+b] = g[b].int_due


#-------------------------------------------------------------------------------
#                    Class XS1 XS2 Interest Payment Amount
#
printer.subheader('Class XS1 XS2 Interest Payment Amount')

# Class XS Accrual Rate
int_due_total = sum(b.int_due for b in bonds_offer_i)
int_due_total_a = sum(b.int_due for b in bonds_offer_a)
xs_b_bal_total = xs1.b_bal + xs2.b_bal
xs_b_bal_total_a = xs1_a.b_bal + xs2_a.b_bal

ClassXSAccrualRate = max(
    0, BegPrincipalBal * NetWACRate * AccrualDays / 36000 - int_due_total
) / BegPrincipalBal * 36000 / AccrualDays

for line in printer.num([
    'BegPrincipalBal', 'NetWACRate', 'ClassXSAccrualRate'
    ]).splitlines():
    _info(line)

ClassXSIntPmtAmt = xs_b_bal_total * ClassXSAccrualRate * AccrualDays / 36000
ClassXSIntPmtAmt += PrepayPen1 # classxsintpmtamt includes PrepayPen1

xs1.bondcpn = xs2.bondcpn = ClassXSAccrualRate

# Class XS1 and XS2 Payment amount
ClassXS1IntPmtAmt = xs1.b_bal / xs_b_bal_total * ClassXSIntPmtAmt
ClassXS2IntPmtAmt = xs2.b_bal / xs_b_bal_total * ClassXSIntPmtAmt

# Class XS1_a and xs2_a Accrual Rate
ClassXSaAccrualRate = ClassXSAccrualRate # max(
#    0, BegPrincipalBal * NetWACRate * AccrualDays / 36000 - int_due_total_a
#) / BegPrincipalBal * 36000 / AccrualDays

ClassXS1aIntPmtAmt = xs1_a.b_bal * ClassXSaAccrualRate * AccrualDays / 36000
ClassXS2aIntPmtAmt = xs2_a.b_bal * ClassXSaAccrualRate * AccrualDays / 36000

# This somehow not writing into it
# xs_a.bondcpn = ClassXSaAccrualRate
# This will work
bonds['xs1'].periodics[period].BaseRate = xs1_a.bondcpn = bonds[
    'xs1_a'
].periodics[period].BaseRate = xs1.bondcpn

bonds['xs2'].periodics[period].BaseRate = xs2_a.bondcpn = bonds[
    'xs2_a'
].periodics[period].BaseRate = xs2.bondcpn

for b in bonds:
    _info("int. due | " + p_acct(b.name, b.int_due))

# for base/uncapped rate reporting
# bonds['xs_a'].periodics[period].BaseRate = xs_a.bondcpn

for var_p in [var for var in g if var.startswith('ClassXS')]:
    _info(p_acct(var_p))

_debug(printer.num('xs1 Rate', xs1.bondcpn))
_debug(printer.num('xs1 Rate', bonds['xs1'].periodics[period].BaseRate))
_debug(printer.num('xs1_a Rate', xs1_a.bondcpn))
_debug(printer.num('xs1_a Rate', bonds['xs1_a'].periodics[period].BaseRate))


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
# 15.00% (1-24) # 15.00% (25-36)
# 20.00% 37-60) # 25.00% (>= 61)

# -------------------------------------------
if period >= 61:
    DelinqPctThreshold = 0.25
elif period >= 37:
    DelinqPctThreshold = 0.20
elif period >= 25:
    DelinqPctThreshold = 0.15
else:
    DelinqPctThreshold = 0.10

dq60plus = g.get('dq60plus', [0] * 7)

if monthly_processing == 1:
    Count = 6
    total_dq60plus = 0

    while Count > 1:
        dq60plus[Count] = dq60plus[Count - 1]
        total_dq60plus += dq60plus[Count]
        Count -= 1

    dq60plus[1] = (
        Del2UpbBal1 + Del3UpbBal1 + Del4UpbBal1 + Del5UpbBal1 + Del6UpbBal1
        + Bk2UpbBal1 + For2UpbBal1 + Reo2UpbBal1 + ModBalance12Month1
    ) / EndPrincipalBal

    total_dq60plus += dq60plus[1]
    SixMoRolDelAvg = total_dq60plus / min(period, 6)
else:
    SixMoRolDelAvg = 0

DelinqTriggerEvent = SixMoRolDelAvg > DelinqPctThreshold # Trigger Event

for line in printer.num(
    ['total_dq60plus', 'SixMoRolDelAvg', 'ModBalance12Month1']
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

CumRealLoss1 = 0 if period == 1 else g.get('CumRealLoss1', 0)

CumRealLoss1 += RealLossTotal1 + TrailingLoss1

# Trigger Event
CumLossTriggerEvent = CumRealLoss1 / OrigPrincipalBal > LossPctThreshold

#-------------------------------------------------------------------------------
#                                 Credit Event
#
CreditEvent = CumLossTriggerEvent or DelinqTriggerEvent or SnrNoteAmt == 0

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
    IntRemitAmt = gf.pay_int_and_past_int_seq(b, IntRemitAmt)

print(a1.int_due)
# (viii) Excess Cashflow
MonthlyExcessCF = max(IntRemitAmt, 0)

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

PrinRemitAmt = gf.pay_int_and_past_int_seq([a1, a2], PrinRemitAmt) # (A)(B)

if not CreditEvent: # Credit Event not in effect (i)
    PrinRemitAmt = gf.pay_int_and_past_int_seq(a3, PrinRemitAmt) # (B)

    PrinRemitAmt = gf.pay_principal_prorata(bonds_snr, PrinRemitAmt) # (C)

    # (D) - (E)
    PrinRemitAmt = gf.pay_int_and_past_int_seq(m1, PrinRemitAmt)
    PrinRemitAmt = gf.pay_principal_seq([m1], PrinRemitAmt)

    # (F) - (G) - (H) - (I)
    # (J) - (K)
    # pay Class B-3 first, will calculate  Remaining Net Wac Shortfall amount
    # after priority payment per 3.03(d)(iii) from Monthly
    # Excess Cashflow, then adjust Class B-3 payment per3.03(c)(i)(J) section
    for b in bonds_net:
        PrinRemitAmt = gf.pay_int_and_past_int_seq(b, PrinRemitAmt)
        PrinRemitAmt = gf.pay_principal_seq([b], PrinRemitAmt)

else: # Credit Event is in effect (ii)
    PrinRemitAmt = gf.pay_principal_seq([a1, a2], PrinRemitAmt) # (C)(D)
    PrinRemitAmt = gf.pay_int_and_past_int_seq(a3, PrinRemitAmt) # (E)
    PrinRemitAmt = gf.pay_principal([a3], PrinRemitAmt) # (F)

    PrinRemitAmt = gf.pay_int_and_past_int_seq(m1, PrinRemitAmt) # (G)
    PrinRemitAmt = gf.pay_principal([m1], PrinRemitAmt) # (H)

    # (I)-(J)-(K)-(L) (M)-(N)
    # (pay Class B-3 first, will calculate  Remaining Net Wac Shortfall amount  after priority payment per 3.03(d)(iii) from Monthly
    # Excess Cashflow, then adjust Class B-3 payment per 3.03(c)(ii)(J)
    for b in bonds_net:
        PrinRemitAmt = gf.pay_int_and_past_int_seq(b, PrinRemitAmt)
        PrinRemitAmt = gf.pay_principal([b], PrinRemitAmt)

# 3.03 (i) (c) (L) / 3.03(c) (ii) (O)  calculate the excess cash flow
MonthlyExcessCF += PrinRemitAmt # RptMonthlyExcessCF = MonthlyExcessCF

# for reporting
'''
RptSrIntPaidFromPDA = sum(b.int_paid for b in bonds_snr)-RptSrIntPaidFromIDA
RptM1IntPaidFromPDA = m1.int_paid - RptM1IntPaidFromIDA
RptB1IntPaidFromPDA = b1.int_paid - RptB1IntPaidFromIDA
RptB2IntPaidFromPDA = b2.int_paid - RptB2IntPaidFromIDA
RptB3IntPaidFromPDA = b3.int_paid - RptB3IntPaidFromIDA
'''
RptSrPrinPaidFromPDA = sum(b.prin_paid for b in bonds_snr)
RptM1PrinPaidFromPDA = m1.prin_paid
RptB1PrinPaidFromPDA = b1.prin_paid
RptB2PrinPaidFromPDA = b2.prin_paid
RptB3PrinPaidFromPDA = b3.prin_paid


#-------------------------------------------------------------------------------
#                    (d) Payment of Monthly Excess Cashflow
#
printer.subheader('(d) Payment of Monthly Excess Cashflow')
# part of class XS payment, but not part of int remit or monthly excess CF?
# MonthlyExcessCF += PrepayPen1

# _DefaultInt is part of Monthly Excess CF ww 202410
MonthlyExcessCF += DefaultInt
RptMonthlyExcessCF = MonthlyExcessCF

ExcessReserveAcctBegBal = priorExcessReserveBal

# any amt in the Account will be withdrawn as part of Excess Cashflow every month.
ExcessReserveAcctWithdrawal = priorExcessReserveBal
MonthlyExcessCF += ExcessReserveAcctWithdrawal

# (i) first - paydown for Realized Loss (Loan Level)
#_extraPDA = min(RealLossPrin1, MonthlyExcessCF)
#_ ww added trailingloss1 202410
extraPDA = min(RealLossPrin1 + TrailingLoss1, MonthlyExcessCF)

_info(p_acct('extraPDA'))

extraPDA, MonthlyExcessCF = gf.pay_principal_seq(
    bonds_offer_i, MonthlyExcessCF, extraPDA
)

# (ii) (A) second - paydown for Cumulative Applied Realized Loss Amounts
CumAppliedRealLoss, MonthlyExcessCF = gf.pay_principal_seq(
    bonds_offer_i, MonthlyExcessCF, CumAppliedRealLoss
)

# (ii) (B) reimburse for prior Applied Realized Loss Amounts
MonthlyExcessCF = gf.pay_past_principal_seq(bonds_offer_i, MonthlyExcessCF)

# (iii) Net WAC Shortfall Reserve Account
# PPM third priority includes B1. NetWACShtfl_a stays senior-only for B3 support.
NetWACShtfl = _barc_share(sum(g['NetWACShtfl_'+key] for key in bonds_fixed_str))
RptNetWACShtflResAcct = 0.0
_barc_pre_reserve = {key: g[key].int_paid for key in bonds_fixed_str}
for b in bonds_fixed_str:
    g['NetWACShtflPaid_'+b] = 0.0
    g['NetWACShtflPaidbyB3_'+b] = 0.0
_info("Reserve | due=%.2f B1_due=%.2f MECF_before=%.2f" %
      (NetWACShtfl, g['NetWACShtfl_b1'], MonthlyExcessCF))

if NetWACShtfl > 0:
    # Fund the remaining requirement from MECF exactly once. This branch does
    # not rely on an implicit global pay() being supplied by the script host.
    _barc_funding = min(max(0.0, MonthlyExcessCF), max(0.0, NetWACShtfl - NetWacShrtFlReserve))
    MonthlyExcessCF -= _barc_funding
    NetWacShrtFlReserve += _barc_funding

    RptNetWACShtflResAcct = NetWacShrtFlReserve # for account reporting for later remaining calculation
    for b in bonds_fixed_str:
        g['unpaidInt_Due_'+b] = g[b].fresh_cils
        g[b].int_due += g['NetWACShtfl_'+b]

    NetWacShrtFlReserve = gf.pay_int_seq(bonds_fixed, NetWacShrtFlReserve)

    for b in bonds_fixed_str:
        b_obj = g[b]
        # Read incremental cash, not a potentially stale last_int_paid.
        g['NetWACShtflPaid_'+b] = _barc_share(max(
            0.0, b_obj.int_paid - _barc_pre_reserve[b]
        ))
        g['unpaidNetWACShtfl_'+b] = _barc_share(max(
            0.0, g['NetWACShtfl_'+b] - g['NetWACShtflPaid_'+b]
        ))

        # adjust Int_Due to prevent cils due to unpaid NetWACShftl
        b_obj.int_due -= g['unpaidNetWACShtfl_'+b]

# Adj payment to class B-3 per Sec 3.03(b)(vii),3.03(c)(i)(J),and(ii)(M)
# - Use Int&Cils paid to B3 to cover Cap Carryover of a1,a2,a3,m1
# if any remaining unpaid after Sect(d)(iii) above

# Calculate remaining Net WAC shortfall unpaid
NetWACShtflRemaining = max(NetWACShtfl_a - RptNetWACShtflResAcct, 0)

B3IntAndCilsPaid = b3.int_paid + b3.cils_paid # paid in 3.03(b)(c)

if period > 48 and NetWACShtflRemaining > 0 and B3IntAndCilsPaid > 0:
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
        ['NetWACShtfl_a1', 'NetWACShtfl_a2', 'NetWACShtfl_a3']
    ).splitlines():
        _info(line)

    for b in bonds_fixed_str:
        b_obj = g[b]
        g['NetWACShtfl_'+b] -= g['NetWACShtflPaid_'+b]

        b_obj.int_due += g['NetWACShtfl_'+b]
        g['unpaidInt_Due_'+b] = b_obj.fresh_cils

    for line in p_acct(
        ['NetWACShtfl_a1', 'NetWACShtfl_a2', 'NetWACShtfl_a3']
    ).splitlines():
        _info(line)

    NetWACShtflResAcctfromB3 = gf.pay_int_seq(bonds_fixed, NetWACShtflResAcctfromB3)

    for b in bonds_fixed_str:
        b_obj = g[b]
        g['NetWACShtflPaidbyB3_'+b] = b_obj.last_int_paid

        g['unpaidNetWACShtfl_'+b] = max(
            0, g['TotIntPay_'+b] - b_obj.int_paid - g['unpaidInt_Due_'+b]
        )

        # adjust Int_Due to prevent cils due to unpaid NetWACShftl
        b_obj.int_due -= g['unpaidNetWACShtfl_'+b]

    # reduce class B3 Int_Due, Interest Remittance Amount that
    # would otherwise be used to pay the Interest Payment Amount or any Interest

    # Shortfall to the Class B-3 that is deposited into Net Wac Shortfall
    # reserve account and paid to Class A (per payment priority Sec 3.03)
    # should NOT be counted as part of interest shortfall for class B-3 and
    # will NOT be reimbursed to Class B-3.

    NetWacShtflPaidbyB3_int = -1 * min(sum(
        g['NetWACShtflPaidbyB3_'+b] for b in bonds_fixed_str
    ), B3IntPaid)

    NetWacShtflPaidbyB3_cils = -1 * (sum(
        g['NetWACShtflPaidbyB3_'+b] for b in bonds_fixed_str
    ) + NetWacShtflPaidbyB3_int)

    # decrease class B3 int paid in 3.03(b)(c) above by a negative amount
    NetWacShtflPaidbyB3_int = gf.pay_int(b3, NetWacShtflPaidbyB3_int)
    NetWacShtflPaidbyB3_cils = gf.pay_past_int(b3, NetWacShtflPaidbyB3_cils)
    # or adjust int paid to B-3 ?
    # int_paid[b3] = int_paid[b3]+NetWacShtflPaidbyB3_int
    # Cils_Outstanding[b3] = Cils_Outstanding[b3] - NetWacShtflPaidbyB3_cils

    b3.int_due += NetWacShtflPaidbyB3_int
    # Cils_Outstanding[b3] += NetWacShtfPaidbyB3_cils; # not needed since cils is a dynamaic value

#-------------------------------------------------------------------------------
#                (iv) Class XS1 and XS2 Interest Payment Amount
#
printer.subheader('(iv) Class XS1 and XS2 Interest Payment Amount')
# MECF_nopay = RptMonthlyExcessCF - MonthlyExcessCF
# xs.int_due = max(0, ClassXSIntPmtAmt - MECF_nopay)

# Limit the XS entitlement. MECF was already funded above, do not debit it again.
_barc_reserve_paid = sum(g['NetWACShtflPaid_'+key] for key in bonds_fixed_str)
ClassXSIntPmtAmt = max(ClassXSIntPmtAmt - _barc_reserve_paid, 0)
_info("Reserve | paid=%.2f B1_paid=%.2f MECF_after=%.2f XS_premium=%.2f" %
      (_barc_reserve_paid, g['NetWACShtflPaid_b1'], MonthlyExcessCF, PrepayPen1))

# Class XS1 and XS2 Payment amount
ClassXS1IntPmtAmt = xs1.b_bal / xs_b_bal_total * ClassXSIntPmtAmt
ClassXS2IntPmtAmt = xs2.b_bal / xs_b_bal_total * ClassXSIntPmtAmt
xs1.int_due = max(0, ClassXS1IntPmtAmt)
xs2.int_due = max(0, ClassXS2IntPmtAmt)

_info(p_acct('ClassXSIntPmtAmt'))
_info("int. due | " + p_acct('xs1', xs1.int_due))
_info("int. due | " + p_acct('xs2', xs2.int_due))
_info("cils due | " + p_acct('xs1', xs1.cils_due))
_info("cils due | " + p_acct('xs2', xs2.cils_due))

# PrepayPen1 is part of class XS payment amount
# PrepayPen1 will be part of class XS payment, but not part of int remit or monthly excess CF
MonthlyExcessCF += PrepayPen1

MonthlyExcessCF = gf.pay_int_and_past_int_prorata([xs1,xs2],MonthlyExcessCF, by_curr='intdue', by_past='cils')
_info("XS paid | XS1-C=%.2f XS2-C=%.2f" %
      (xs1.int_paid + xs1.cils_paid, xs2.int_paid + xs2.cils_paid))
# MonthlyExcessCF = gf.pay_int_prorata([xs1,xs2], MonthlyExcessCF, by ='intdue')
# MonthlyExcessCF = pay_deferred_int_prorata([xs1,xs2],by='cils',ida= MonthlyExcessCF)

RptPrepayPen1 = PrepayPen1
rptdefaultint = DefaultInt

_info("int. due | " + p_acct('xs1', xs1.int_due))
_info("int. due | " + p_acct('xs2', xs2.int_due))

# (v) fifth, to the transaction parties, on a pro rata basis, any fees, expenses or indemnification amounts
# not previously paid due to application of the Annual Cap;

# 3.03(d)(vi) Remaining to Excess Reserve Account
ExcessReserveAcctDeposit = MonthlyExcessCF
MonthlyExcessCF -= ExcessReserveAcctDeposit

# Excess Reserve Balance Activity
ExcessReserveAcctEndBal = (
    ExcessReserveAcctBegBal - ExcessReserveAcctWithdrawal + ExcessReserveAcctDeposit
)

priorExcessReserveBal = ExcessReserveAcctEndBal

# to Class R
r.int_due = MonthlyExcessCF
MonthlyExcessCF = gf.pay_int(r, MonthlyExcessCF)

# for reporting
RptSrPrinPaidFromMECF = sum(b.prin_paid for b in bonds_snr) - RptSrPrinPaidFromPDA
RptM1PrinPaidFromMECF = m1.prin_paid - RptM1PrinPaidFromPDA
RptB1PrinPaidFromMECF = b1.prin_paid - RptB1PrinPaidFromPDA
RptB2PrinPaidFromMECF = b2.prin_paid - RptB2PrinPaidFromPDA
RptB3PrinPaidFromMECF = b3.prin_paid - RptB3PrinPaidFromPDA

RptPrinPaidFromMECF = (
    RptSrPrinPaidFromMECF +
    RptM1PrinPaidFromMECF +
    RptB1PrinPaidFromMECF +
    RptB2PrinPaidFromMECF +
    RptB3PrinPaidFromMECF
)

#-------------------------------------------------------------------------------
#                          3.03 (k) class SA payment
#
printer.subheader('3.03 (k) class SA payment')

# Class SA Monthly Remittance Amount
ClassSAMonthlyRemitAmt = PreExistingServAdv # Pre-Existing Servicing Advances
ClassSAMonthlyRemitAmt = gf.pay_principal([sa], ClassSAMonthlyRemitAmt)


#===============================================================================
#       Allocation of Losses, Subsequent Recoveries, etc Indenture 3.21
#===============================================================================
printer.header(
    'Allocation of Losses, Subsequent Recoveries, etc Indenture 3.21'
)
# (a) Applied Realized Losses
AppliedRealLoss = max(
    0, sum(b.currb_bal for b in bonds_offer_i) - EndPrincipalBal
)
CumAppliedRealLoss += AppliedRealLoss
RptAppliedRealLoss = AppliedRealLoss
AppliedRealLoss = gf.alloc_losses_seq(
    [b3, b2, b1, m1, a3, a2, a1], AppliedRealLoss
)

# (b) Note Write-up Amounts and Subsequent Recoveries
CertEndBal = sum(b.currb_bal for b in bonds_offer_i)
CumAppliedRealLoss = sum(b.cpls_outstanding for b in bonds_offer_i)

# NoteWriteupAmt = -Min(CumAppliedRealLoss, Max(0, (EndPrincipalBal - DeferredPrinAmt1) - CertEndBal));
NoteWriteupAmt = min(CumAppliedRealLoss, max(0, EndPrincipalBal - CertEndBal))
RptNoteWriteupAmt = curr_writeup_amt = NoteWriteupAmt

for b in bonds_offer_i_str:
    b_obj = g[b]
    g['NoteWriteupAmt_'+b] = -min(b_obj.cpls_outstanding, curr_writeup_amt)
    curr_writeup_amt += g['NoteWriteupAmt_'+b]

# likely wrong - need to update to limit writeup by cpls_outstanding
for b in bonds_offer_i_str:
    g['NoteWriteupAmt_'+b] = gf.alloc_losses_seq(g[b], g['NoteWriteupAmt_'+b])

_info(p_acct(
    'EndPrincipalBal - CertEndBal', EndPrincipalBal - CertEndBal
))
_info(p_acct('EndPrincipalBal'))


#===============================================================================
#                             Set notional balance
#===============================================================================
printer.header('Set notional balance')

# *********************
xs_prin = max(0, xs_b_bal_total - EndPrincipalBal)
_debug(p_acct('xs_b_bal_total'))
_debug(p_acct('xs_prin'))

xs1_prin = gf.pay_principal([xs1], xs_prin * xs1.b_bal/xs_b_bal_total)
xs2_prin = gf.pay_principal([xs2], xs_prin * xs2.b_bal/xs_b_bal_total)

_debug(p_acct('xs1 prin paid', xs1.prin_paid))
_debug(p_acct('xs2 prin paid', xs2.prin_paid))

#===============================================================================
#                          Exchangeable Combinations
#===============================================================================
printer.header('Exchangeable Combinations')

#-------------------------------------------------------------------------------
#              Ex_combo 1: Bonds, SA, XS1, XS2 exchanged for PT1
#
printer.subheader('Ex_combo 1: Bonds, SA, XS1, XS2 exchanged for PT1')
ex_cert = pt1
ex_cert_str = 'pt1'
ex_bonds = bonds_ex_1
ex_bonds_str = bonds_ex_1_str

_debug(ex_bonds_str)
# GET TOTAL
IntPaid_a = sum(b.int_paid for b in ex_bonds)
CilsPaid_a = sum(b.cils_paid for b in ex_bonds)
CplsPaid_a = sum(b.cpls_paid for b in ex_bonds)
PrinPaid_a = sum(b.prin_paid for b in ex_bonds) - CplsPaid_a - sum(
    b.prin_paid for b in bonds_ntl
)
Loss_a = sum(b.fresh_cpls for b in ex_bonds)

ex_cert.int_due = sum(b.int_due for b in ex_bonds)

_info("int. due | " + p_acct(ex_cert_str, ex_cert.int_due))
_info(p_acct('CilsPaid_a'))

IntPaid_a = gf.pay_int_prorata(ex_cert, IntPaid_a, by='intdue')
CilsPaid_a = gf.pay_past_int_seq(ex_cert, CilsPaid_a)

_info("cils paid | " + p_acct(ex_cert_str, ex_cert.cils_paid))

PrinPaid_a = gf.pay_principal_seq([ex_cert], PrinPaid_a)
CplsPaid_a = gf.pay_past_principal_seq(ex_cert, CplsPaid_a)
Loss_a = gf.alloc_losses_prorata(ex_cert, Loss_a)

'''
g[f'NetWACShtflPaid_{ex_cert_str}'] = sum(
    g['NetWACShtflPaid_'+b] for b in ex_bonds_str
)
g[f'currNetWACShtfl_{ex_cert_str}'] = sum(
    g['currNetWACShtfl_'+b] for b in ex_bonds_str
)
g[f'intNetWACShtfl_{ex_cert_str}'] = sum(
    g['intNetWACShtfl'+b] for b in ex_bonds_str
)
'''

_info("int. paid | " + p_acct(ex_cert_str, ex_cert.int_paid))
_info("prin paid | " + p_acct(ex_cert_str, ex_cert.prin_paid))
_info("int. due | " + p_acct(ex_cert_str, ex_cert.int_due))

#-------------------------------------------------------------------------------
#                           Ex_combo 1: Active Certs
#
printer.subheader('Ex_combo 1: Active Certs')

# Active direct notes receive their own share. Keep PT cash inclusive of the
# reserve amounts already paid to the underlying notes.
_barc_active_risk = {}
_barc_initial_risk = {}
for b in ex_bonds_str:
    b_obj = g[b]
    b_a_obj = g[b+'_a']

    _pct = g[b+'_pct'] = b_a_obj.origb_bal / b_obj.origb_bal if b_obj.origb_bal > 0 else 0

    _debug(printer.num(b+'_pct', _pct))

    # pt1_a,, pt2_a, xs1_a, xs2_a, bx_a have no int_due in setup
    # need creating in script --- RETHINK & CHECK ON BX
    if b in ['xs1','xs2','pt1','pt2']:
        b_a_obj.int_due = b_obj.int_due * _pct

    IntPaid_a = b_obj.int_paid * _pct
    if b in bonds_fixed_str:
        # This case has zero prior risk. If there is carry, identify the
        # portion used for beginning balances separately and verify priority.
        _risk_paid = _barc_share(g['NetWACShtflPaid_'+b] + g['NetWACShtflPaidbyB3_'+b])
        _risk_accrued = g['currNetWACShtfl_'+b]
        _carry_int = g['intNetWACShtfl'+b]
        _carry_due = max(0.0, _barc_share(bonds[b].periodics[period].BegBasisRiskOut + _carry_int))
        if _carry_due:
            _warn("DEV: verify beginning basis allocation for %s before using carry results" % b)
        _carry_paid = min(_risk_paid, _carry_due)
        _curr_paid = _barc_share(_risk_paid - _carry_paid)
        _barc_initial_risk[b] = (_risk_accrued, _curr_paid, _carry_int, _carry_paid)
        _barc_active_risk[b] = tuple(_barc_share(v, _pct) for v in _barc_initial_risk[b])
        _active_risk_cash = _barc_share(_barc_active_risk[b][1] + _barc_active_risk[b][3])
        # Allow the active note to accept its basis payment above capped coupon.
        b_a_obj.int_due = _barc_share(_barc_active_due[b] + _active_risk_cash)
        IntPaid_a = _barc_share(_barc_share(b_obj.int_paid - _risk_paid), _pct) + _active_risk_cash
    CilsPaid_a = b_obj.cils_paid * _pct
    #if b_obj not in bonds_ntl:
    CplsPaid_a = b_obj.cpls_paid * _pct
    PrinPaid_a = b_obj.prin_paid * _pct - g['CplsPaid_a']
    Loss_a = g[b].fresh_cpls * _pct

    print_lines_a = p_acct(
            [
                'CplsPaid_a'
                ,'PrinPaid_a'
                ,(f'int_due | {b}', b_obj.int_due)
                ,(f'int_due | {b}_a', b_a_obj.int_due)
                # ,(f'Sfall Check | {b}', bonds[b].periodics[period].TotalShortFalls)
            ]
        ).splitlines()
    for line in print_lines_a:
        _debug(line)

    IntPaid_a = gf.pay_int_prorata(b_a_obj, IntPaid_a, by='intdue')
    CilsPaid_a = gf.pay_past_int_prorata(b_a_obj, CilsPaid_a, by='cils')
    #if b_obj not in bonds_ntl:
    PrinPaid_a = gf.pay_principal_seq([b_a_obj], PrinPaid_a)
    CplsPaid_a = gf.pay_past_principal_seq(b_a_obj, CplsPaid_a)
    Loss_a = gf.alloc_losses_prorata(b_a_obj, Loss_a)
    g[f'SchedPrinAmt{b}'] = b_obj.prin_paid * _pct

SchedPrinAmta1 = sum(g[f'SchedPrinAmt{b}'] for b in ex_bonds_str)

#-------------------------------------------------------------------------------
#          Ex_combo 2: Offerred Bonds, SA, XS2 exchanged for cls PT2
#
printer.subheader('Ex_combo 2: Offerred Bonds, SA, XS2 exchanged for cls PT2')

ex_cert = pt2
ex_cert_str = 'pt2'
ex_cert_a = pt2_a # ex_cert_a_str = 'pt2_a'
ex_bonds = bonds_ex_2
ex_bonds_str = bonds_ex_2_str

_debug(ex_bonds_str)

# GET TOTAL
_pct = pt2_pct = 0.85
xs2_pct = 0.95

IntPaid_a = sum(b.int_paid for b in ex_bonds) * _pct + xs2.int_paid * xs2_pct
CilsPaid_a = sum(b.cils_paid for b in ex_bonds) * _pct + xs2.cils_paid * xs2_pct
CplsPaid_a = sum(b.cpls_paid for b in ex_bonds) * _pct
PrinPaid_a = (sum(b.prin_paid for b in ex_bonds) - CplsPaid_a) * _pct

Loss_a = sum(b.fresh_cpls for b in ex_bonds) * _pct

_debug(p_acct('IntPaid_a'))
_debug(p_acct('PrinPaid_a'))

ex_cert.int_due = sum(b.int_due for b in ex_bonds) * _pct + xs2.int_due * xs2_pct

_info("int. due | " + p_acct(ex_cert_str, ex_cert.int_due))
_info(p_acct('CilsPaid_a'))

IntPaid_a = gf.pay_int_prorata(ex_cert, IntPaid_a, by='intdue')
CilsPaid_a = gf.pay_past_int_seq(ex_cert, CilsPaid_a)

_info("cils paid | " + p_acct('pt', ex_cert.cils_paid))

# PAY_PAST_INTEREST_PRORATA TO pt BY_CILS FROM CilsPaid_a; # ww removed 202401
PrinPaid_a = gf.pay_principal_seq([ex_cert], PrinPaid_a)
CplsPaid_a = gf.pay_past_principal_seq(ex_cert, CplsPaid_a)
Loss_a = gf.alloc_losses_prorata(ex_cert, Loss_a)

_info("int. paid | " + p_acct(ex_cert_str, ex_cert.int_paid))
_info("prin paid | " + p_acct(ex_cert_str, ex_cert.prin_paid))
_info("int. due | " + p_acct(ex_cert_str, ex_cert.int_due)) # GF shouldn't make this 0 -- wrong behavior

#-------------------------------------------------------------------------------
#                           Ex_combo 2: Active Certs
#
printer.subheader('Ex_combo 2: Active Certs')

for b in ex_bonds_str:
    b_obj = g[b]
    b_a_obj = g[b+'_a']

    # Row-base need extra Ex2 for Active bal
    if b in ['pt2']:
        _pct = g[b+'_pct'] = 1
    else:
        _pct = g[b+'_pct'] = b_a_obj.origb_bal / b_obj.origb_bal

    _debug(printer.num(f'{b}_pct', _pct))

    # pt1_a,, pt2_a, xs1_a, xs2_a, bx_a have no int_due in setup
    # need creating in script --- RETHINK & CHECK ON BX
    if b in ['xs1','xs2','pt1','pt2']:
        b_a_obj.int_due = b_obj.int_due * _pct

    IntPaid_a = b_obj.int_paid * _pct
    _debug(p_acct('IntPaid_a'))

    CilsPaid_a = b_obj.cils_paid * _pct
    CplsPaid_a = b_obj.cpls_paid * _pct
    PrinPaid_a = b_obj.prin_paid * _pct - CplsPaid_a

    print_lines_a = p_acct(
            [
                'CplsPaid_a'
                ,'PrinPaid_a'
                ,(f'int_due | {b}', b_obj.int_due)
                ,(f'int_due | {b}_a', b_a_obj.int_due)
                # ,(f'Sfall Check | {b}', bonds[b].periodics[period].TotalShortFalls)
            ]
        ).splitlines()
    for line in print_lines_a:
        _debug(line)

    Loss_a = g[b].fresh_cpls * _pct

    # Fixed active notes were paid in combo 1. Do not send them another payment.
    if b not in bonds_fixed_str:
        IntPaid_a = gf.pay_int_prorata(b_a_obj, IntPaid_a, by='intdue')
    _debug(p_acct(f'IntPaid_a_paid', b_a_obj.int_paid))

    if b in ['pt2']:
        PrinPaid_a = gf.pay_principal_seq([b_a_obj], PrinPaid_a)
        CilsPaid_a = gf.pay_past_int_prorata(b_a_obj, CilsPaid_a, by='cils')
        CplsPaid_a = gf.pay_past_principal_seq(b_a_obj, CplsPaid_a)
        Loss_a = gf.alloc_losses_prorata(b_a_obj, Loss_a)
    g[f'SchedPrinAmt{b}'] = b_obj.prin_paid * _pct

bonds[ex_cert_str + '_a'].periodics[period].TotalDeferredInt = bonds[
    ex_cert_str
].periodics[period].TotalDeferredInt * g[ex_cert_str + '_pct']

_info(p_acct('SchedPrinAmt' + ex_cert_str))

# pass through the bal adj to pt per the amended doc

AddBal_ex_cert_a = g['SchedPrinAmt' + ex_cert_str] - ex_cert_a.prin_paid
ex_cert_a.addlb_bal = - AddBal_ex_cert_a


#===============================================================================
#                              REPORTING WRAP UP
#===============================================================================
printer.header('REPORTING WRAP UP')

for bd in bonds:
    _debug("int. paid | " + p_acct(bd.name, bd.int_paid))

IntPaid = sum(b.int_paid + b.cils_paid for b in bonds_offer_i)
IntPaid += sum(b.int_paid + b.cils_paid for b in [xs1, xs2])
IntPaid += r.int_paid

PrinPaid = sum(b.prin_paid for b in bonds_offer_i) + sa.prin_paid

for b in bonds_all_str:
    b_obj = g[b]
    _info("bondcpn | " + printer.num(b, b_obj.bondcpn))
    # bonds[b].periodics[period].CAPRate BaseRate))

#===============================================================================
#                              Debugging Section
#===============================================================================
printer.header('Debugging Section')

for b in bonds_all_str:
    b_obj = g[b]
    b_obj_a = g[b+'_a']
    bp = bonds[b].periodics[period]
    bp_a = bonds[b+'_a'].periodics[period]

    bp.IntReducPPIS = round(0, 2)
    bp.ReliefActIntShortfall = round(0, 2)
    bp.AccrualDays = AccrualDays

    bp_a.AccrualDays = AccrualDays
    bp_a.SchedPrin = round(g[f'SchedPrinAmt{b}'], 2)

    # TotalIntPaid already includes both basis cash fields. Capture all values
    # before writing to periodic properties that may alias the live bond fields.
    if b in bonds_fixed_str:
        _reg_due, _act_due = _barc_regular_due[b], _barc_active_due[b]
        _init_parts, _act_parts = _barc_initial_risk[b], _barc_active_risk[b]
    else:
        _reg_due, _act_due = b_obj.int_due, b_obj_a.int_due
        _init_parts = _act_parts = (0.0, 0.0, 0.0, 0.0)

    _barc_rows = (
        (bp, b_obj.int_paid, _reg_due, _init_parts),
        (bp_a, b_obj_a.int_paid, _act_due, _act_parts),
    )
    for _hist, _gross, _coupon_due, _parts in _barc_rows:
        _accr, _paid, _carry_accr, _out_paid = _parts
        _hist.IntPaid = _barc_share(_gross - _paid - _out_paid)
        _hist.IntAccrued = _barc_share(_coupon_due)
        _hist.BasisRiskAccrued = _accr
        _hist.BasisRiskPaid = _paid
        _hist.BasisRiskOutAccrued = _carry_accr
        if b in bonds_fixed_str:
            _hist.BasisRiskOutPaid = _out_paid
    if b == 'b1':
        _info("B1 | regular=%.2f basis=%.2f active_regular=%.2f active_basis=%.2f" %
              (bp.IntPaid, bp.BasisRiskPaid, bp_a.IntPaid, bp_a.BasisRiskPaid))

bonds['sa_a'].periodics[period].UnSchedPrin = round(sa.prin_paid, 2)

# ## Added because Record Date is not last day of the month ###  GF
if period == 1:
    for b in bonds_all_str: # 12/31/2025
        bp = bonds[b].periodics[period]
        bp_a = bonds[b+'_a'].periodics[period]
        bp.RecordDate = bp_a.RecordDate = oadate(45998)

#_ residual bond accrual reporting
bonds['r'].periodics[period].AccrualDays = 0
bonds['sa'].periodics[period].AccrualDays = 0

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

#-------------------------------------------------------------------------------
#                               Source of Funds
#
# Interest Funds Available
dw('Scheduled Interest', deal.collateral_payment.gross_int + ServFee1 - LoanFee, period, '=', 1, 1.01, '\#022')

# Write_Deal_Specific_Data("Scheduled Interest", (Gross_Int[Total]), Period, "=", 1, 1.01, "\#022");
dw('Relief Act Shortfall', -RelActSf1, period, '=', 1, 1.03, '\#022')
dw('Losses in Excess of Principal Balance', -RealLossInt1, period, '=', 1, 1.05, '\#022')
dw('Servicer Advances', ServAdv, period, '=', 1, 1.06, '\#022')
# Write_Deal_Specific_Data("Servicing Fee on Stop Advance Loans", (ExessServFee), Period, "=", 1, 1.07, "\#022");
dw('Servicing Fee on Stop Advance Loans', ExessServFee, period, '=', 1, 1.07, '\#022')
# Write_Deal_Specific_Data("Compensating Interest", (-CompInt), Period, "=", 1, 1.08, "\#022"); no Compensating Interest fro the deal
dw('Net Prepayment Interest Shortfalls', -NetPPIS1, period, '=', 1, 1.09, '\#022')
dw('Stop Advance Interest', -StopAdvInt1, period, '=', 1, 1.10, '\#022')
dw('Other Interest Amounts', (IntAdj1), period, '=', 1, 1.11, '\#022')

# Write_Deal_Specific_Data("Other Interest Amounts", (IntAdj1), Period, "=", 1, 1.11, "\#022");

# Principal Funds Available
dw('Scheduled Principal', RptSchedPrin1, period, '=', 1, 2.01, '\#022')
dw('Curtailments', CurtPrin1, period, '=', 1, 2.02, '\#022')
dw('Curtailments Adjustments', CurtAdjPrin1, period, '=', 1, 2.025, '\#022')
dw('Prepayments in Full', PrepayPrin1, period, '=', 1, 2.03, '\#022')
dw('Liquidation Principal', LiqPrin1, period, '=', 1, 2.04, '\#022')
dw('Repurchased Principal', RepurchPrin1, period, '=', 1, 2.05, '\#022')
#_dw('Other Principal', AdjPrin1, period, '=', 1, 2.07, '\#022')
#if period == 1: # Per Dins
#    dw('Other Principal (Barclays SA Adjustment)', barc_sa_adj, period, '=', 1, 2.07, '\#022') #_ Jeff added 202510
#else:
dw('Other Principal', -AdjPrin1, period, '=', 1, 2.07, '\#022') #_ ww testing
dw('Principal Losses and Forgiveness', -RealLossPrin1, period, '=', 1, 2.08, '\#022')
dw('Subsequent Recoveries / (Losses)', -TrailingLoss1, period, '=', 1, 2.09, '\#022')

# Scheduled Fees
dw('Master Servicing Fee', MServFee1, period, '=', 1, 6.01, '\#022')
dw('Servicing Fee', ServFee1, period, '=', 1, 6.02, '\#022')
dw('Indenture Trustee Fee', IndentTrustFee1, period, '=', 1, 6.04, '\#022')
dw('Owner Trustee Fee', OwnTrustFee, period, '=', 1, 6.05, '\#022')
dw('Custodial Fee', CustodialFee1, period, '=', 1, 6.06, '\#022')
dw('File Reviewer Fee', FileReviewerFee, period, '=', 1, 6.07, '\#022')
# dw('Loan Data Agent Fee', LoanDataAgentFee, period, '=', 1, 6.08, '\#022')
dw('Servicing Administrator Fee', ServAdminFee, period, '=', 1, 6.08, '\#022')
dw('Surveillance Fee', SurvFeeFromInt+SurvFeeFromPrin, period, '=', 1, 6.09, '\#022')
# dw('Loan Fee', LoanFee, period, '=', 1, 6.09, '\#022')

#-------------------------------------------------------------------------------
#                             Allocation of Funds
#
printer.subheader('Allocation of Funds')
# Additional Fees, Expenses, etc.
#_dw('Extraordinary Trust Expenses', ExtTrustExp, period, '=', 1, 7.01, '\#022')
dw('Extraordinary Trust Expenses', ExtTrustExp+MServExp_Input, period, '=', 1, 7.01, '\#022')
# Write_Deal_Specific_Data("Servicer Fees", ServFeePaid, Period, "=", 1, 7.02, "\#022");
dw('Other Expenses', 0, period, '=', 1, 7.03, '\#022')

# Distribution to Certificateholders
dw('Interest Distribution', IntPaid, period, '=', 1, 8.01, '#2000110')
dw('Principal Distribution', PrinPaid, period, '=', 1, 8.02, '#2000110')
dw('Deposit to the Excess Reserve Account', ExcessReserveAcctDeposit, period, '=', 1, 8.03, '#2000110')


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
dw('Other Principal', AdjPrin1, period, 'P', 1, 1.17, '\#022')
dw('Principal Losses and Forgiveness', -RealLossPrin1, period, 'P', 1, 1.19, '\#022')
dw('Subsequent Recoveries / (Losses)', -TrailingLoss1, period, 'P', 1, 1.195, '\#022')
dw('Principal Losses and Forgiveness', RealLossPrin1, period, 'P', 1, 1.21, '\#022')
dw('Losses in Excess of Principal Balance', RealLossInt1, period, 'P', 1, 1.23, '\#022')
dw('Subsequent (Recoveries) / Losses', TrailingLoss1, period, 'P', 1, 1.24, '\#022')
dw('Cumulative Realized Losses', CumRealLoss1, period, 'P', 1, 1.31, '\#022')

# Available Interest
dw('Scheduled Interest', (deal.collateral_payment.gross_int + ServFee1 - LoanFee), period, 'I', 1, 1.11, '\#022')
print('deal.collateral_payment.gross_int + ServFee1',(deal.collateral_payment.gross_int + ServFee1))
print('deal.collateral_payment.gross_int ',deal.collateral_payment.gross_int )
print('ServFee1',ServFee1)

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
dw('Surveillance Fee', SurvFeeFromInt+SurvFeeFromPrin, period, '=', 1, 1.46, '\#022')
# dw('Loan Fee', LoanFee, period, 'I', 1, 1.46, '\#022') #_ Jeff added 202510

# Other #
dw('Prepayment Premiums', RptPrepayPen1, period, '=', 1, 3.03, '\#022')
dw('Withdrawal from Excess Reserve Account', ExcessReserveAcctWithdrawal, period, '=', 1, 3.04, '\#022') # ww added 202403
dw('Default Interest', DefaultInt, period, '=', 1, 3.05, '\#022') #_ ww added 202410
# dw('Barclays SA Adjustment', barc_sa_adj, period, '=', 1, 3.06, '\#022') if period == 1 else None #_ Jeff added 202510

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

# Check with Jake how reporting reads
DelinqTriggerEvent = 1 if DelinqTriggerEvent else 0
CumLossTriggerEvent = 1 if CumLossTriggerEvent else 0
CreditEvent = 1 if CreditEvent else 0

dw('Delinquency Trigger Event in effect?', DelinqTriggerEvent, period, 'M', 1, 3.09, 'YN020000')
dw('Cumulative Loss Trigger Event in effect?', CumLossTriggerEvent, period, 'M', 1, 3.10, 'YN020000')
dw('Credit Event in effect?', CreditEvent, period, 'M', 1, 3.11, 'YN020000')

dw('Net WAC Rate', NetWACRate, period, 'M', 1, 3.12, '%6020000')
# Write_Deal_Specific_Data(" ", "", Period, "M", 1, 5.51, "BL210000");

# need to add bond level NetWAC Shtl reporting
dw('A-1 Net WAC Shortfalls', NetWACShtfl_a1, period, 'M', 1, 3.20, '#2020000')
dw('A-2 Net WAC Shortfalls', NetWACShtfl_a2, period, 'M', 1, 3.21, '#2020000')
dw('A-3 Net WAC Shortfalls', NetWACShtfl_a3, period, 'M', 1, 3.22, '#2020000')
dw('A-M1 Net WAC Shortfalls', NetWACShtfl_m1, period, 'M', 1, 3.23, '#2020000')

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

gf.rpt_AdjustPaidOffBond(bonds)

#===============================================================================
#                                PROFILE Coding
#===============================================================================
printer.header('PROFILE Coding')

for line in p_acct([
    'IntPaid',
    'PrinPaid',
    'RptIntRemittanceAmt',
    'RptPrepayPen1',
    'RptPrinRemittanceAmt',
    'RptIntRemittanceAmt',
    'IndentTrustFee1',
    'OwnTrustFee',
    'CustodialFee1',
    'FileReviewerFee'
]).splitlines():
    _info(line)

DistAmt = IntPaid + PrinPaid + ExcessReserveAcctDeposit # ww updated 202402
SrvWire = (
    RptPrinRemittanceAmt + RptIntRemittanceAmt + RptPrepayPen1 + IndentTrustFee1
    + OwnTrustFee + CustodialFee1 + FileReviewerFee + ExtTrustExp + sa.prin_paid
    + ServAdminFee + rptdefaultint + SurvFee
) #_ ww uadded rptdefaultint in 202410
for line in p_acct([
    'RptPrinRemittanceAmt',
    'RptIntRemittanceAmt',
    'RptPrepayPen1',
    'IndentTrustFee1',
    'OwnTrustFee',
    'CustodialFee1',
    'FileReviewerFee',
    'ExtTrustExp',
    'ServAdminFee',
    'rptdefaultint'
]).splitlines():
    _debug(line)

_info(p_acct('SrvWire'))
if period == 12:
    # External control only. This amount never feeds a payment calculation.
    _barc_proof_wire = 2977162.80  # Wire Info, December 2026
    _info("DEV wire | model=%.2f external=%.2f model_less_external=%.2f" %
          (SrvWire, _barc_proof_wire, SrvWire - _barc_proof_wire))

CashIn = SrvWire+ExcessReserveAcctWithdrawal #+barc_sa_adj #_ww updated 202403
CashOut = (
    DistAmt + IndentTrustFee1 + OwnTrustFee + CustodialFee1 + FileReviewerFee
    + ExtTrustExp + ServAdminFee + SurvFeeFromInt+SurvFeeFromPrin
)
CashCheck = CashIn - CashOut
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
    dw('Misc_Expense_2', ServAdminFee, period, '$', 1, Cycle, 'BL210000') #_AMOUNTS TO SERVICING ADMINISTRATOR ( CORMORANT ADVISORS )
    dw('Misc_Expense_3', SurvFeeFromInt+SurvFeeFromPrin, period, '$', 1, Cycle, 'BL210000') #_AMOUNTS TO RATING AGENCY (FITCH) FOR SURVEILLANCE FEE added in 202501
    dw('Acct_Addition_1', ExcessReserveAcctDeposit, period, '$', 1, Cycle, 'BL210000') # deposit to ExcessReserveAccount ww added 202402
    dw('Acct_Addition_2', RptNetWACShtflResAcct, period, '$', 1, Cycle, 'BL210000') # deposit to NetWacshortfallAccount
    dw('Acct_Addition_3', RptNetWACShtflResAcct, period, '$', 1, Cycle, 'BL210000') # withdrawal from NetWacshortfallAccount to Excess Reserve
    dw('Pmt_P&I_1', DistAmt-RptNetWACShtflResAcct-ExcessReserveAcctWithdrawal- ExcessReserveAcctDeposit, period, '$', 1, Cycle, 'BL210000') #_BARC25NQM1 P&I PMT TO INVESTORS ( FROM PAYMENT ACC)
    dw('Pmt_P&I_2', ExcessReserveAcctWithdrawal, period, '$', 1, Cycle, 'BL210000') #_ BARC25NQM1 P&I PMT TO INVESTORS ( FROM EXCESS RESERVE)
    dw('Pmt_P&I_3', RptNetWACShtflResAcct, period, '$', 1, Cycle, 'BL210000') #_BARC25NQM1 P&I PMT TO INVESTORS ( FROM NET WAC SHORTFALL)
    # dw('Misc_Expense_2', ServAdminFee, period, '$', 1, Cycle, 'BL210000') #_ AMOUNTS TO SERVICING ADMINISTRATOR Added in 202407

    # Write_Deal_Specific_Data("Acct_Addition_3", RptNetWACShtflResAcct, Period, "$", 1, Cycle, "BL210000");

for line in p_acct(['CashIn', 'CashOut', 'CashCheck']).splitlines():
    _info(line)

#if __name__ == 'main':
#if __name__ == 'waterfall':
if __name__ == 'testing':
    printer = gf.Printer()
#===============================================================================
#                                 Quick Tests
#===============================================================================
    printer.header('Quick Tests')

    # Configure logging with the desired format
    logging.basicConfig(
        # %(lineno)d only print 1
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.DEBUG
    )
    # Create a logger (optional, defaults to root logger if not specified)
    logger = logging.getLogger(__name__)

    _info(g["net_wac_rate"])
    scope = g
    _info(scope.get("net_wac_rate",0))

    print_lines_a = p_acct(["trustfee1", ('x', 100)]).splitlines()
    print_lines_t = printer.num(["net_wac_rate", ('x', 100)]).splitlines()
    for line in (print_lines_a + print_lines_t):
        _info(line)

    sub_rec_bonds_b = [a1, a2, a3]

    sub_rec_alloc = {}

    sub_rec_alloc.update({
        b.name: sub_rec_alloc.get(b.name , 0) for b in sub_rec_bonds_b
    })

    _info(sub_rec_alloc)

    # run main()
    #main()
