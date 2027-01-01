# -*- coding: utf-8 -*-
"""Small client for the Fabric build of the workshop.

Uses the sign-in that the user completed once (cache name below). It never opens a sign-in page and never prints a token.
Only the folder FOLDER_PATH of the workspace WORKSPACE (both below) is in scope; create() always writes there.
"""
import base64, glob, importlib.util, json, os, re, time
import requests
from azure.identity import AuthenticationRecord, InteractiveBrowserCredential, TokenCachePersistenceOptions

# Values of your own environment. Replace each 〈…〉; nothing is sent to Fabric while one of them is left (see need_values below).
TENANT = "〈テナントのID〉"
WORKSPACE = "〈ワークスペースのID〉"
FOLDER_PATH = ("Fabric Plan", "Workshop")   # make these two folders on the screen first, or write the names of yours
CACHE = "sample-fabric-build"
RECORD = os.path.join(os.environ["LOCALAPPDATA"], "sample-fabric-build", "auth-record.json")
FABRIC, POWERBI = "https://api.fabric.microsoft.com/v1", "https://api.powerbi.com/v1.0/myorg"
SCOPE = {"fabric": "https://api.fabric.microsoft.com/.default", "powerbi": "https://analysis.windows.net/powerbi/api/.default",
         "onelake": "https://storage.azure.com/.default", "sql": "https://database.windows.net/.default"}
_cred, _ready = None, False
PC = importlib.util.find_spec("notebookutils") is None   # a Fabric notebook uses the identity of the person who runs it, so it needs no TENANT
VALUES = (("tools/fabapi.py", "TENANT", "テナントのID", "Microsoft Entra管理センターの「概要」にある「テナントID」。PCから動かすときだけ使う"),
          ("tools/fabapi.py", "WORKSPACE", "ワークスペースのID", "ワークスペースを画面で開いたときのURLの、groups/ の後ろの36文字"),
          ("planning/build_plan.py", "WORKSPACE", "ワークスペースのID", "fabapi.py と同じ値"),
          ("planning/build_plan.py", "semanticModelWorkspaceName", "ワークスペースの名前", "画面の表示どおり"),
          ("subsidiaries/build/plan_def.py", "workspaceName", "ワークスペースの名前", "画面の表示どおり。書きかえた後に、python fabric/subsidiaries/build/plan_def.py を動かす"))


def need_values():
    """Stop before anything is sent to Fabric when a value of the environment is still a mark 〈…〉. Says for all of them: which file, which name, what to put in, where to find it."""
    global _ready
    if _ready: return
    here, left = os.path.dirname(os.path.abspath(__file__)), []; fabric = os.path.dirname(here); read = lambda p: open(p, encoding="utf-8").read()
    for file, name, what, where in VALUES:
        p = os.path.join(fabric, *file.split("/"))
        if not os.path.exists(p): p = os.path.join(here, os.path.basename(file))   # the notebook that puts the sheets back keeps its scripts in one folder
        if (PC or name != "TENANT") and os.path.exists(p) and re.search(name + r'"?\s*[=:]\s*"\s*〈', read(p)): left.append("  fabric/%s の %s に、%s（%s）" % (file, name, what, where))
    if not any("plan_def.py" in x for x in left) and any('"workspaceName": "〈' in read(p) for p in glob.glob(os.path.join(fabric, "subsidiaries", "definitions", "変更の表.Plan", "**", "source.json"), recursive=True)):
        left.append("  「変更の表」の定義に、ワークスペースの名前（python fabric/subsidiaries/build/plan_def.py を動かすと入る）")
    if left: raise SystemExit("Fabricにつなぐ前に、止めました。次の値を入れてから、もう一度動かしてください。\n" + "\n".join(left) + "\n入れ方は、docs/build-guide/index.html の「環境ごとに変わる値」にあります。")
    _ready = True


def token(kind="fabric"):
    """Raises if the user has to sign in again. In that case stop and report it; do not open another sign-in."""
    global _cred
    need_values()
    if _cred is None:
        rec = AuthenticationRecord.deserialize(open(RECORD, encoding="utf-8").read())
        _cred = InteractiveBrowserCredential(tenant_id=TENANT, authentication_record=rec, disable_automatic_authentication=True, cache_persistence_options=TokenCachePersistenceOptions(name=CACHE))
    return _cred.get_token(SCOPE[kind]).token


def call(method, url, body=None, params=None, kind="fabric", wait=True, timeout=900):
    """REST call with throttling and long-running-operation handling. Returns the JSON result (or None).
    A passing server error is tried again only for calls that read. A call that creates something is not repeated: it could create it twice."""
    need_values()
    if not url.startswith("http"): url = (FABRIC if kind == "fabric" else POWERBI) + url
    reads = method == "GET" or url.endswith(("/executeQueries", "/getDefinition"))
    for n in range(8):
        r = requests.request(method, url, headers={"Authorization": "Bearer " + token(kind)}, json=body, params=params, timeout=120)
        if r.status_code == 429: time.sleep(int(r.headers.get("Retry-After", 20)))
        elif reads and r.status_code in (500, 502, 503, 504) and n < 4: time.sleep(3 * (n + 1))
        else: break
    if r.status_code >= 400: raise RuntimeError("%s %s -> %s %s" % (method, url, r.status_code, r.text[:1500]))
    if r.status_code != 202 or not wait: return r.json() if r.content else None
    loc, start = r.headers.get("Location"), time.time()
    while loc and time.time() - start < timeout:
        time.sleep(min(int(r.headers.get("Retry-After", 5)), 15)); r = requests.get(loc, headers={"Authorization": "Bearer " + token(kind)}, timeout=120)
        s = r.json() if r.ok and r.content else {}; state = s.get("status")
        if state == "Failed": raise RuntimeError("operation failed: " + json.dumps(s, ensure_ascii=False)[:1500])
        if state == "Succeeded":
            g = requests.get(loc.rstrip("/") + "/result", headers={"Authorization": "Bearer " + token(kind)}, timeout=120); return g.json() if g.ok and g.content else s
        if state is None and r.status_code == 200: return s
    raise TimeoutError(url)


