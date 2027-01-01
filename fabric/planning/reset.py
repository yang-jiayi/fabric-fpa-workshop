# -*- coding: utf-8 -*-
"""Put the plan 計画シート back to one of six states. Everything that was typed is dropped: the sheets get new ids, so every
input starts again from its first value (the first values of each state come from the semantic model).

s2  = セッション2の始め   間接部門 8,523 / 全社 6,060
s3  = セッション3の始め   間接部門 8,564 / 全社 6,019
dec = 12月の締めの後     間接部門 8,568 / 全社 5,982 (子会社の「今回」も反映した後)
site= 拠点の入力の後     間接部門 8,568 / 全社 5,952
budget = 年次予算の後   間接部門 8,568 / 全社 5,952 / 来年度の予算 19,150 (2ndとFinalが入った後。根拠、提出、ロックは入らない)
end = セッション3の終わり 間接部門 8,525 / 全社 5,874 (案2を反映した後)

usage: python reset.py s2|s3|dec|site|budget|end            (needs the sign-in of fabric/tools/fabapi.py)
       python reset.py --notebook           writes notebook/計画シートを元に戻す.ipynb, which does the same inside Fabric
"""
import base64, json, os, sys, tempfile, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
PLAN, MODEL, SUB = "計画シート", "sm_sample_cost_plan", "01_参加者が見る画面"
LABEL = {"s2": "セッション2の始め（間接部門 8,523、全社 6,060）", "s3": "セッション3の始め（間接部門 8,564、全社 6,019）", "dec": "12月の締めの後（間接部門 8,568、全社 5,982）", "site": "拠点の入力の後（間接部門 8,568、全社 5,952）", "budget": "年次予算の後（全社 5,952、来年度の予算 19,150）", "end": "セッション3の終わり（間接部門 8,525、全社 5,874）"}


def reset(state):
    import build_plan, fabapi as fa
    t = time.time(); out = os.path.join(tempfile.mkdtemp(), "plan"); build_plan.main(fa.find(MODEL, "SemanticModel")["id"], PLAN, out, state, str(int(t)))
    files = {os.path.relpath(os.path.join(d, n), out).replace("\\", "/"): open(os.path.join(d, n), encoding="utf-8").read() for d, _, ns in os.walk(out) for n in ns}
    fa.create(PLAN, "Plan", files, sub=(SUB,)); print("%s を「%s」に戻しました（%.0f秒）。開いている画面は、ブラウザーで読み込み直してください。" % (PLAN, LABEL[state], time.time() - t))


def notebook():
    """The same tool as a notebook. It holds the scripts, runs as the signed-in person, and never prints a token."""
    src = {n: open(p, encoding="utf-8").read() for n, p in (("build_plan.py", os.path.join(HERE, "build_plan.py")), ("plan_base.json", os.path.join(HERE, "plan_base.json")), ("reset.py", os.path.abspath(__file__)), ("fabapi.py", os.path.join(os.path.dirname(HERE), "tools", "fabapi.py")))}
    b = base64.b64encode(zlib.compress(json.dumps(src, ensure_ascii=False).encode("utf-8"), 9)).decode()
    text = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s.splitlines(True)}
    run = lambda s: {"cell_type": "code", "execution_count": None, "metadata": {"microsoft": {"language": "python", "language_group": "jupyter_python"}}, "outputs": [], "source": s.splitlines(True)}
    cells = [text("# 計画シートを元に戻す\n\n練習の後や、当日に遅れたときに使います。**計画シートに入力した内容は、すべて消えます。**\n\n1. 下のセルの `STATE` を、次の6つから選ぶ\n   - `\"s2\"`：セッション2の始め（間接部門 8,523、全社 6,060）\n   - `\"s3\"`：セッション3の始め（間接部門 8,564、全社 6,019）\n   - `\"dec\"`：12月の締めの後（間接部門 8,568、全社 5,982）\n   - `\"site\"`：拠点の入力の後（間接部門 8,568、全社 5,952）\n   - `\"budget\"`：年次予算の後（全社 5,952、来年度の予算 19,150）\n   - `\"end\"`：セッション3の終わり（間接部門 8,525、全社 5,874）\n2. セルを上から順に実行する（約4分）\n3. 計画シートを開いている人は、ブラウザーで読み込み直す\n"),
             run("STATE = \"s2\"\n"),
             run("import base64, json, os, sys, zlib\nimport notebookutils\ntry: import xxhash\nexcept ImportError: import subprocess; subprocess.run([sys.executable, \"-m\", \"pip\", \"install\", \"-q\", \"xxhash\"], check=True)\nos.environ.setdefault(\"LOCALAPPDATA\", \"/tmp\"); R = \"/tmp/sample_reset\"; os.makedirs(R, exist_ok=True)\nB = \"\"\"\n" + "\n".join(b[i:i + 200] for i in range(0, len(b), 200)) + "\n\"\"\"\nfor n, s in json.loads(zlib.decompress(base64.b64decode(\"\".join(B.split())))).items(): open(os.path.join(R, n), \"w\", encoding=\"utf-8\").write(s)\nsys.path.insert(0, R); [sys.modules.pop(m, None) for m in (\"fabapi\", \"build_plan\", \"reset\")]\nimport fabapi, reset\nfabapi.token = lambda kind=\"fabric\": notebookutils.credentials.getToken(\"pbi\")\nreset.reset(STATE)\n")]
    nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernel_info": {"name": "jupyter", "jupyter_kernel_name": "python3.11"}, "kernelspec": {"name": "jupyter", "display_name": "Jupyter"}, "language_info": {"name": "python"}, "microsoft": {"language": "python", "language_group": "jupyter_python"}}, "cells": cells}
    p = os.path.join(HERE, "notebook", "計画シートを元に戻す.ipynb"); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(nb, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); print(p, "%.0f KB" % (os.path.getsize(p) / 1024)); return p


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")  # the Japanese text must not stop it when the output goes to a file or to another command
    notebook() if "--notebook" in sys.argv else reset(sys.argv[1])
