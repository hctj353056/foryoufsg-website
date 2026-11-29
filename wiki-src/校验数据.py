#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验知识登记簿，并在静态站点中导出机器可读 JSON。仅使用 Python 标准库。"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "数据"
REGISTRY = DATA / "registry.json"
SCHEMA = DATA / "registry.schema.json"
SITE = ROOT.parent / "_site" / "data" / "v1"

PATTERNS = {
    "entries": r"FSG-ENTRY-[0-9]{6}",
    "concepts": r"FSG-CONCEPT-[0-9]{6}",
    "expressions": r"FSG-EXPR-[0-9]{6}",
    "relations": r"FSG-REL-[0-9]{6}",
    "tokenizer_profiles": r"FSG-TOKENIZER-[A-Z0-9._-]+",
    "token_mappings": r"FSG-TOKMAP-[A-Z0-9._-]+",
}

def fail(message):
    raise ValueError(message)

def unique_ids(items, label):
    seen = set()
    pattern = PATTERNS[label]
    for item in items:
        value = item.get("id")
        if not value or not re.fullmatch(pattern, value):
            fail(f"{label}: id 缺失或格式错误: {value}")
        if value in seen:
            fail(f"{label}: id 重复: {value}")
        seen.add(value)
    return seen

def validate():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    if data.get("registry_id") != "FSG-KNOWLEDGE-REGISTRY":
        fail("registry_id 不正确")
    if data.get("schema_version") != schema.get("properties", {}).get("schema_version", {}).get("const"):
        fail("schema_version 与 JSON Schema 不一致")
    collections = list(PATTERNS)
    for name in collections:
        if not isinstance(data.get(name), list):
            fail(f"{name} 必须是数组")

    entry_ids = unique_ids(data["entries"], "entries")
    concept_ids = unique_ids(data["concepts"], "concepts")
    expression_ids = unique_ids(data["expressions"], "expressions")
    unique_ids(data["relations"], "relations")
    tokenizer_ids = unique_ids(data["tokenizer_profiles"], "tokenizer_profiles")
    unique_ids(data["token_mappings"], "token_mappings")

    entry_by_id = {x["id"]: x for x in data["entries"]}
    for entry in data["entries"]:
        if entry.get("concept_id") not in concept_ids:
            fail(f"entry {entry['id']} 引用了不存在的 concept")
        relpath = Path(entry.get("path", ""))
        if relpath.is_absolute() or ".." in relpath.parts:
            fail(f"entry {entry['id']} 的 path 不允许绝对路径或上级目录")
        source = ROOT / "内容" / relpath
        if not source.is_file():
            fail(f"entry {entry['id']} 的 Markdown 源文件不存在: {source}")

    for concept in data["concepts"]:
        if concept.get("source_entry_id") not in entry_ids:
            fail(f"concept {concept['id']} 引用了不存在的 entry")

    for expression in data["expressions"]:
        source_id = expression.get("source_entry_id")
        if source_id not in entry_ids:
            fail(f"expression {expression['id']} 引用了不存在的 entry")
        if not expression.get("surface_form") or not expression.get("language"):
            fail(f"expression {expression['id']} 缺少 surface_form/language")

    all_ids = entry_ids | concept_ids | expression_ids
    for relation in data["relations"]:
        if relation.get("subject_id") not in all_ids or relation.get("object_id") not in all_ids:
            fail(f"relation {relation['id']} 引用了不存在的实体")
        if relation.get("source_entry_id") not in entry_ids:
            fail(f"relation {relation['id']} 缺少有效来源 entry")
        if relation.get("predicate") == "denotes":
            if relation["subject_id"] not in expression_ids or relation["object_id"] not in concept_ids:
                fail(f"denotes 关系必须是 expression -> concept: {relation['id']}")
            expression = next(x for x in data["expressions"] if x["id"] == relation["subject_id"])
            if entry_by_id[expression["source_entry_id"]]["concept_id"] != relation["object_id"]:
                fail(f"denotes 关系与表达来源条目的 concept_id 不一致: {relation['id']}")

    for profile in data["tokenizer_profiles"]:
        for field in ("provider", "tokenizer_name", "tokenizer_version"):
            if not profile.get(field):
                fail(f"tokenizer profile {profile['id']} 缺少 {field}")

    for mapping in data["token_mappings"]:
        if mapping.get("tokenizer_profile_id") not in tokenizer_ids:
            fail(f"token mapping {mapping['id']} 引用了不存在的 tokenizer profile")
        if mapping.get("expression_id") not in expression_ids:
            fail(f"token mapping {mapping['id']} 引用了不存在的 expression")
        ids = mapping.get("token_ids")
        if not isinstance(ids, list) or not ids or any(type(x) is not int or x < 0 for x in ids):
            fail(f"token mapping {mapping['id']} 的 token_ids 必须是非负整数数组")
        for optional in ("token_strings", "token_spans"):
            values = mapping.get(optional)
            if values is not None and len(values) != len(ids):
                fail(f"token mapping {mapping['id']} 的 {optional} 长度必须与 token_ids 一致")
        span = mapping.get("target_span", {})
        text = mapping.get("normalized_text", "")
        start, end = span.get("start", -1), span.get("end", -1)
        if not (0 <= start <= end <= len(text)):
            fail(f"token mapping {mapping['id']} 的 target_span 越界")
        if text[start:end] != mapping.get("matched_surface"):
            fail(f"token mapping {mapping['id']} 的 matched_surface 与 target_span 不一致")
        if mapping.get("round_trip_exact") and mapping.get("decoded_text") != text:
            fail(f"token mapping {mapping['id']} 声称可往返，但 decoded_text 不匹配")
        if mapping.get("status") == "verified":
            if not mapping.get("round_trip_exact") or not mapping.get("evidence", "").strip():
                fail(f"token mapping {mapping['id']} 未提供可复核的往返验证证据")
    return data

def export(data):
    SITE.mkdir(parents=True, exist_ok=True)
    files = {
        "registry.json": data,
        "entries.json": data["entries"],
        "concepts.json": data["concepts"],
        "expressions.json": data["expressions"],
        "relations.json": data["relations"],
        "tokenizers.json": data["tokenizer_profiles"],
        "token-mappings.json": data["token_mappings"],
        "schema.json": json.loads(SCHEMA.read_text(encoding="utf-8")),
    }
    for name, value in files.items():
        (SITE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "registry_id": data["registry_id"],
        "schema_version": data["schema_version"],
        "dataset_version": data["dataset_version"],
        "counts": {name: len(data[name]) for name in ("entries", "concepts", "expressions", "relations", "tokenizer_profiles", "token_mappings")},
        "files": {name: f"./{name}" for name in files},
    }
    (SITE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已导出 {SITE}: {manifest['counts']}")

def main():
    try:
        data = validate()
        print("知识登记簿校验通过")
        if "--export" in sys.argv:
            export(data)
        return 0
    except Exception as exc:
        print(f"知识登记簿校验失败: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
