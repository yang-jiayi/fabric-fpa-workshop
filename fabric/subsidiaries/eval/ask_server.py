# -*- coding: utf-8 -*-
"""Hand the questions to browser tabs one by one, and keep the answers of the ontology agent. Listens on this PC only (127.0.0.1), under a random path.

usage: python ask_server.py <work folder> [--questions questions.json] [--port 8941]
<work folder>/queue.json      which questions to ask: [{"label": "test1", "todo": [["A1", 1], ["A1", 2]]}] = question, run. It may be changed while this runs
<work folder>/<label>.jsonl   one answer per line: label, id, run, question, answer, steps (the text of "Reasoning", with the queries), seconds, at. score.py reads it
The questions file is {"questions": [{"id": "A1", "question": "..."}]}. The tabs run ask.js. A question that has an answer is not asked again.
Keep the work folder outside the repository: "steps" has the addresses of the workspace.
"""
import argparse, html, http.server, json, os, secrets, threading, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
WAIT = 280  # seconds until a question that was handed out, but has no answer, is handed out again
LOCK, given = threading.Lock(), {}


def lines(path):
    return [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()] if os.path.exists(path) else []


def pick(work, questions):
    """The next question without an answer, and how many are left."""
    book = {q["id"]: q["question"] for q in json.load(open(questions, encoding="utf-8"))["questions"]}; first, left = None, 0
    for job in json.load(open(os.path.join(work, "queue.json"), encoding="utf-8")):
        done = {(x["id"], x["run"]) for x in lines(os.path.join(work, job["label"] + ".jsonl"))}
        for q, run in job["todo"]:
            if (q, run) in done: continue
            left += 1; key = (job["label"], q, run)
            if first is None and time.time() - given.get(key, 0) > WAIT: given[key] = time.time(); first = key + (book[q],)
    return first or ("", "", "", ""), left


def handler(key, work, questions):
    class H(http.server.BaseHTTPRequestHandler):
        def page(self, body, code=200):
            b = ("<!doctype html><meta charset=utf-8><title>queue</title>" + body).encode(); self.send_response(code)
            for k, v in (("Content-Type", "text/html; charset=utf-8"), ("Cache-Control", "no-store"), ("Content-Length", str(len(b)))): self.send_header(k, v)
            self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.path == f"/{key}/form": return self.page("<form method=post action=save accept-charset=utf-8><textarea id=t name=t rows=20 cols=100></textarea><button id=s>save</button></form>")
            if self.path != f"/{key}/next": return self.page("no", 404)
            with LOCK: (label, q, run, text), left = pick(work, questions)
            self.page(f"<p id=id>{html.escape(q)}</p><p id=run>{run}</p><p id=label>{html.escape(label)}</p><p id=left>{left}</p><pre id=q>{html.escape(text)}</pre>")

        def do_POST(self):
            if self.path != f"/{key}/save": return self.page("no", 404)
            v = json.loads(urllib.parse.parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())["t"][0]); v["at"] = time.strftime("%Y-%m-%d %H:%M:%S"); ok = v["id"] and v.get("answer", "").strip()
            with LOCK, open(os.path.join(work, (os.path.basename(v["label"]) if ok else "failed") + ".jsonl"), "a", encoding="utf-8", newline="\n") as f: f.write(json.dumps(v, ensure_ascii=False) + "\n")
            self.page(f"<p id=ok>saved {html.escape(v['id'])}</p>")

        def log_message(self, *a): pass
    return H


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("work"); a.add_argument("--questions", default=os.path.join(HERE, "questions.json")); a.add_argument("--port", type=int, default=8941); o = a.parse_args(); key = secrets.token_hex(8)
    print(f"http://127.0.0.1:{o.port}/{key}/", flush=True); http.server.ThreadingHTTPServer(("127.0.0.1", o.port), handler(key, o.work, o.questions)).serve_forever()
