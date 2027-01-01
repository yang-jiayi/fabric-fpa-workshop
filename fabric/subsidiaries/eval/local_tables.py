# -*- coding: utf-8 -*-
"""Make the tables of the ontology on this PC, without Fabric.

The cells of the notebook nb_sample_setup that make the schemas "mart" and "onto" are run as they are. Only reading and saving are replaced:
they read data/ of this repository and keep the tables in memory. So the tables are the same as the ones in the lakehouse.

usage: python fabric/subsidiaries/eval/local_tables.py [table ...]
"""
import datetime as dt, os, re, sys, types
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
NOTEBOOK = os.path.join(REPO, "fabric", "subsidiaries", "definitions", "nb_sample_setup.Notebook", "notebook-content.py")


def cells():
    text = open(NOTEBOOK, encoding="utf-8").read()
    p = re.split(r"^# (METADATA|CELL|MARKDOWN|PARAMETERS CELL) \*{20}\n", text, flags=re.M)[1:]
    return [body for kind, body in zip(p[::2], p[1::2]) if kind == "CELL"]


def build():
    """{(schema, table): DataFrame} of everything the notebook saves when state is "tables"."""
    saved, scope = {}, {"state": "tables", "print": lambda *a, **k: None}
    fake = types.SimpleNamespace(credentials=types.SimpleNamespace(getToken=lambda *a: ""))
    first = cells()[0]
    lines = [x for x in first.split("\n") if not re.match(r"(import requests|from deltalake)", x)]
    code = "\n".join(lines).replace("import pandas as pd, pyarrow as pa, pyodbc, requests", "import pandas as pd, pyarrow as pa")
    exec(compile(code, "setup cell 1", "exec"), scope)
    scope.update(notebookutils=fake, FILES=os.path.join(REPO, "data").replace("\\", "/"), save=lambda df, schema, name, columns=None: saved.__setitem__((schema, name), df.reset_index(drop=True)) or len(df),
                 requests=types.SimpleNamespace(post=lambda *a, **k: types.SimpleNamespace(status_code="not sent")))
    for body in cells()[1:]:
        if '"onto"' in body or '"mart", "subsidiary"' in body: exec(compile(body, "setup cell", "exec"), scope)
    return saved


def onto():
    return {name: df for (schema, name), df in build().items() if schema == "onto"}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200, "display.max_colwidth", 60)
    for n, df in onto().items():
        if n in sys.argv[1:]: print("\n##", n); print(df.to_string())
        else: print(n, len(df), list(df.columns))
