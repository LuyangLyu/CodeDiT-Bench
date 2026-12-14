"""Track-2/3 VLM-as-a-Judge harness with atomic binary rubrics + OmniEdit accuracy-aware penalty.

Supports:
- backend='none': exports ready-to-score rubric prompts & contact-sheet paths (no API calls).
- backend='openai_compat': calls an OpenAI-compatible multimodal endpoint via
  env vars VLM_API_BASE, VLM_API_KEY, and VLM_MODEL.
- backend='gemini': calls Google Gemini generateContent via env vars GEMINI_API_KEY and VLM_MODEL.
- backend='file_import': loads pre-scored VLM/human rubric JSON from VLM_IMPORT_JSON
  keyed by "<task_id>_t<turn_id>" or "<task_id>".
"""
import base64
import json
import os
import urllib.request

_IMPORT_CACHE = None


def accuracy_aware_score(realism_score, rubric_results):
    """OmniEdit-Bench inspired penalty: realism is gated by task completion rate.

    realism_score in [0, 1]; rubric_results list of bool.
    """
    if not rubric_results:
        return None
    completion = sum(1 for x in rubric_results if x) / float(len(rubric_results))
    return round(float(realism_score) * (0.25 + 0.75 * completion), 4)


def build_rubric_prompt(task, turn, contact_sheet_path):
    items = "\n".join(f"- [{r['id']}] ({r['dimension']}): {r['question']}" for r in turn["rubrics"])
    prompt = (
        f"You are an impartial video benchmark judge evaluating a generated video for task {task['task_id']} "
        f"(Turn {turn['turn_id']}).\n"
        f"Instruction given to the generator: {turn['instruction']}\n\n"
        f"Inspect the sampled keyframes in the attached contact sheet ({contact_sheet_path}).\n"
        "Answer each binary Yes/No rubric strictly as true or false, and rate overall photorealism/visual "
        "quality on [0.0, 1.0]. Respond ONLY with valid JSON:\n"
        '{"rubrics": {"r1": true, ...}, "realism_0_1": 0.0, "notes": "brief reason"}\n\n'
        f"Rubrics:\n{items}\n"
    )
    return prompt


def _finalize_parsed(turn, parsed):
    rub_map = parsed.get("rubrics", {})
    bools = [bool(rub_map.get(r["id"], False)) for r in turn["rubrics"]]
    comp = sum(bools) / max(1, len(bools))
    real = float(parsed.get("realism_0_1", 0.0))
    return {
        "status": "ok",
        "rubrics": rub_map,
        "completion_rate": round(comp, 4),
        "realism_0_1": round(real, 4),
        "accuracy_aware_score": accuracy_aware_score(real, bools),
        "notes": parsed.get("notes", ""),
    }


def _strip_json_fences(raw_txt):
    txt = raw_txt.strip()
    if txt.startswith("```"):
        txt = txt.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    return json.loads(txt)


def score_with_vlm(task, turn, contact_sheet_path, backend="none"):
    global _IMPORT_CACHE
    prompt = build_rubric_prompt(task, turn, contact_sheet_path)
    if backend == "none":
        return {
            "status": "pending_vlm_judge",
            "contact_sheet": str(contact_sheet_path),
            "n_rubrics": len(turn["rubrics"]),
            "prompt": prompt,
        }

    if backend == "file_import":
        imp_path = os.environ.get("VLM_IMPORT_JSON", "")
        if not imp_path or not os.path.exists(imp_path):
            return {"status": "skipped_missing_vlm_import", "contact_sheet": str(contact_sheet_path)}
        if _IMPORT_CACHE is None:
            with open(imp_path, "r", encoding="utf-8") as fh:
                _IMPORT_CACHE = json.load(fh)
        key_turn = f"{task['task_id']}_t{turn['turn_id']}"
        entry = _IMPORT_CACHE.get(key_turn) or _IMPORT_CACHE.get(task["task_id"])
        if not entry:
            return {"status": "missing_entry_in_import", "contact_sheet": str(contact_sheet_path)}
        return _finalize_parsed(turn, entry)

    if backend == "gemini":
        key = os.environ.get("GEMINI_API_KEY", "")
        model = os.environ.get("VLM_MODEL", "gemini-2.5-flash")
        if not key:
            return {"status": "skipped_missing_gemini_key", "contact_sheet": str(contact_sheet_path)}
        b64 = base64.b64encode(open(contact_sheet_path, "rb").read()).decode("ascii")
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/png", "data": b64}},
                ]
            }],
            "generationConfig": {"temperature": 0.0},
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        raw_txt = data["candidates"][0]["content"]["parts"][0]["text"]
        return _finalize_parsed(turn, _strip_json_fences(raw_txt))

    if backend != "openai_compat":
        raise ValueError(f"Unsupported VLM backend: {backend}")

    base = os.environ.get("VLM_API_BASE", "").rstrip("/")
    key = os.environ.get("VLM_API_KEY", "")
    model = os.environ.get("VLM_MODEL", "gpt-4o")
    if not base or not key:
        return {"status": "skipped_missing_vlm_env", "contact_sheet": str(contact_sheet_path)}

    b64 = base64.b64encode(open(contact_sheet_path, "rb").read()).decode("ascii")
    payload = {
        "model": model,
        "temperature": 0.0,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                ],
            }
        ],
    }
    req = urllib.request.Request(
        f"{base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    raw_txt = data["choices"][0]["message"]["content"]
    return _finalize_parsed(turn, _strip_json_fences(raw_txt))
