"""정답률 측정: 정답을 아는 문항 묶음을 풀려서 자동 채점한다.

준비
  폴더 하나에 문제 사진(또는 PDF)을 넣고, 같은 폴더에 answers.csv를 둔다.
    file,answer
    q01.jpg,3
    q02.png,⑤
    q03.jpg,2
  한 문항이 사진 여러 장이면 file 칸에 `q04a.jpg;q04b.jpg`처럼 세미콜론으로 잇는다.

실행
  python -m tutor.evaluate 기출폴더 [--dual] [--model claude-sonnet-5-5]

결과: 화면 요약 + 폴더 안 eval_<시각>.json (문항별 AI 답·정답·확신도·비용)
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time

from . import config
from .solver import Conversation, Solver, SolverError, Usage, build_question, get_subject, judge, normalize_answer


def load_answers(folder: str) -> list[tuple[list[str], str]]:
    path = os.path.join(folder, "answers.csv")
    if not os.path.exists(path):
        raise SystemExit(f"{path} 가 없습니다. file,answer 두 칸짜리 CSV를 만들어 주세요.")
    items = []
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            files = [os.path.join(folder, x.strip()) for x in row["file"].split(";") if x.strip()]
            for p in files:
                if not os.path.exists(p):
                    raise SystemExit(f"파일이 없습니다: {p}")
            items.append((files, row["answer"].strip()))
    return items


def run(folder: str, dual: bool, model: str, subject_key: str | None) -> dict:
    solver = Solver(model=model)
    subject = get_subject(subject_key)
    rows, total = [], Usage()
    items = load_answers(folder)
    for n, (files, key) in enumerate(items, 1):
        name = ";".join(os.path.basename(p) for p in files)
        t0 = time.time()
        try:
            q = build_question(files)
            conv = Conversation(subject=subject, messages=[{"role": "user", "content": q}])
            final = [ev for ev in solver.stream(conv) if ev["type"] == "final"][0]
            check = solver.check(q, subject, conv.usage) if dual else None
            meta = final["meta"]
            ok = normalize_answer(meta.get("answer", "")) == normalize_answer(key)
            verdict = judge(meta, check)
            u = conv.usage
            for k in ("input_tokens", "cache_write_tokens", "cache_read_tokens", "output_tokens", "calls"):
                setattr(total, k, getattr(total, k) + getattr(u, k))
            row = {"file": name, "key": key, "ai": meta.get("answer"), "correct": ok,
                   "confidence": meta.get("confidence"), "needs_review": verdict["needs_review"],
                   "reasons": verdict["reasons"], "cost_usd": u.cost_usd(model), "seconds": round(time.time() - t0, 1),
                   "body": final["body"]}
        except (SolverError, ValueError) as e:
            row = {"file": name, "key": key, "ai": None, "correct": False, "error": str(e), "needs_review": True}
        rows.append(row)
        mark = "O" if row["correct"] else "X"
        flag = " [확인필요]" if row.get("needs_review") else ""
        print(f"[{n}/{len(items)}] {mark} {name}: AI={row.get('ai')} 정답={key} 확신={row.get('confidence')}{flag}", flush=True)

    n = len(rows)
    correct = sum(r["correct"] for r in rows)
    wrong = [r for r in rows if not r["correct"]]
    flagged_wrong = sum(1 for r in wrong if r.get("needs_review"))
    unflagged_ok = [r for r in rows if r["correct"] and not r.get("needs_review")]
    summary = {
        "model": model, "dual": dual, "questions": n,
        "accuracy": round(correct / n, 4) if n else None,
        # 학생에게 '확인 필요' 표시 없이 나간 답 중 정답 비율. 실제 서비스 신뢰도는 이 값으로 본다.
        "unflagged_precision": round(len(unflagged_ok) / max(1, sum(1 for r in rows if not r.get("needs_review"))), 4),
        "wrong_flagged_ratio": round(flagged_wrong / len(wrong), 4) if wrong else None,
        "usage": total.to_dict(model),
    }
    out = os.path.join(folder, f"eval_{time.strftime('%Y%m%d-%H%M%S')}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "rows": rows}, f, ensure_ascii=False, indent=2)
    print("\n" + json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"\n상세 결과: {out}")
    return summary


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="문제풀이 비서 정답률 측정")
    ap.add_argument("folder")
    ap.add_argument("--dual", action="store_true", help="이중 풀이 대조까지 실행")
    ap.add_argument("--model", default=config.MODEL)
    ap.add_argument("--subject", default=None)
    a = ap.parse_args(argv)
    run(a.folder, a.dual, a.model, a.subject)


if __name__ == "__main__":
    main(sys.argv[1:])
