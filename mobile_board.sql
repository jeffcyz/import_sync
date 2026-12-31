SELECT TOP 100
    ExcelMigrationTaskId,
    DealId,
    SheetName,
    FilePath,
    Status,
    SubmittedBy,
    CreatedBy,
    CreatedTime,
    StartRunTime,
    EndRunTime,
    IsFromAPI
FROM dbo.ExcelMigrationTask
WHERE DealId = 14008
ORDER BY CreatedTime DESC;
