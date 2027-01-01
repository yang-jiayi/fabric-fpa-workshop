/* 始めの値（セッション4の始め）。data/tables から作った。表が空のときだけ入れる。 */

IF NOT EXISTS (SELECT 1 FROM dbo.account_list)
INSERT INTO dbo.account_list (account_id, account_name, account_group, sort_no) VALUES
(N'S01', N'コンサルティング売上', N'売上', 1),
(N'S02', N'保守運用売上', N'売上', 2),
(N'S03', N'ライセンス売上', N'売上', 3),
(N'S04', N'グループ内売上', N'売上', 4),
(N'S10', N'人件費（コンサルタント）', N'直接費', 5),
(N'S11', N'外注費', N'直接費', 6),
(N'S12', N'プロジェクト旅費', N'直接費', 7),
(N'S13', N'ライセンス原価', N'直接費', 8),
(N'S14', N'その他直接費', N'直接費', 9),
(N'S30', N'人件費（管理）', N'共通費', 10),
(N'S31', N'事務所賃料', N'共通費', 11),
(N'S32', N'IT・通信費', N'共通費', 12),
(N'S33', N'採用・研修費', N'共通費', 13),
(N'S34', N'旅費・会議費', N'共通費', 14),
(N'S35', N'支払報酬', N'共通費', 15),
(N'S36', N'減価償却費', N'共通費', 16),
(N'S37', N'その他経費', N'共通費', 17);
GO
IF NOT EXISTS (SELECT 1 FROM dbo.sub_allocation)
INSERT INTO dbo.sub_allocation (allocation_id, org_id, org_name, segment_id, segment_name, allocation_pct, sort_no) VALUES
(N'SB01-G1', N'SB01', N'マレーシア社', N'G1', N'製造業向け', 52.0, 1),
(N'SB01-G2', N'SB01', N'マレーシア社', N'G2', N'流通・サービス向け', 31.0, 2),
(N'SB01-G3', N'SB01', N'マレーシア社', N'G3', N'保守運用', 17.0, 3),
(N'SB02-G1', N'SB02', N'タイ社', N'G1', N'製造業向け', 55.0, 4),
(N'SB02-G2', N'SB02', N'タイ社', N'G2', N'流通・サービス向け', 28.0, 5),
(N'SB02-G3', N'SB02', N'タイ社', N'G3', N'保守運用', 17.0, 6),
(N'SB03-B1', N'SB03', N'インドネシア社', N'B1', N'ERP BU', 47.0, 7),
(N'SB03-B2', N'SB03', N'インドネシア社', N'B2', N'デジタルBU', 34.0, 8),
(N'SB03-B3', N'SB03', N'インドネシア社', N'B3', N'BPO BU', 19.0, 9),
(N'SB04-B1', N'SB04', N'ベトナム社', N'B1', N'ERP BU', 38.0, 10),
(N'SB04-B2', N'SB04', N'ベトナム社', N'B2', N'デジタルBU', 35.0, 11),
(N'SB04-B3', N'SB04', N'ベトナム社', N'B3', N'BPO BU', 27.0, 12);
GO
IF NOT EXISTS (SELECT 1 FROM dbo.account_map)
INSERT INTO dbo.account_map (map_id, org_id, org_name, local_account, local_account_name, account_id, sort_no) VALUES
(N'SB05-4000', N'SB05', N'フィリピン社', N'4000', N'Service income', N'S01', 1),
(N'SB05-4010', N'SB05', N'フィリピン社', N'4010', N'Support income', N'S02', 2),
(N'SB05-4090', N'SB05', N'フィリピン社', N'4090', N'Income from affiliates', NULL, 3),
(N'SB05-5000', N'SB05', N'フィリピン社', N'5000', N'Salaries - delivery', N'S10', 4),
(N'SB05-5010', N'SB05', N'フィリピン社', N'5010', N'Contractors', NULL, 5),
(N'SB05-5020', N'SB05', N'フィリピン社', N'5020', N'Project travel', N'S12', 6),
(N'SB05-6000', N'SB05', N'フィリピン社', N'6000', N'Salaries - admin', N'S30', 7),
(N'SB05-6010', N'SB05', N'フィリピン社', N'6010', N'Rent', N'S31', 8),
(N'SB05-6020', N'SB05', N'フィリピン社', N'6020', N'IT and telecom', N'S32', 9),
(N'SB05-6030', N'SB05', N'フィリピン社', N'6030', N'Recruitment and training', NULL, 10),
(N'SB05-6040', N'SB05', N'フィリピン社', N'6040', N'Audit and legal', N'S35', 11),
(N'SB05-6050', N'SB05', N'フィリピン社', N'6050', N'Depreciation', N'S36', 12),
(N'SB05-6090', N'SB05', N'フィリピン社', N'6090', N'Others', N'S37', 13);
GO
IF NOT EXISTS (SELECT 1 FROM dbo.kpi_adjust)
INSERT INTO dbo.kpi_adjust (kpi_id, org_id, org_name, month, kpi_name, reported_value, definition, adjusted_value, reason, sort_no) VALUES
(N'KP01', N'SB01', N'マレーシア社', N'2026-12', N'FTE', 148.0, N'月末の在籍人数', 148.0, NULL, 1),
(N'KP02', N'SB02', N'タイ社', N'2026-12', N'FTE', 167.0, N'所定労働時間で換算', 167.0, NULL, 2),
(N'KP03', N'SB03', N'インドネシア社', N'2026-12', N'FTE', 250.0, N'月末の在籍人数（外注を含む）', 250.0, NULL, 3),
(N'KP04', N'SB04', N'ベトナム社', N'2026-12', N'FTE', 225.0, N'所定労働時間で換算', 225.0, NULL, 4);
GO
