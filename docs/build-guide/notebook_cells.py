# -*- coding: utf-8 -*-
"""PCにあるスクリプト、定義、データを、Fabricのノートブックに貼り付ける文字に変える。

usage: python docs/build-guide/notebook_cells.py <出力先のフォルダー> [1つのセルの文字数。既定は200000]

cell_01.txt から順に、1つずつセルに貼って実行する。最後のセルを実行すると、同じファイルがノートブックの中にでき、run("base") のように手順を動かせる。
書きかえたIDやアドレスが中に入るので、できた文字は、人に渡さず、リポジトリにも入れない。使い終わったら消す。
"""
import base64, glob, hashlib, io, os, re, sys, tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WANT = ["data/scene.json", "data/tables/*.csv", "data/raw/*.csv", "fabric/tools/fabapi.py", "fabric/planning/*.py", "fabric/planning/plan_base.json", "fabric/subsidiaries/build/*.py", "fabric/subsidiaries/build/connection_id.txt", "fabric/subsidiaries/sql/*.sql", "fabric/subsidiaries/definitions/**/*", "fabric/subsidiaries/definitions/*/.platform", "docs/build-guide/steps.py"]
PART = '''open("/tmp/sample_cell_%02d.txt", "w").write("""
%s
"""); print("%d / %d")
'''
LAST = '''import base64, glob, hashlib, io, os, shutil, subprocess, sys, tarfile
R = "/tmp/sample"; names = ["/tmp/sample_cell_%%02d.txt" %% i for i in range(1, %d + 1)]
b = base64.b64decode("".join("".join(open(p).read().split()) for p in names))
assert hashlib.sha256(b).hexdigest() == "%s", "貼り付けた文字が、もとと違います。cell_01 から貼り直してください"
shutil.rmtree(R, ignore_errors=True); tarfile.open(fileobj=io.BytesIO(b), mode="r:xz").extractall(R, filter="data")
try: import xxhash
except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "xxhash"], check=True)
sys.path.insert(0, R + "/docs/build-guide"); [sys.modules.pop(m, None) for m in ("steps", "deploy", "check", "measure", "fabapi", "build_model", "deploy_model", "build_plan", "build_report", "reset")]
from steps import run
import check, measure
print("準備ができました。run(\\"show\\") から始めてください")
'''


def pack():
    """(圧縮した中身, ファイルの一覧)。同じファイルからは、いつも同じ中身になる"""
    files = sorted({p for w in WANT for p in glob.glob(os.path.join(ROOT, *w.split("/")), recursive=True) if os.path.isfile(p)}); o = io.BytesIO()
    with tarfile.open(fileobj=o, mode="w:xz") as t:
        for p in files:
            b = open(p, "rb").read().replace(b"\r\n", b"\n"); i = tarfile.TarInfo(os.path.relpath(p, ROOT).replace(os.sep, "/")); i.size = len(b); t.addfile(i, io.BytesIO(b))
    return o.getvalue(), files


def cells(size=200000):
    b, files = pack(); s = base64.b64encode(b).decode(); chunks = [s[i:i + size] for i in range(0, len(s), size)]; n = len(chunks)
    lines = lambda c: "\n".join(c[i:i + 400] for i in range(0, len(c), 400))
    return [PART % (i, lines(c), i, n) for i, c in enumerate(chunks, 1)] + [LAST % (n, hashlib.sha256(b).hexdigest())], files


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")     # 出力をファイルやほかのコマンドに渡したとき、文字コードの違いで止まらないようにする
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    out = sys.argv[1]; real = lambda p: os.path.normcase(os.path.realpath(p)) + os.sep
    if real(out).startswith(real(ROOT)): raise SystemExit("出力先は、リポジトリの外にしてください（IDが入るため）")
    texts, files = cells(*map(int, sys.argv[2:3])); left = []
    for p in files:
        r = os.path.relpath(p, ROOT).replace(os.sep, "/")
        if r.endswith((".py", ".json")) and re.search(r'"〈ワークスペースの(ID|名前)〉"', open(p, encoding="utf-8").read()): left.append("  fabric/subsidiaries/build/plan_def.py（書きかえた後に、動かす）" if "/変更の表.Plan/" in r or r.endswith("/plan_def.py") else "  " + r)
    if left: raise SystemExit("セルを作る前に、止めました。次のファイルの 〈ワークスペースのID〉 と 〈ワークスペースの名前〉 を、自分の環境の値に書きかえてください。\n" + "\n".join(dict.fromkeys(left)) + "\n入れ方は、docs/build-guide/index.html の「環境ごとに変わる値」にあります。")
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "cell_*.txt")): os.remove(f)
    for i, t in enumerate(texts, 1): open(os.path.join(out, "cell_%02d.txt" % i), "w", encoding="utf-8", newline="\n").write(t)
    print("%d個のファイルを、%d個のセルにしました（合わせて%d文字）: %s" % (len(files), len(texts), sum(map(len, texts)), out))
