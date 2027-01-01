/* 経営管理のアカウントに付ける権限。
   1〜2は、アカウントが決まる前に実行してよい（人には付かない）。3は、当日使うアカウントが決まってから実行する。
   先に、SQLデータベースを「Read」だけで共有しておく（「Read all data using SQL database」は付けない）。手順はREADMEの「権限」。 */

-- 1. 役割を作り、4つの表だけを直せるようにする。科目の一覧は、選択肢を出すために読むだけ
IF DATABASE_PRINCIPAL_ID('mgmt_editor') IS NULL CREATE ROLE mgmt_editor;
GO
GRANT SELECT, UPDATE ON dbo.sub_allocation TO mgmt_editor;
GRANT SELECT, UPDATE ON dbo.account_map    TO mgmt_editor;
GRANT SELECT, UPDATE ON dbo.diff_reason    TO mgmt_editor;
GRANT SELECT, UPDATE ON dbo.kpi_adjust     TO mgmt_editor;
GRANT SELECT         ON dbo.account_list   TO mgmt_editor;
GO

-- 2. 確かめる。役割に付いた権限の一覧に、上の5つの表だけが出る
SELECT OBJECT_NAME(p.major_id) AS table_name, p.permission_name, p.state_desc
FROM sys.database_permissions AS p
WHERE p.grantee_principal_id = DATABASE_PRINCIPAL_ID('mgmt_editor')
ORDER BY 1, 2;
GO

/* 3. 当日使う経営管理のアカウント（5つ）を、役割に入れる。<...> を置き換えてから、コメントを外して実行する。
      画面でもできる：SQLデータベースを開く → Security → Manage SQL security → mgmt_editor → Manage access

CREATE USER [<経営管理1のアカウント>] FROM EXTERNAL PROVIDER;
ALTER ROLE mgmt_editor ADD MEMBER [<経営管理1のアカウント>];

   終わったら外す：
ALTER ROLE mgmt_editor DROP MEMBER [<経営管理1のアカウント>];
DROP USER [<経営管理1のアカウント>];
*/
