"""웹·평가 스크립트가 함께 쓰는 문항 처리: 세션 보관, 이중 풀이 병렬 실행, 검수 로그."""
from __future__ import annotations

import json
import os
import shutil
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from typing import Iterator

from . import config
from .solver import Conversation, Solver, SolverError, Usage, build_question, get_subject, judge

_sessions: dict[str, tuple[float, Conversation]] = {}
_lock = threading.Lock()
_pool = ThreadPoolExecutor(max_workers=4)


def _gc() -> None:
    now = time.time()
    with _lock:
        for k in [k for k, (t, _) in _sessions.items() if now - t > config.SESSION_TTL_SEC]:
            _sessions.pop(k, None)


def _log(record: dict) -> None:
    os.makedirs(config.LOG_DIR, exist_ok=True)
    path = os.path.join(config.LOG_DIR, time.strftime("%Y-%m") + ".jsonl")
    with _lock, open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _keep_images(session_id: str, paths: list[str]) -> list[str]:
    """검수용으로 원본 문제 사진을 남긴다(학생 이름은 받지 않는다)."""
    if not paths:
        return []
    d = os.path.join(config.LOG_DIR, "img", session_id)
    os.makedirs(d, exist_ok=True)
    out = []
    for p in paths:
        dst = os.path.join(d, os.path.basename(p))
        shutil.copyfile(p, dst)
        out.append(os.path.relpath(dst, config.LOG_DIR))
    return out


def solve(paths: list[str], text: str, subject_key: str | None, dual: bool,
          solver: Solver | None = None) -> Iterator[dict]:
    """새 문항 풀이. 이벤트: session → status/text… → done. 오류 시 error."""
    _gc()
    solver = solver or Solver()
    session_id = uuid.uuid4().hex[:12]
    started = time.time()
    try:
        subject = get_subject(subject_key)
        question = build_question(paths, text)
    except (SolverError, ValueError) as e:
        yield {"type": "error", "message": str(e)}
        return
    conv = Conversation(subject=subject, messages=[{"role": "user", "content": question}])
    yield {"type": "session", "session": session_id}

    check_usage = Usage()
    check_future = _pool.submit(solver.check, question, subject, check_usage) if dual else None

    final = None
    try:
        for ev in solver.stream(conv):
            if ev["type"] == "final":
                final = ev
            else:
                yield ev
    except SolverError as e:
        yield {"type": "error", "message": str(e)}
        return

    check = None
    if check_future is not None:
        yield {"type": "status", "text": "이중 풀이로 정답을 대조하는 중…"}
        check = check_future.result()
        conv.usage.calls += check_usage.calls
        conv.usage.input_tokens += check_usage.input_tokens
        conv.usage.cache_write_tokens += check_usage.cache_write_tokens
        conv.usage.cache_read_tokens += check_usage.cache_read_tokens
        conv.usage.output_tokens += check_usage.output_tokens

    verdict = judge(final["meta"], check)
    usage = conv.usage.to_dict(solver.model)
    with _lock:
        _sessions[session_id] = (time.time(), conv)
    _log({
        "kind": "solve", "session": session_id, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "subject": subject.key, "text": text, "images": _keep_images(session_id, paths),
        "answer": final["meta"].get("answer"), "meta": final["meta"], "check": check, "verdict": verdict,
        "body": final["body"], "usage": usage, "served_by": final.get("served_by"),
        "seconds": round(time.time() - started, 1),
    })
    yield {"type": "done", "session": session_id, "body": final["body"], "meta": final["meta"],
           "check": check, "verdict": verdict, "usage": usage}


def followup(session_id: str, question: str, solver: Solver | None = None) -> Iterator[dict]:
    _gc()
    solver = solver or Solver()
    with _lock:
        item = _sessions.get(session_id)
    if not item:
        yield {"type": "error", "message": "대화가 만료됐습니다. 문제를 다시 올려 주세요."}
        return
    conv = item[1]
    question = (question or "").strip()
    if not question:
        yield {"type": "error", "message": "질문을 입력해 주세요."}
        return
    if conv.followups >= config.MAX_FOLLOWUPS:
        yield {"type": "error", "message": f"한 문제에 후속 질문은 {config.MAX_FOLLOWUPS}번까지입니다. 선생님께 직접 물어보세요."}
        return
    conv.followups += 1
    conv.messages.append({"role": "user", "content": question})
    before = conv.usage.to_dict(solver.model)["estimated_cost_usd"] or 0
    final = None
    try:
        for ev in solver.stream(conv, followup=True):
            if ev["type"] == "final":
                final = ev
            else:
                yield ev
    except SolverError as e:
        conv.messages.pop()
        conv.followups -= 1
        yield {"type": "error", "message": str(e)}
        return
    with _lock:
        _sessions[session_id] = (time.time(), conv)
    usage = conv.usage.to_dict(solver.model)
    _log({"kind": "followup", "session": session_id, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
          "question": question, "body": final["body"],
          "cost_usd": round((usage["estimated_cost_usd"] or 0) - before, 4)})
    yield {"type": "done", "session": session_id, "body": final["body"], "usage": usage}
