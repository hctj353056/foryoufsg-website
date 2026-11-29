#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验有类型知识图谱：ID、端点、关系类型及自环。仅使用标准库。"""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent; DATA=ROOT/"数据"; GRAPH=DATA/"graph.json"; SCHEMA=DATA/"graph.schema.json"; SITE=ROOT.parent/"_site"/"data"/"v1"
def validate():
 g=json.loads(GRAPH.read_text(encoding="utf-8")); s=json.loads(SCHEMA.read_text(encoding="utf-8"))
 assert g.get("graph_id")=="FSG-KNOWLEDGE-GRAPH","graph_id 不正确"
 ids=[n["id"] for n in g["nodes"]]; eids=[e["id"] for e in g["edges"]]
 assert len(ids)==len(set(ids)),"节点 ID 重复"; assert len(eids)==len(set(eids)),"边 ID 重复"
 byid={n["id"]:n for n in g["nodes"]}; allowed=set(g["relation_types"])
 for n in g["nodes"]:
  assert n["node_type"] in g["node_types"],f"未知节点类型: {n['id']}"
  assert n["label"].strip(),f"节点标签为空: {n['id']}"
  assert n["status"] in ("provisional","reviewed","deprecated"),f"节点状态错误: {n['id']}"
 for e in g["edges"]:
  assert e["source"] in byid,f"边起点不存在: {e['id']}"
  assert e["target"] in byid,f"边终点不存在: {e['id']}"
  assert e["relation"] in allowed,f"未知关系类型: {e['id']}"
  assert e["source"]!=e["target"],f"不允许自环: {e['id']}"
 assert s.get("title")=="FSG Typed Knowledge Graph","图谱 Schema 不匹配"
 return g
def export(g):
 SITE.mkdir(parents=True,exist_ok=True)
 (SITE/"graph.json").write_text(json.dumps(g,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 (SITE/"graph.schema.json").write_text(SCHEMA.read_text(encoding="utf-8"),encoding="utf-8")
 print(f"图谱导出完成：{len(g['nodes'])} 个节点 / {len(g['edges'])} 条关系")
if __name__=="__main__":
 try:
  g=validate(); print("知识图谱校验通过")
  if "--export" in sys.argv: export(g)
 except Exception as e:
  print(f"知识图谱校验失败: {e}",file=sys.stderr); sys.exit(1)
