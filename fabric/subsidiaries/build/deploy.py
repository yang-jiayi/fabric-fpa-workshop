# -*- coding: utf-8 -*-
"""Create or update everything of sessions 4 and 5 in the folder FOLDER_PATH (fabric/tools/fabapi.py).

usage: python fabric/subsidiaries/build/deploy.py <step> [<step> ...]
steps, in this order: base  files  model  notebooks  tables  report  copies  pipeline  trigger  ontology  plan
  copies                    the model and the report for showing a change of the PL form (session 4)
  trigger_on, trigger_off   switch the rule that starts the pipeline when a file arrives ("trigger" creates it switched off)
Runs on a PC (sign-in of fabric/tools/fabapi.py) and inside a Fabric notebook (identity of the person who runs it).
Safe to repeat: an item that already exists in our folder is updated, never duplicated. Items outside the folder are never touched.
"""
import base64, glob, json, os, re, struct, sys, time, types

HERE = os.path.dirname(os.path.abspath(__file__)); SUBS = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(SUBS)); DEFS = os.path.join(SUBS, "definitions")
sys.path.insert(0, os.path.join(REPO, "fabric", "tools")); os.environ.setdefault("LOCALAPPDATA", "/tmp")
try: import azure.identity
except ImportError: sys.modules["azure.identity"] = types.SimpleNamespace(AuthenticationRecord=None, InteractiveBrowserCredential=None, TokenCachePersistenceOptions=None)
import requests
import fabapi as f

try:
    import notebookutils
    AUDIENCE = {"fabric": "pbi", "powerbi": "pbi", "onelake": "storage", "sql": "https://database.windows.net/"}
    f.token = lambda kind="fabric": notebookutils.credentials.getToken(AUDIENCE[kind])
except ImportError: pass

WS, DATA, VIEW = f.WORKSPACE, "02_データと処理", "01_参加者が見る画面"
LAKE, SQLDB, MODEL, REPORT, PLAN, ONTO = "lh_sample_workshop", "sqldb_sample_workshop", "sm_sample_subsidiary", "照合とPL", "変更の表", "ont_sample_mgmt"
MODEL_COPY, REPORT_COPY = "sm_sample_subsidiary_copy", "事業別PLのコピー"
_ids = {}


def ids():
    """Ids for the {{tokens}} in the definition files."""
    if not _ids:
        t = f.token().split(".")[1]; _ids["workspace_id"] = WS; _ids["tenant_id"] = json.loads(base64.urlsafe_b64decode(t + "=" * (-len(t) % 4)))["tid"]
        for key, name, kind in (("lakehouse_id", LAKE, "Lakehouse"), ("sqldb_id", SQLDB, "SQLDatabase"), ("model_id", MODEL, "SemanticModel"), ("load_id", "nb_sample_load", "Notebook"), ("upload_id", "nb_sample_upload", "Notebook"), ("pipeline_id", "pl_sample_monthly", "DataPipeline"), ("model_copy_id", MODEL_COPY, "SemanticModel")):
            i = f.find(name, kind)
            if i: _ids[key] = i["id"]
        if "sqldb_id" in _ids:
            p = f.call("GET", "/workspaces/%s/sqlDatabases/%s" % (WS, _ids["sqldb_id"]))["properties"]; _ids["sql_server"], _ids["sql_database"] = p["serverFqdn"], p["databaseName"]; _ids["sql_host"] = p["serverFqdn"].split(",")[0]
        if "lakehouse_id" in _ids:
            p = f.call("GET", "/workspaces/%s/lakehouses/%s" % (WS, _ids["lakehouse_id"]))["properties"].get("sqlEndpointProperties") or {}; _ids["endpoint_server"], _ids["endpoint_id"] = p.get("connectionString") or "", p.get("id") or ""
    return _ids


