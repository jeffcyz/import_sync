SELECT
    DealId,
    PaymentDate,
    BondNameSrc,
    TotalIntPaidSrc,
    TotalPrinPaidSrc,
    CurrBalSrc,
    LastUpdatedBySrc,
    LastUpdatedTimeSrc,
    LastUpdatedByASAP,
    LastUpdatedTimeASAP
FROM dbo.PaymentComparison
WHERE DealId = 14008
  AND PaymentDate = '20261228';
