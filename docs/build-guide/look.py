# -*- coding: utf-8 -*-
"""画面の見出しの色とアイコン。色の役割は、READMEの図と同じ。

mint（緑）＝計画を集める、gold（黄）＝照合、説明、注意、lime（黄緑）＝人が直す（変更の表）、sky（青）＝Ontology
アイコンは、その手順で作るもの。作るものがない画面には、話の中心になる製品を1つ置く。名前は parts.ICONS から出る。
"""
CHAPTER = {"はじめに": "mint", "1": "mint", "2": "gold", "3": "mint", "4": "mint", "5": "gold", "6": "lime", "7": "sky", "8": "gold", "9": "gold", "10": "gold", "付録": "mint"}
TONE = {   # 章と違う色にする画面（付録は、話の中心で決める）
    "a-sql": "lime", "a-tables": "lime", "a-answers": "lime", "a-model2": "gold", "a-copy": "gold", "a-recon": "gold", "a-load": "gold", "a-change": "gold", "a-times": "gold", "a-participants": "gold", "a-rights": "gold", "a-trouble": "gold", "a-rebuild": "gold",
    "a-props1": "sky", "a-props2": "sky", "a-relations": "sky", "a-synonyms": "sky", "a-rules": "sky", "a-rules2": "sky", "a-tuning": "sky", "a-asking": "sky"}
ICON = {
    "howto": "fabric", "arch": "fabric", "suit": "plan", "items": "fabric", "order": "notebook", "capacity": "fabric", "tenant": "fabric", "workspaces": "workspace", "accounts": "workspace", "values": "workspace", "howrun": "notebook",
    "s1": "", "s2": "workspace folder", "s3": "lakehouse sql_database", "s4": "lakehouse", "s5": "semantic_model", "s6": "plan", "s6-links": "plan", "s6-check": "plan", "s7": "report",
    "s8": "semantic_model", "s9": "notebook lakehouse", "s10": "report semantic_model", "s11": "pipeline real_time_intelligence", "s11-check": "report", "s12": "plan sql_database", "s12-make": "plan", "s12-use": "plan report", "s12-kpi": "plan pipeline",
    "onto-why": "ontology", "onto-layers": "ontology lakehouse", "onto-graph": "ontology", "onto-paths": "ontology", "onto-tables": "ontology lakehouse", "s13": "ontology", "onto-rules": "ontology", "onto-ask": "ontology", "onto-evidence": "ontology", "onto-measure": "ontology", "onto-tune": "ontology", "onto-score": "ontology", "onto-limits": "ontology",
    "s14": "notebook", "s15": "notebook", "fit": "fabric", "add-company": "lakehouse", "org-change": "plan sql_database", "onto-grow": "ontology", "types": "fabric", "prod": "fabric", "expected": "fabric", "before-open": "fabric",
    "a-suit": "plan", "a-sheets1": "plan", "a-budget": "plan", "a-sheets2": "plan", "a-sheets3": "plan", "a-model1": "semantic_model", "a-model2": "semantic_model", "a-sql": "sql_database", "a-tables": "plan", "a-answers": "plan", "a-copy": "semantic_model report", "a-recon": "report", "a-load": "notebook", "a-change": "fabric",
    "a-props1": "ontology", "a-props2": "ontology", "a-relations": "ontology", "a-synonyms": "ontology", "a-rules": "ontology", "a-rules2": "ontology", "a-tuning": "ontology", "a-asking": "ontology",
    "a-times": "fabric", "a-participants": "workspace", "a-rights": "workspace", "a-notebook": "notebook", "a-pc": "fabric", "a-commands": "notebook", "a-trouble": "fabric", "a-rebuild": "folder", "a-files": "fabric", "a-words": "fabric", "a-links": "fabric"}


def tone(id, chapter): return TONE.get(id) or CHAPTER[chapter.split("　")[0]]