def files(item):
    """Definition parts of one item folder, with the {{tokens}} filled in."""
    root, out = os.path.join(DEFS, item), {}
    for p in glob.glob(os.path.join(root, "**", "*"), recursive=True):
        if os.path.isfile(p) and os.path.basename(p) != ".platform":
            s = open(p, encoding="utf-8").read().replace("\r\n", "\n"); s = re.sub(r"\{\{(\w+)\}\}", lambda m: ids()[m.group(1)], s); out[os.path.relpath(p, root).replace(os.sep, "/")] = s
    return out


def sql_open(autocommit=True):
    """Connection to the SQL database. A database that has gone to sleep needs some time for the first connection."""
    import pyodbc
    t = f.token("sql").encode("utf-16-le"); i = ids()
    dsn = "Driver={ODBC Driver 18 for SQL Server};Server=%s;Database=%s;Encrypt=yes;Connection Timeout=60" % (i["sql_server"], i["sql_database"])
    for wait in (0, 10, 20, 30, 40):
        time.sleep(wait)
        try: return pyodbc.connect(dsn, attrs_before={1256: struct.pack("<I%ds" % len(t), len(t), t)}, autocommit=autocommit)
        except pyodbc.Error as e: err = e
    raise err


def sql_run(path_or_text, params=None):
    """Run a .sql file (batches separated by GO) or one statement against the SQL database. Returns the rows of the last result."""
    rows = None; con = sql_open(); text = open(path_or_text, encoding="utf-8").read() if path_or_text.endswith(".sql") else path_or_text; cur = con.cursor()
    for b in re.split(r"(?mi)^\s*GO\s*$", text):
        if not re.sub(r"/\*.*?\*/|--[^\n]*", "", b, flags=re.S).strip(): continue
        cur.execute(b, *(params or []))
        rows = [tuple(r) for r in cur.fetchall()] if cur.description else rows
    con.close(); return rows


def lake(method, path, params=None, data=None):
    """OneLake file API on our lakehouse. path starts with Files/ or Tables/"""
    r = requests.request(method, "https://onelake.dfs.fabric.microsoft.com/%s/%s/%s" % (WS, ids()["lakehouse_id"], path), params=params, data=data, headers={"Authorization": "Bearer " + f.token("onelake")}, timeout=300)
    if r.status_code >= 400 and not (method in ("DELETE", "HEAD") and r.status_code == 404): raise RuntimeError("%s %s -> %s %s" % (method, path, r.status_code, r.text[:300]))
    return r


def listing(path, item="lakehouse_id"):
    r = requests.get("https://onelake.dfs.fabric.microsoft.com/%s" % WS, params={"resource": "filesystem", "recursive": "false", "directory": "%s/%s" % (ids()[item], path)}, headers={"Authorization": "Bearer " + f.token("onelake")}, timeout=60)
    return [] if r.status_code == 404 else r.json()["paths"]


def refresh(tables=None, wait=True, model="model_id"):
    """Refresh (for Direct Lake: point the model at the newest files). Returns seconds."""
    t0 = time.time(); u = "/groups/%s/datasets/%s/refreshes" % (WS, ids()[model]); h = {"Authorization": "Bearer " + f.token("powerbi")}
    r = requests.post(f.POWERBI + u, headers=h, json={"type": "full", "commitMode": "transactional", **({"objects": [{"table": t} for t in tables]} if tables else {})}, timeout=60)
    if r.status_code != 202: raise RuntimeError(r.text[:800])
    while wait:
        time.sleep(2); s = requests.get(f.POWERBI + u + "/" + r.headers["x-ms-request-id"], headers=h, timeout=60).json()
        if s.get("status") not in ("Unknown", "InProgress", "NotStarted", None):
            if s["status"] != "Completed": raise RuntimeError(json.dumps(s, ensure_ascii=False)[:2500])
            break
    return round(time.time() - t0, 1)