def pages(path, key="value", **params):
    out, url = [], path
    while url:
        r = call("GET", url, params=params or None); out += r.get(key, []); url, params = r.get("continuationUri"), {}
    return out


def folders(): return pages("/workspaces/%s/folders" % WORKSPACE, recursive="true")


def folder(*sub):
    """Folder id for FOLDER_PATH plus optional subfolder names. The path must exist (create subfolders with make_folder)."""
    parent, fs = None, folders()
    for name in FOLDER_PATH + sub:
        hit = [f for f in fs if f["displayName"] == name and f.get("parentFolderId") == parent]
        if len(hit) != 1: raise LookupError("folder %r under %r: %d matches" % (name, parent, len(hit)))
        parent = hit[0]["id"]
    return parent


def make_folder(name, *under):
    try: return folder(*under, name)
    except LookupError: return call("POST", "/workspaces/%s/folders" % WORKSPACE, {"displayName": name, "parentFolderId": folder(*under)})["id"]


def items(all_types=True):
    """Items inside our folder tree only."""
    root, fs = folder(), folders(); ours = {root}
    for _ in fs: ours |= {f["id"] for f in fs if f.get("parentFolderId") in ours}
    return [i for i in pages("/workspaces/%s/items" % WORKSPACE) if i.get("folderId") in ours]


def find(name, type_):
    hit = [i for i in items() if i["displayName"] == name and i["type"] == type_]; return hit[0] if hit else None


def parts(files):
    """{'path': bytes | str | dict} -> definition parts"""
    enc = lambda v: v if isinstance(v, bytes) else (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=2)).encode("utf-8")
    return [{"path": p, "payload": base64.b64encode(enc(v)).decode(), "payloadType": "InlineBase64"} for p, v in files.items()]


def create(name, type_, files=None, sub=(), fmt=None, extra=None, description=None):
    """Create an item in our folder; if the same name and type exist there, update its definition instead."""
    old = find(name, type_); d = {"parts": parts(files), **({"format": fmt} if fmt else {})} if files else None
    if old:
        if d: call("POST", "/workspaces/%s/items/%s/updateDefinition" % (WORKSPACE, old["id"]), {"definition": d})
        return old
    body = {"displayName": name, "type": type_, "folderId": folder(*sub), **({"description": description} if description else {}), **({"definition": d} if d else {}), **(extra or {})}
    made = call("POST", "/workspaces/%s/items" % WORKSPACE, body); return made if made and made.get("id") else find(name, type_)


def definition(item_id, fmt=None):
    """{'path': bytes} of an item"""
    r = call("POST", "/workspaces/%s/items/%s/getDefinition" % (WORKSPACE, item_id), params={"format": fmt} if fmt else None)
    return {p["path"]: base64.b64decode(p["payload"]) for p in r["definition"]["parts"]}


def upload(lakehouse_id, local, remote):
    """Upload one local file to Files/<remote> of the lakehouse."""
    need_values(); u = "https://onelake.dfs.fabric.microsoft.com/%s/%s/Files/%s" % (WORKSPACE, lakehouse_id, remote); h = {"Authorization": "Bearer " + token("onelake")}; b = open(local, "rb").read()
    for m, p, data in (("PUT", {"resource": "file"}, None), ("PATCH", {"action": "append", "position": 0}, b), ("PATCH", {"action": "flush", "position": len(b)}, None)):
        r = requests.request(m, u, headers=h, params=p, data=data, timeout=300)
        if r.status_code >= 400: raise RuntimeError("%s %s -> %s %s" % (m, remote, r.status_code, r.text[:500]))


def dax(model_id, query, impersonate=None):
    """Run DAX against a semantic model; list of row dicts."""
    r = call("POST", "/groups/%s/datasets/%s/executeQueries" % (WORKSPACE, model_id), {"queries": [{"query": query}], "serializerSettings": {"includeNulls": True}, **({"impersonatedUserName": impersonate} if impersonate else {})}, kind="powerbi")
    return r["results"][0]["tables"][0]["rows"]


if __name__ == "__main__":
    w = call("GET", "/workspaces/" + WORKSPACE); print("workspace:", w["displayName"].strip(), "| capacity:", w.get("capacityId"), "|", w.get("capacityAssignmentProgress"), "|", w.get("capacityRegion"))
    print("folder:", " / ".join(FOLDER_PATH), folder()); print("items:", [(i["type"], i["displayName"]) for i in items()])
