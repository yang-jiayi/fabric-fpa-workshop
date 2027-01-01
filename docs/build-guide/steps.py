# -*- coding: utf-8 -*-
"""手順書の手順を動かす。fabric/ のスクリプトを呼ぶ。fabric/ にない4つの操作（signin、show、cost_report、reset_notebook）は、この中にある。

PC:            python docs/build-guide/steps.py <名前> [<名前> ...]        （始めに1回だけ、signin を動かす）
ノートブック:  notebook_cells.py で作った文字を貼ると、run("<名前>", ...) で同じことができる

名前: signin  show  base  files  cost_model  plan_sheets  cost_report  model  notebooks  tables  report  copies  pipeline  trigger  plan  ontology  reset_notebook  end  start
"""
import logging, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
for d in ("fabric/tools", "fabric/planning", "fabric/subsidiaries/build"): sys.path.insert(0, os.path.join(ROOT, *d.split("/")))
import deploy          # 始めに読む。ノートブックの中では、動かしている人の権限を使うように切り替わる
import fabapi as fa

VIEW, DATA = deploy.VIEW, deploy.DATA


def reason(e):
    """エラーの理由を、1行にする。アカウントのアドレス、ID、トークンは隠す"""
    s = "%s: %s" % (type(e).__name__, " ".join(str(e).split()))
    for p, w in ((r"\S+@\S+", "〈アドレス〉"), (r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", "〈ID〉"), (r"eyJ[\w.-]+", "〈トークン〉")): s = re.sub(p, w, s)
    return s[:300]


def signin():
    """PCで動かすときに、始めに1回だけサインインする。その後、4つの行き先のトークンが、画面を出さずに取れるかを試す"""
    if hasattr(deploy, "notebookutils"): print("ノートブックでは要りません"); return
    fa.need_values()   # 環境の値が入っていなければ、サインインの前に止まる
    if not fa.InteractiveBrowserCredential: print("NG  部品の azure-identity がありません。pip install で入れてから、もう一度動かしてください"); raise SystemExit(1)
    for n in ("azure", "msal"): logging.getLogger(n).setLevel(logging.CRITICAL)   # 部品が自分で出す警告に、アカウントのアドレスが入ることがある
    print("ブラウザーが開きます。5分のうちに、アカウントを選んでください", flush=True)
    try: record = fa.InteractiveBrowserCredential(tenant_id=fa.TENANT, cache_persistence_options=fa.TokenCachePersistenceOptions(name=fa.CACHE)).authenticate(scopes=[fa.SCOPE["fabric"]])
    except Exception as e: print("サインイン NG ", reason(e)); raise SystemExit(1)
    os.makedirs(os.path.dirname(fa.RECORD), exist_ok=True); open(fa.RECORD, "w", encoding="utf-8").write(record.serialize())
    print("サインインの記録:", fa.RECORD.replace(os.environ["LOCALAPPDATA"], "%LOCALAPPDATA%")); fa._cred, ng = None, 0   # 今できた記録から、ほかの手順と同じ取り方で試す
    for kind in fa.SCOPE:
        try: fa.token(kind); print(kind, "OK")
        except Exception as e: print(kind, "NG ", reason(e)); ng += 1
    if ng: raise SystemExit(1)


def show():
    """ワークスペース、容量、フォルダーの中身を出す。別のフォルダーに同じ環境が残っていれば、知らせる"""
    w = fa.call("GET", "/workspaces/" + fa.WORKSPACE); print("ワークスペース:", w["displayName"].strip(), "| 容量の場所:", w.get("capacityRegion"), "|", w.get("capacityAssignmentProgress"))
    fa.folder(); ours = fa.items(); print("フォルダー:", " / ".join(fa.FOLDER_PATH), "| 中のアイテム:", sorted((i["type"], i["displayName"]) for i in ours))
    if any((i["type"], i["displayName"]) == ("Lakehouse", deploy.LAKE) and i["id"] not in {x["id"] for x in ours} for i in fa.pages("/workspaces/%s/items" % fa.WORKSPACE)): print("注意: 同じワークスペースの別のフォルダーに、%s があります。同じ名前のものは作れない見込みです" % deploy.LAKE)


def cost_model():
    """モデル1を作り、更新して、正解と比べる"""
    import build_model, deploy_model
    build_model.main(); deploy_model.deploy(); deploy_model.check()


def plan_sheets(state="s2"):
    """計画シートを作る。もうあるときは、始めの状態に作り直す"""
    import reset
    reset.reset(state)


def cost_report():
    """部門別コストレポートを作る。先にモデル1が要る"""
    import build_report
    build_report.main(fa.find("sm_sample_cost_plan", "SemanticModel")["id"]); d = build_report.OUT
    files = {os.path.relpath(os.path.join(p, f), d).replace(os.sep, "/"): open(os.path.join(p, f), encoding="utf-8").read() for p, _, fs in os.walk(d) for f in fs}
    fa.create("部門別コストレポート", "Report", files, sub=(VIEW,)); print("部門別コストレポート ok")


def reset_notebook():
    """「計画シートを元に戻す」を作る。環境の値を書きかえたスクリプトが、この中に入る"""
    import reset
    fa.create("計画シートを元に戻す", "Notebook", {"notebook-content.ipynb": open(reset.notebook(), encoding="utf-8").read()}, sub=(DATA,), fmt="ipynb"); print("計画シートを元に戻す ok")


OWN = {"signin": signin, "show": show, "cost_model": cost_model, "plan_sheets": plan_sheets, "cost_report": cost_report, "reset_notebook": reset_notebook, "end": lambda: deploy.run_notebook("nb_sample_setup", state="end"), "start": lambda: deploy.run_notebook("nb_sample_setup", state="start")}


def run(*names):
    for n in names: print("==", n, flush=True); (OWN.get(n) or deploy.STEPS[n])()


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace", line_buffering=True)  # 出力をほかのコマンドに渡しても、日本語の表示で止まらず、1行ずつすぐに出るようにする
    run(*sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