def run_notebook(name, wait=1200, **params):
    i = f.find(name, "Notebook")["id"]; t0 = time.time()
    r = requests.post("%s/workspaces/%s/items/%s/jobs/instances?jobType=RunNotebook" % (f.FABRIC, WS, i), headers={"Authorization": "Bearer " + f.token()}, json={"executionData": {"parameters": {k: {"value": v, "type": "string"} for k, v in params.items()}}}, timeout=60)
    if r.status_code != 202: raise RuntimeError(r.text[:800])
    while time.time() - t0 < wait:
        time.sleep(5); s = f.call("GET", r.headers["Location"], wait=False)
        if s["status"] in ("Completed", "Failed", "Cancelled", "Deduped"): break
    print(name, params, s["status"], "%.0fs" % (time.time() - t0), s.get("failureReason") or "")
    if s["status"] != "Completed": raise RuntimeError(name + " failed")


# ---- steps
def base():
    """Folders, lakehouse, SQL database with its tables."""
    for n in (VIEW, DATA): print("folder", n, f.make_folder(n))
    if not f.find(LAKE, "Lakehouse"): f.call("POST", "/workspaces/%s/lakehouses" % WS, {"displayName": LAKE, "folderId": f.folder(DATA), "description": "Workshopの表とファイル（架空のデータ）", "creationPayload": {"enableSchemas": True}})
    if not f.find(SQLDB, "SQLDatabase"): f.call("POST", "/workspaces/%s/sqlDatabases" % WS, {"displayName": SQLDB, "folderId": f.folder(DATA), "description": "PowerTableで直す表（配賦率、対応表、差の理由、KPIの調整、部門の対応表）"})
    _ids.clear(); i = ids(); print({k: v for k, v in i.items() if k in ("lakehouse_id", "sqldb_id", "sql_database")})
    for s in ("01_tables.sql", "02_seed.sql", "04_org_map.sql"): sql_run(os.path.join(SUBS, "sql", s))
    print("sql rows", sql_run("SELECT (SELECT COUNT(*) FROM dbo.account_list), (SELECT COUNT(*) FROM dbo.sub_allocation), (SELECT COUNT(*) FROM dbo.account_map), (SELECT COUNT(*) FROM dbo.diff_reason), (SELECT COUNT(*) FROM dbo.kpi_adjust)"))


def upload_files(folder=None):
    """data/tables and data/raw -> Files/ of the lakehouse."""
    folder = folder or os.path.join(REPO, "data"); n = 0
    for d in ("tables", "raw"):
        for p in sorted(glob.glob(os.path.join(folder, d, "*.csv"))):
            b = open(p, "rb").read().replace(b"\r\n", b"\n"); u = "Files/%s/%s" % (d, os.path.basename(p)); lake("PUT", u, {"resource": "file"}); lake("PATCH", u, {"action": "append", "position": 0}, b); lake("PATCH", u, {"action": "flush", "position": len(b)}); n += 1
    lake("PUT", "Files/ledger/2026-12", {"resource": "directory"}); print("uploaded", n)


def mirrored(table, limit=300):
    """Wait until a new table of the SQL database is also in OneLake (it is copied there automatically, within a minute or so)."""
    t0 = time.time()
    while not listing("Tables/dbo/%s/_delta_log" % table, "sqldb_id"):
        if time.time() - t0 > limit: raise TimeoutError(table + " is not in OneLake")
        time.sleep(5)
    print("in OneLake:", table, "%.0fs" % (time.time() - t0))


def model():
    mirrored("kpi_adjust"); f.create(MODEL, "SemanticModel", files(MODEL + ".SemanticModel"), (DATA,), "TMDL", description="子会社の照合とPL（セッション4、5）"); _ids.clear(); print("model", ids()["model_id"])


def notebooks():
    for n in ("nb_sample_load", "nb_sample_upload", "nb_sample_setup"): f.create(n, "Notebook", files(n + ".Notebook"), (DATA,), "fabricGitSource"); print("notebook", n)
    _ids.clear()


def tables(): run_notebook("nb_sample_setup", state="tables")


