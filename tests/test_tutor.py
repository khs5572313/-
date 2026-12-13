"""문제풀이 비서 테스트 (API 키 없이 가짜 클라이언트로 실행)."""
import json
from types import SimpleNamespace as NS

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from tutor import service
from tutor.solver import Solver, build_question, judge, normalize_answer, split_meta

ANSWER = """### 정답
③
### 출제 의도·핵심 개념
롤스와 노직의 정의관 비교입니다.
### 선지별 판단
① X — 근거
[[META]] {"answer": "③", "confidence": "high", "unit": "사회 정의와 불평등", "unreadable": false}"""


class Block(NS):
    def to_dict(self):
        return dict(self.__dict__)


class FakeStream:
    def __init__(self, kw, text, json_out):
        self.kw = kw
        self.text = json_out if "format" in kw["output_config"] else text

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        yield NS(type="content_block_start", content_block=NS(type="thinking"))
        for i in range(0, len(self.text), 20):
            yield NS(type="content_block_delta", delta=NS(type="text_delta", text=self.text[i:i + 20]))

    def get_final_message(self):
        return NS(stop_reason="end_turn", model=self.kw["model"],
                  content=[Block(type="thinking", thinking="", signature="x"), Block(type="text", text=self.text)],
                  usage=NS(input_tokens=1000, output_tokens=500, cache_creation_input_tokens=0, cache_read_input_tokens=0))


class FakeClient:
    def __init__(self, text=ANSWER, check='{"answer": "3", "confidence": "high", "reason": "r"}'):
        self.calls = []
        outer = self

        class Msgs:
            def stream(self, **kw):
                outer.calls.append({**kw, "messages": list(kw["messages"])})
                return FakeStream(kw, text, check)

        self.beta = NS(messages=Msgs())


def test_split_meta_and_normalize():
    body, meta = split_meta(ANSWER)
    assert "[[META]]" not in body and body.endswith("① X — 근거")
    assert meta["answer"] == "③" and meta["confidence"] == "high"
    assert normalize_answer("③") == normalize_answer("3") == normalize_answer("3번") == normalize_answer("정답: ③") == "3"
    assert split_meta("메타 없음") == ("메타 없음", {})


def test_judge_flags():
    assert judge({"answer": "③", "confidence": "high"}, None)["needs_review"] is False
    assert judge({"answer": "③", "confidence": "low"}, None)["needs_review"] is True
    v = judge({"answer": "③", "confidence": "high"}, {"answer": "④", "confidence": "high"})
    assert v["needs_review"] and v["agree"] is False
    assert judge({"answer": "③", "confidence": "high"}, {"answer": "3"})["agree"] is True
    assert judge({}, None)["needs_review"] is True


def test_build_question_photo_and_text(tmp_path):
    img = np.full((3000, 2200, 3), 255, np.uint8)
    cv2.putText(img, "Q1 2 3 4 5", (100, 300), cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 0), 5)
    p = tmp_path / "q.png"
    cv2.imwrite(str(p), img)
    content = build_question([str(p)], "ㄷ이 왜 틀려요?")
    kinds = [b["type"] for b in content]
    assert kinds.count("image") >= 2          # 큰 이미지는 축소본 + 띠로 나뉨
    assert content[-1]["text"].endswith("ㄷ이 왜 틀려요?")
    small = tmp_path / "s.png"
    cv2.imwrite(str(small), img[:800, :1200])
    assert [b["type"] for b in build_question([str(small)])].count("image") == 1
    with pytest.raises(Exception):
        build_question([], "  ")


def test_solve_followup_and_log(tmp_path, monkeypatch):
    monkeypatch.setattr(service.config, "LOG_DIR", str(tmp_path))
    fc = FakeClient()
    solver = Solver(client=fc)
    evs = list(service.solve([], "문제 텍스트", None, dual=True, solver=solver))
    types = [e["type"] for e in evs]
    assert types[0] == "session" and "text" in types and types[-1] == "done"
    done = evs[-1]
    assert done["meta"]["answer"] == "③" and done["verdict"]["agree"] is True
    assert done["usage"]["calls"] == 2 and done["usage"]["estimated_cost_usd"] > 0
    # 풀이 요청: 적응형 생각 + 캐시 + 서버측 대체 모델
    solve_kw = next(c for c in fc.calls if "format" not in c["output_config"])
    assert solve_kw["thinking"] == {"type": "adaptive"} and solve_kw["fallbacks"] == "default"
    assert solve_kw["system"][0]["cache_control"] == {"type": "ephemeral"}

    fevs = list(service.followup(done["session"], "②는 왜 틀려요?", solver=solver))
    assert fevs[-1]["type"] == "done"
    last = fc.calls[-1]
    assert [m["role"] for m in last["messages"]] == ["user", "assistant", "user"]
    assert last["messages"][1]["content"][0]["type"] == "thinking"   # 생각 블록을 그대로 되돌려 보냄
    assert len(last["system"]) == 2

    lines = [json.loads(x) for x in open(next(tmp_path.glob("*.jsonl")), encoding="utf-8")]
    assert [l["kind"] for l in lines] == ["solve", "followup"]
    assert list(service.followup("없는세션", "q", solver=solver))[0]["type"] == "error"


def test_solve_mismatch_needs_review(tmp_path, monkeypatch):
    monkeypatch.setattr(service.config, "LOG_DIR", str(tmp_path))
    solver = Solver(client=FakeClient(check='{"answer": "⑤", "confidence": "medium", "reason": "r"}'))
    done = list(service.solve([], "문제", None, dual=True, solver=solver))[-1]
    assert done["verdict"]["needs_review"] and done["verdict"]["agree"] is False


def test_web_routes(tmp_path, monkeypatch):
    from webapp import server
    monkeypatch.setattr(service.config, "LOG_DIR", str(tmp_path))
    monkeypatch.setattr(service, "Solver", lambda: Solver(client=FakeClient()))
    c = TestClient(server.app)
    assert c.get("/tutor").status_code == 200
    assert c.get("/api/tutor/subjects").json()[0]["label"] == "통합사회"
    img = np.full((600, 900, 3), 255, np.uint8)
    ok, buf = cv2.imencode(".png", img)
    r = c.post("/api/tutor/solve", data={"text": "", "subject": "integrated_social", "dual": "false"},
               files=[("files", ("q.png", buf.tobytes(), "image/png"))])
    evs = [json.loads(x) for x in r.text.strip().split("\n")]
    assert evs[-1]["type"] == "done", evs[-1]
    r2 = c.post("/api/tutor/followup", json={"session": evs[-1]["session"], "question": "더 설명해 주세요"})
    assert json.loads(r2.text.strip().split("\n")[-1])["type"] == "done"
    r3 = c.post("/api/tutor/solve", data={"text": "", "subject": "nope"})
    assert json.loads(r3.text.strip().split("\n")[-1])["type"] == "error"
