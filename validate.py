"""Audit CodeDiT-Bench tasks, asset SHA-256 integrity, contrast pairs, and physics GT.

Checks:
1. JSON Schema compliance for tasks (schema/task.schema.json) & assets/registry.json (schema/asset.schema.json)
2. Asset file existence & exact SHA-256 integrity + valid task `asset_ids` references
3. Prompt neutrality linter (zero tool/model-leaking words in instructions)
4. Near-duplicate detection across turn-1 instructions within each split (Jaccard < 0.60)
5. Rubric coverage (>= 5 atomic binary rubrics per turn) + multi-turn preserve checks
6. Dynamic physics ground-truth consistency against eval/physics_gt.py (< 1% error)
7. Public manifest.jsonl parity & anti-leakage + v1 contrast_pairs.json integrity

Usage:
  python validate.py [--split v0|v1|all]
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import pathlib
import re
import sys

import jsonschema

sys.path.insert(0, str(pathlib.Path(__file__).parent / "eval"))
import physics_gt as P  # noqa: E402

ROOT = pathlib.Path(__file__).parent
FORBIDDEN_TOOL_WORDS = re.compile(
    r"\b(manim|blender|three\.?js|remotion|dit|controlnet|h3|cogvideox|wan|veo|seedance|omniweaving|videococo|codev)\b",
    re.IGNORECASE,
)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _tokens(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def validate_assets(asset_schema: dict, errors: list[str]) -> set[str]:
    reg_path = ROOT / "assets" / "registry.json"
    if not reg_path.exists():
        errors.append("missing assets/registry.json")
        return set()
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    for e in jsonschema.Draft7Validator(asset_schema).iter_errors(reg):
        errors.append(f"assets/registry.json: {'/'.join(map(str, e.absolute_path))}: {e.message}")

    known_ids: set[str] = set()
    for item in reg.get("assets", []):
        aid = item["asset_id"]
        if aid in known_ids:
            errors.append(f"assets/registry.json: duplicate asset_id {aid}")
        known_ids.add(aid)
        fpath = ROOT / item["path"]
        if not fpath.exists():
            errors.append(f"assets/registry.json: missing file for {aid}: {item['path']}")
        elif "sha256" in item:
            actual = sha256_file(fpath)
            if actual != item["sha256"]:
                errors.append(f"assets/registry.json: sha256 mismatch for {aid}: got {actual[:12]} want {item['sha256'][:12]}")
    return known_ids


def _check_physics_rel(name: str, got: float, want: float, errors: list[str], rel: float = 0.01) -> None:
    if abs(got - want) / max(1e-9, abs(want)) > rel:
        errors.append(f"physics mismatch {name}: simulator={got:.4f} task={want} (rel>{rel})")
    else:
        print(f"  ok  {name}: simulator={got:.4f} task={want}")


def _verify_task_physics(t: dict, errors: list[str]) -> None:
    pref = t.get("physics_ref")
    if not pref:
        return
    tid = t["task_id"]
    model, params = pref["model"], pref["params"]
    all_cons = [c for tr in t["turns"] for c in tr["constraints"]]

    if model == "incline":
        sim = P.incline(**params)
        for c in all_cons:
            if c["type"] == "physics_quantity" and "value_m_s2" in c["spec"]:
                _check_physics_rel(f"{tid}.a", sim["a"], c["spec"]["value_m_s2"], errors)
    elif model == "projectile":
        sim = P.projectile(**params)
        for c in all_cons:
            if c["type"] == "physics_quantity" and c["spec"].get("quantity") == "apex_height_m":
                _check_physics_rel(f"{tid}.apex", sim["apex"], c["spec"]["value"], errors)
            elif c["type"] == "physics_quantity" and c["spec"].get("quantity") == "range_m":
                _check_physics_rel(f"{tid}.range", sim["range"], c["spec"]["value"], errors)
    elif model == "pendulum":
        sim = P.pendulum(**params)
        for c in all_cons:
            if c["type"] == "physics_quantity" and c["spec"].get("quantity") == "period_s":
                _check_physics_rel(f"{tid}.period", sim["period"], c["spec"]["value"], errors)
    elif model == "elastic_collision_1d":
        sim = P.elastic_collision_1d(**params)
        for c in all_cons:
            if c["type"] == "physics_quantity" and "v2_after" in c["spec"]:
                _check_physics_rel(f"{tid}.v1_after", sim["v1_after"], c["spec"]["v1_after"], errors)
                _check_physics_rel(f"{tid}.v2_after", sim["v2_after"], c["spec"]["v2_after"], errors)
    elif model == "bounce":
        sim = P.bounce(**params)
        for c in all_cons:
            if c["type"] == "physics_quantity" and c["spec"].get("quantity") == "rebound_height_ratio":
                _check_physics_rel(f"{tid}.rebound_ratio", sim["rebound_ratio"], c["spec"]["value"], errors)


def validate_split(split: str, task_schema: dict, known_assets: set[str], errors: list[str]) -> None:
    split_dir = ROOT / "tasks" / split
    files = sorted(split_dir.glob("R*.json"))
    if not files:
        errors.append(f"{split}: no R*.json task files found")
        return

    print(f"\n=== Validating split '{split}' ({len(files)} files) ===")
    by: dict[str, dict] = {}
    for f in files:
        t = json.loads(f.read_text(encoding="utf-8"))
        for e in jsonschema.Draft7Validator(task_schema).iter_errors(t):
            errors.append(f"{split}/{f.name}: schema: {'/'.join(map(str, e.absolute_path))}: {e.message}")
        tid = t["task_id"]
        if tid in by:
            errors.append(f"{split}/{f.name}: duplicate task_id {tid}")
        by[tid] = t
        if f.stem != tid:
            errors.append(f"{split}/{f.name}: filename != task_id")
        if t["axes"]["edit_turns"] != len(t["turns"]):
            errors.append(f"{split}/{f.name}: axes.edit_turns ({t['axes']['edit_turns']}) != len(turns) ({len(t['turns'])})")
        for aid in t.get("asset_ids", []):
            if aid not in known_assets:
                errors.append(f"{split}/{f.name}: unknown asset_id '{aid}' not in assets/registry.json")
        ts = [x["turn_id"] for x in t["turns"]]
        if ts != list(range(1, len(ts) + 1)):
            errors.append(f"{split}/{f.name}: turn ids must be 1..n")
        for tr in t["turns"]:
            m = FORBIDDEN_TOOL_WORDS.search(tr["instruction"])
            if m:
                errors.append(f"{split}/{f.name} turn {tr['turn_id']}: tool-leaking word '{m.group(0)}' in instruction")
            if len(tr.get("rubrics", [])) < 5:
                errors.append(f"{split}/{f.name} turn {tr['turn_id']}: needs >=5 atomic rubrics")
        for tr in t["turns"][1:]:
            if not tr.get("preserve"):
                errors.append(f"{split}/{f.name}: turn {tr['turn_id']} needs 'preserve' list")
            if not any(c["type"] == "preserve_region" for c in tr["constraints"]):
                errors.append(f"{split}/{f.name}: turn {tr['turn_id']} needs a preserve_region constraint")
        if t["subtask"] == "R3c_local_coupled_edit" and len(t["turns"]) < 2:
            errors.append(f"{split}/{f.name}: R3c task needs >=2 turns")
        _verify_task_physics(t, errors)

    # Near-duplicate check across turn-1 instructions
    tids = sorted(by.keys())
    max_jac = 0.0
    for i in range(len(tids)):
        for j in range(i + 1, len(tids)):
            a, b = _tokens(by[tids[i]]["turns"][0]["instruction"]), _tokens(by[tids[j]]["turns"][0]["instruction"])
            jac = len(a & b) / max(1, len(a | b))
            max_jac = max(max_jac, jac)
            if jac >= 0.60:
                errors.append(f"{split}: near-duplicate instructions ({jac:.2f}): {tids[i]} vs {tids[j]}")

    # Manifest check
    manifest = split_dir / "manifest.jsonl"
    if not manifest.exists():
        errors.append(f"{split}: missing manifest.jsonl")
    else:
        mlines = [json.loads(line) for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(mlines) != len(files):
            errors.append(f"{split}: manifest lines ({len(mlines)}) != task files ({len(files)})")
        for m in mlines:
            if any(k in m for k in ("hypothesis", "frontier_failure_analysis", "physics_ref")):
                errors.append(f"{split}: manifest leaks internal GT fields in {m.get('task_id')}")

    # Strict zero-leakage public manifest check (generator-facing contract)
    leak_keys = (
        "regime",
        "subtask",
        "axes",
        "metrics",
        "constraints",
        "rubrics",
        "physics_ref",
        "frontier_failure_analysis",
        "hypothesis",
    )
    pub_manifest = split_dir / "manifest_public.jsonl"
    if not pub_manifest.exists():
        errors.append(f"{split}: missing manifest_public.jsonl (run scripts/build_public_manifests.py)")
    else:
        plines = [json.loads(line) for line in pub_manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(plines) != len(files):
            errors.append(f"{split}: manifest_public lines ({len(plines)}) != task files ({len(files)})")
        for p in plines:
            bad = [k for k in leak_keys if k in p]
            for tr in p.get("turns", []):
                bad.extend(f"turns.{k}" for k in leak_keys if k in tr)
            if bad:
                errors.append(f"{split}: manifest_public leaks {bad} in {p.get('task_id')}")
        if {p.get("task_id") for p in plines} != set(by.keys()):
            errors.append(f"{split}: manifest_public task_ids do not match task files")

    # Contrast pairs check (v1 & v1_full)
    cp_path = split_dir / "contrast_pairs.json"
    if split in ("v1", "v1_full"):
        req_n = 16 if split == "v1_full" else 8
        if not cp_path.exists():
            errors.append(f"{split}: missing contrast_pairs.json")
        else:
            cp_data = json.loads(cp_path.read_text(encoding="utf-8"))
            pairs = cp_data.get("pairs", [])
            if len(pairs) < req_n:
                errors.append(f"{split}: expected >={req_n} contrast pairs, found {len(pairs)}")
            for p in pairs:
                for field in ("pair_id", "task_a", "task_b", "flip_axis", "expected_flip", "insight"):
                    if not p.get(field):
                        errors.append(f"{split}: contrast pair missing '{field}': {p}")
                if p.get("task_a") not in by or p.get("task_b") not in by:
                    errors.append(f"{split}: contrast pair {p.get('pair_id')} references unknown task")

    regimes = Counter(t["regime"] for t in by.values())
    subtasks = Counter(t["subtask"] for t in by.values())
    ver = Counter(c["verifier"] for t in by.values() for tr in t["turns"] for c in tr["constraints"])
    n_rubrics = sum(len(tr["rubrics"]) for t in by.values() for tr in t["turns"])
    tot_v = sum(ver.values())
    print(f"{split}: {len(files)} tasks | max_jaccard={max_jac:.3f} | regimes={dict(sorted(regimes.items()))}")
    print(f"subtasks={dict(sorted(subtasks.items()))}")
    print(f"total_rubrics={n_rubrics} | verifier_mix={ {k: f'{v} ({v / tot_v:.0%})' for k, v in sorted(ver.items())} }")


def main() -> int:
    default_split = "all"
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default=default_split, choices=["v1", "v1_full", "all"])
    args = ap.parse_args()

    task_schema = json.loads((ROOT / "schema" / "task.schema.json").read_text(encoding="utf-8"))
    asset_schema = json.loads((ROOT / "schema" / "asset.schema.json").read_text(encoding="utf-8"))
    errors: list[str] = []

    known_assets = validate_assets(asset_schema, errors)
    if args.split == "all":
        splits = [sp for sp in ("v1", "v1_full") if (ROOT / "tasks" / sp).exists()]
    else:
        splits = [args.split]
    for sp in splits:
        validate_split(sp, task_schema, known_assets, errors)

    # Aligned 8-task seed split check (if present)
    seed_dir = ROOT / "tasks" / "seed"
    if seed_dir.exists():
        si_path = seed_dir / "seed_index.json"
        sp_path = seed_dir / "manifest_public.jsonl"
        if not si_path.exists() or not sp_path.exists():
            errors.append("seed: missing seed_index.json or manifest_public.jsonl")
        else:
            si = json.loads(si_path.read_text(encoding="utf-8"))
            s_ids = si.get("task_ids", [])
            s_rows = [json.loads(line) for line in sp_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            leak_keys = (
                "regime", "subtask", "axes", "metrics", "constraints",
                "rubrics", "physics_ref", "frontier_failure_analysis", "hypothesis",
            )
            if len(s_rows) != len(s_ids) or si.get("count") != len(s_ids):
                errors.append(f"seed: count mismatch index={si.get('count')} ids={len(s_ids)} rows={len(s_rows)}")
            for r in s_rows:
                bad = [k for k in leak_keys if k in r] + [f"turns.{k}" for tr in r.get("turns", []) for k in leak_keys if k in tr]
                if bad:
                    errors.append(f"seed: manifest_public leaks {bad} in {r.get('task_id')}")
            if [r.get("task_id") for r in s_rows] != s_ids:
                errors.append("seed: manifest_public task_ids order/set mismatch with seed_index.json")
            src_dir = ROOT / "tasks" / si.get("source_split", "v1")
            for tid in s_ids:
                if not (src_dir / f"{tid}.json").exists():
                    errors.append(f"seed: missing source task {src_dir / (tid + '.json')}")
            print(f"seed: {len(s_ids)} tasks (zero-leakage manifest_public.jsonl OK)")

    if errors:
        print("\nFAILED:")
        print("\n".join(" - " + e for e in errors))
        return 1
    print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
