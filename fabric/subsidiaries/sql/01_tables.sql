/* sqldb_sample_workshop の表を作る（1回だけ）。
   PowerTableの決まり：表名と列名は英字。日本語の値が入る列はNVARCHAR。画面に出す日本語は、PowerTableの表示名で付ける。
   始めの値は 02_seed.sql、戻すときは nb_sample_setup が入れる。 */

-- 共通の科目の一覧（対応表で選ぶ選択肢。読むだけ）
IF OBJECT_ID('dbo.account_list') IS NULL
CREATE TABLE dbo.account_list (
    account_id     nvarchar(10)  NOT NULL CONSTRAINT pk_account_list PRIMARY KEY,
    account_name   nvarchar(50)  NOT NULL,
    account_group  nvarchar(20)  NOT NULL,
    sort_no        int           NOT NULL
);
GO
-- 配賦率。1行が、1社の1つの事業またはBU。単位は%（52は52%）
IF OBJECT_ID('dbo.sub_allocation') IS NULL
CREATE TABLE dbo.sub_allocation (
    allocation_id  nvarchar(20)  NOT NULL CONSTRAINT pk_sub_allocation PRIMARY KEY,
    org_id         nvarchar(10)  NOT NULL,
    org_name       nvarchar(50)  NOT NULL,
    segment_id     nvarchar(10)  NOT NULL,
    segment_name   nvarchar(50)  NOT NULL,
    allocation_pct decimal(5, 1) NOT NULL CONSTRAINT ck_allocation_pct CHECK (allocation_pct BETWEEN 0 AND 100),
    sort_no        int           NOT NULL
);
GO
-- 対応表。フィリピン社の科目を、共通の科目に対応させる。account_id が空の行が、これから登録するもの
IF OBJECT_ID('dbo.account_map') IS NULL
CREATE TABLE dbo.account_map (
    map_id             nvarchar(20)  NOT NULL CONSTRAINT pk_account_map PRIMARY KEY,
    org_id             nvarchar(10)  NOT NULL,
    org_name           nvarchar(50)  NOT NULL,
    local_account      nvarchar(20)  NOT NULL,
    local_account_name nvarchar(100) NOT NULL,
    account_id         nvarchar(10)  NULL CONSTRAINT fk_account_map REFERENCES dbo.account_list (account_id),
    sort_no            int           NOT NULL
);
GO
-- 差の理由。行と金額は、照合の処理が入れる。reason と reason_type を、経営管理の担当者が書く
IF OBJECT_ID('dbo.diff_reason') IS NULL
CREATE TABLE dbo.diff_reason (
    reason_id      nvarchar(40)   NOT NULL CONSTRAINT pk_diff_reason PRIMARY KEY,
    org_id         nvarchar(10)   NOT NULL,
    org_name       nvarchar(50)   NOT NULL,
    month          nvarchar(7)    NOT NULL,
    account_id     nvarchar(10)   NOT NULL,
    account_name   nvarchar(50)   NOT NULL,
    estimate_mil   decimal(18, 1) NOT NULL,
    registered_mil decimal(18, 1) NOT NULL,
    diff_mil       decimal(18, 1) NOT NULL,
    reason         nvarchar(400)  NULL,
    reason_type    nvarchar(50)   NULL,
    sort_no        int            NOT NULL
);
GO
-- KPIの調整。各社が報告した値を、同じ数え方にそろえる。adjusted_value と reason を、経営管理の担当者が直す。始めは、報告の値と同じ
IF OBJECT_ID('dbo.kpi_adjust') IS NULL
CREATE TABLE dbo.kpi_adjust (
    kpi_id         nvarchar(20)   NOT NULL CONSTRAINT pk_kpi_adjust PRIMARY KEY,
    org_id         nvarchar(10)   NOT NULL,
    org_name       nvarchar(50)   NOT NULL,
    month          nvarchar(7)    NOT NULL,
    kpi_name       nvarchar(50)   NOT NULL,
    reported_value decimal(18, 1) NOT NULL,
    definition     nvarchar(100)  NOT NULL,
    adjusted_value decimal(18, 1) NOT NULL CONSTRAINT ck_adjusted_value CHECK (adjusted_value > 0),
    reason         nvarchar(400)  NULL,
    sort_no        int            NOT NULL
);
GO
