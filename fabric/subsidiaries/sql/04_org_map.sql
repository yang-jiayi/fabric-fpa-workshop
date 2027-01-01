/* 部門の対応表（履歴つき、Type 2）。どの部門の数字を、どの部門で集計するかを、期間ごとに持つ。
   map_key は通し番号（代理キー）、source_id は変わらない番号（自然キー）。組織が変わったら、今の行を閉じて、新しい行を足す。 */
IF OBJECT_ID('dbo.org_map') IS NULL
CREATE TABLE dbo.org_map (
    map_key         int IDENTITY(1, 1) NOT NULL CONSTRAINT pk_org_map PRIMARY KEY,
    source_id       nvarchar(20)  NOT NULL,
    org_id          nvarchar(10)  NOT NULL,
    org_name        nvarchar(50)  NOT NULL,
    report_org_id   nvarchar(10)  NOT NULL,
    report_org_name nvarchar(50)  NOT NULL,
    ratio_pct       decimal(5, 1) NOT NULL,
    valid_from      date          NOT NULL,
    valid_to        date          NOT NULL,
    is_active       bit           NOT NULL
);
GO
IF NOT EXISTS (SELECT 1 FROM dbo.org_map)
INSERT INTO dbo.org_map (source_id, org_id, org_name, report_org_id, report_org_name, ratio_pct, valid_from, valid_to, is_active)
SELECT v.id + N'-1', v.id, v.name, v.id, v.name, 100, '2024-04-01', '9999-12-31', 1
FROM (VALUES
    (N'HQ01', N'経営企画'), (N'HQ02', N'経営管理'), (N'HQ03', N'財務経理'), (N'HQ04', N'人事'), (N'HQ05', N'採用'), (N'HQ06', N'人材開発'),
    (N'HQ07', N'法務・コンプライアンス'), (N'HQ08', N'社内IT'), (N'HQ09', N'情報セキュリティ'), (N'HQ10', N'総務・ファシリティ'), (N'HQ11', N'マーケティング・広報'), (N'HQ12', N'調達・パートナー管理'),
    (N'BU01', N'製造BU'), (N'BU02', N'流通・消費財BU'), (N'BU03', N'金融BU'), (N'BU04', N'公共・社会基盤BU'), (N'BU05', N'エネルギー・化学BU'), (N'BU06', N'ERP・業務改革BU'),
    (N'BU07', N'データ・AI BU'), (N'BU08', N'クラウド・基盤BU'), (N'BU09', N'経営戦略BU'), (N'BU10', N'新事業・サステナビリティBU')) AS v (id, name)
ORDER BY v.id;
GO