def report(): f.create(REPORT, "Report", files(REPORT + ".Report"), (VIEW,), "PBIR", description="照合の一覧と子会社のPL（セッション4、5）"); print("report ok")


def copies():
    """A copy of the model and of the PL page. On the day a measure and a row are added to them, so the real ones stay as they are.
    Their first definitions are kept in Files/setup/copies.json; nb_sample_setup sends them again to go back."""
    m = files(MODEL + ".SemanticModel"); a = f.create(MODEL_COPY, "SemanticModel", m, (DATA,), "TMDL", description="計算式の変え方を見せるためのコピー（セッション4）"); _ids.clear()
    r = files(REPORT_COPY + ".Report"); b = f.create(REPORT_COPY, "Report", r, (DATA,), "PBIR", description="帳票の様式の変え方を見せるためのコピー（セッション4）")
    s = json.dumps([{"name": n, "id": i["id"], "format": k, "parts": f.parts(p)} for n, i, k, p in ((MODEL_COPY, a, "TMDL", m), (REPORT_COPY, b, "PBIR", r))]).encode("utf-8"); u = "Files/setup/copies.json"
    lake("PUT", u, {"resource": "file"}); lake("PATCH", u, {"action": "append", "position": 0}, s); lake("PATCH", u, {"action": "flush", "position": len(s)}); print("copies", refresh(model="model_copy_id"), "s")


def pipeline():
    for n, t in (("pl_sample_monthly", "連結会計のファイルの取り込みと照合"), ("pl_sample_upload", "連結会計システムに登録するファイルを作る（KPIの調整）")): f.create(n, "DataPipeline", files(n + ".DataPipeline"), (DATA,), description=t); print("pipeline", n)
    _ids.clear()


def trigger(on=False):
    """The rule "a new file under Files/ledger starts the pipeline". Off by default: on the day the pipeline is started by hand."""
    p = files("act_sample_files.Reflex"); a = '"shouldRun": false'; assert p["ReflexEntities.json"].count(a) == 1
    if on: p["ReflexEntities.json"] = p["ReflexEntities.json"].replace(a, '"shouldRun": true')
    f.create("act_sample_files", "Reflex", p, (DATA,), description="連結会計のファイルが届いたら、取り込みを動かす"); print("trigger", "on" if on else "off")


def ontology():
    """Create or update the ontology. The SQL endpoint must know the newest tables first."""
    f.call("POST", "/workspaces/%s/sqlEndpoints/%s/refreshMetadata" % (WS, ids()["endpoint_id"]), {})
    d = files(ONTO + ".Ontology"); d[".platform"] = open(os.path.join(DEFS, ONTO + ".Ontology", ".platform"), encoding="utf-8").read()
    f.create(ONTO, "Ontology", d, (DATA,), description="経営管理の用語と関係（セッション5）"); print("ontology ok")


def plan():
    """Create "変更の表" (PowerTable). Needs the id of an approved connection to the SQL database in build/connection_id.txt."""
    p = os.path.join(HERE, "connection_id.txt"); c = open(p, encoding="utf-8").read().strip() if os.path.exists(p) else ""
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", c): raise SystemExit("build/connection_id.txt に、許可された接続のIDを入れてから、もう一度動かしてください（READMEの「変更の表」）")
    ids()["connection_id"] = c; f.create(PLAN, "Plan", files(PLAN + ".Plan"), (VIEW,), description="配賦率、対応表、差の理由、KPIの調整、部門の対応表（セッション4、5）"); print("plan ok")


STEPS = {"ontology": ontology, "plan": plan, "base": base, "files": upload_files, "model": model, "notebooks": notebooks, "tables": tables, "report": report, "copies": copies, "pipeline": pipeline, "trigger": trigger, "trigger_off": trigger, "trigger_on": lambda: trigger(True)}
if __name__ == "__main__":
    for s in sys.argv[1:]: print("==", s); STEPS[s]()
