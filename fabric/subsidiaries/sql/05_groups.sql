/* 組ごとに自社の行だけを直せるようにするための、アカウントと会社の対応。
   PowerTableのポリシー（User Attributes）が、サインインした人の会社をここから読む。手順はREADMEの「組ごとのポリシー」。
   当日使う経営管理のアカウントが決まってから実行する。アカウントは、このファイルに書いて保存しない。 */
IF OBJECT_ID('dbo.mgmt_group') IS NULL
CREATE TABLE dbo.mgmt_group (
    account   nvarchar(200) NOT NULL CONSTRAINT pk_mgmt_group PRIMARY KEY,   -- サインインに使うメールアドレス
    org_id    nvarchar(10)  NOT NULL
);
GO

/* <...> を置き換えてから、コメントを外して実行する。

INSERT INTO dbo.mgmt_group (account, org_id) VALUES
    (N'<経営管理1のアカウント>', N'SB01'),   -- 組1　マレーシア社
    (N'<経営管理2のアカウント>', N'SB02'),   -- 組2　タイ社
    (N'<経営管理3のアカウント>', N'SB03'),   -- 組3　インドネシア社
    (N'<経営管理4のアカウント>', N'SB04'),   -- 組4　ベトナム社
    (N'<経営管理5のアカウント>', N'SB05');   -- 組5　フィリピン社
GRANT SELECT ON dbo.mgmt_group TO mgmt_editor;   -- ポリシーが、サインインした人の権限でこの表を読むため

   終わったら消す：
DROP TABLE dbo.mgmt_group;
*/
