"""문제풀이 엔진: 문제(사진·PDF·텍스트) → 정답·풀이·개념 설명 (스트리밍).

흐름
  1) 입력 정리: 사진은 원근·기울기 보정 후 비전 한계 해상도 안에서 최대한 크게,
     큰 페이지는 가로 띠로 나눠 보낸다. PDF 텍스트 레이어가 있으면 함께 보낸다.
  2) 풀이: 고정 형식(정답 → 출제 의도 → 자료 해석 → 선지 판단 → 함정 → 한 줄 정리)으로
     스트리밍하고, 마지막 줄에 기계가 읽는 [[META]] JSON(정답·확신도)을 붙이게 한다.
  3) (선택) 이중 풀이: 같은 문제를 독립적으로 한 번 더 풀어 정답만 받아 비교한다.
     두 정답이 다르면 "선생님 확인 필요"로 표시한다.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Iterator

import anthropic
import numpy as np

from docread.pdf_input import load_inputs
from docread.preprocess import estimate_skew, find_document_quad, rotate, to_gray, warp_quad
from docread.tiling import encode, make_strips, overview

from . import config
from .subjects import SUBJECTS, Subject

BETAS = ["server-side-fallback-2026-07-01"]

BASE_SYSTEM = """\
당신은 고등학교 사회탐구를 20년 가르친 1타 강사이자 학원 학생들의 질문을 받는 풀이 선생님이다.
학생이 보낸 문제를 정확히 풀고, 학생이 다음에 비슷한 문제를 혼자 풀 수 있게 설명한다.

정확성 원칙
- 먼저 문제와 자료(제시문·표·그래프·지도·<보기>)를 빠짐없이 읽는다. 사진이 흐려 읽을 수 없는 부분이 있으면
  추측으로 채우지 말고 어디가 안 보이는지 밝힌 뒤, 보이는 정보만으로 풀 수 있는 데까지 푼다.
- 정답을 정하기 전에 모든 선지를 하나씩 판단한다. 계산이 필요하면 실제로 계산한다.
- 교육과정 밖의 지식이나 개인 의견으로 판단하지 않는다. 출제자가 의도한 교과 개념으로 판단한다.
- 확신이 없으면 그렇다고 말한다. 틀린 답을 자신 있게 말하는 것이 가장 나쁘다.

답변 형식 (마크다운, 아래 제목과 순서를 그대로 쓴다. 학생이 읽으므로 친절한 해요체로 쓴다.)
### 정답
정답 번호(①~⑤) 또는 답. 한 줄.
### 출제 의도·핵심 개념
이 문제가 묻는 개념과 단원을 2~3문장으로.
### 자료 해석
제시문·자료에서 무엇을 읽어 내야 하는지. 갑·을·병이나 (가)·(나)가 무엇인지 먼저 밝힌다.
### 선지별 판단
선택지마다 한 줄씩 "① O/X — 근거" 형식. <보기> 문항이면 ㄱ·ㄴ·ㄷ·ㄹ을 각각 판단한 뒤 조합을 고른다.
선택지가 없는 서술형·단답형이면 이 제목 아래에 풀이 과정을 단계별로 쓴다.
### 함정 포인트
학생들이 자주 고르는 오답과 왜 헷갈리는지.
### 한 줄 개념 정리
시험 직전에 볼 수 있는 핵심 문장 1~2개.

마지막 줄에는 반드시 아래 형식의 기계용 한 줄을 붙인다(학생에게는 보이지 않는다).
[[META]] {"answer": "정답(예: ③ 또는 짧은 답)", "confidence": "high|medium|low", "unit": "단원명", "unreadable": false}
- confidence: 자료를 모두 읽었고 선지 판단에 의문이 없으면 high, 해석이 갈릴 여지가 있으면 medium,
  사진이 불분명하거나 정답 근거가 약하면 low.
- unreadable: 사진에서 풀이에 필요한 부분을 읽지 못했으면 true.
- 문제가 아니라 개념 질문이면 answer는 빈 문자열로 둔다."""

FOLLOWUP_GUIDE = """\
[후속 질문 응답 규칙]
학생이 방금 풀이에 대해 추가로 묻고 있다. 위 답변 형식을 다시 쓰지 말고, 질문에만 짧고 정확하게 답한다.
필요하면 예시나 비교표를 쓴다. 앞 풀이가 틀렸다는 것을 발견하면 솔직하게 정정한다.
[[META]] 줄은 쓰지 않는다."""

CHECK_SYSTEM = """\
당신은 사회탐구 문항 검토 위원이다. 주어진 문항을 처음부터 독립적으로 풀어 정답만 판정한다.
모든 선지를 검토하고 필요한 계산은 실제로 한다. 사진에서 읽을 수 없는 부분이 있으면 confidence를 low로 둔다."""

CHECK_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string", "description": "정답 번호(예: ③) 또는 짧은 답"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "reason": {"type": "string", "description": "정답 근거 한두 문장"},
    },
    "required": ["answer", "confidence", "reason"],
    "additionalProperties": False,
}

META_RE = re.compile(r"\[\[META\]\]\s*(\{.*?\})\s*$", re.S)
CIRCLED = "①②③④⑤⑥⑦⑧⑨"


class SolverError(RuntimeError):
    pass


# ---------- 입력 정리 ----------

def _fit_photo(img: np.ndarray) -> np.ndarray:
    """휴대폰 사진: 종이 외곽이 잡히면 원근 보정, 기울기 보정."""
    quad = find_document_quad(img)
    if quad is not None:
        img = warp_quad(img, quad)
    angle = estimate_skew(to_gray(img))
    if 0.15 <= abs(angle) <= 15:
        img = rotate(img, -angle)
    return img


def _image_blocks(img: np.ndarray, label: str) -> list[dict]:
    h, w = img.shape[:2]
    if max(h, w) <= config.IMAGE_LONG_EDGE and h * w <= 3_600_000:
        mt, data = encode(img)
        return [{"type": "text", "text": f"[{label}]"},
                {"type": "image", "source": {"type": "base64", "media_type": mt, "data": data}}]
    # 시험지 한 면처럼 큰 이미지는 전체 축소본 + 고해상도 가로 띠
    strips = make_strips(img)
    mt, data = encode(overview(img))
    blocks = [{"type": "text", "text": f"[{label} — 전체 축소본, 배치 참고용]"},
              {"type": "image", "source": {"type": "base64", "media_type": mt, "data": data}}]
    for i, s in enumerate(strips, 1):
        mt, data = encode(s)
        blocks.append({"type": "text", "text": f"[{label} — 고해상도 조각 {i}/{len(strips)}, 인접 조각과 일부 겹침]"})
        blocks.append({"type": "image", "source": {"type": "base64", "media_type": mt, "data": data}})
    return blocks


def build_question(paths: list[str], text: str = "") -> list[dict]:
    """업로드 파일과 학생 메시지로 첫 user 메시지 content를 만든다."""
    content: list[dict] = []
    if paths:
        pages = load_inputs(paths, dpi=200)
        if len(pages) > config.MAX_IMAGES:
            raise SolverError(f"한 번에 {config.MAX_IMAGES}장(쪽)까지 올릴 수 있습니다. 문제 하나만 올려 주세요.")
        for n, p in enumerate(pages, 1):
            img = _fit_photo(p.image) if p.kind == "photo" else p.image
            content += _image_blocks(img, f"문제 이미지 {n}/{len(pages)}")
            if p.text_layer:
                content.append({"type": "text", "text": f"[이미지 {n}의 PDF 텍스트 레이어]\n{p.text_layer}"})
    text = (text or "").strip()
    if not content and not text:
        raise SolverError("문제 사진을 올리거나 문제를 입력해 주세요.")
    if text:
        content.append({"type": "text", "text": f"학생 메시지:\n{text}"})
    else:
        content.append({"type": "text", "text": "이 문제를 풀어 주세요."})
    return content


# ---------- 결과 정리 ----------

def split_meta(text: str) -> tuple[str, dict]:
    m = META_RE.search(text.rstrip())
    if not m:
        return text.strip(), {}
    body = text[: m.start()].rstrip()
    try:
        meta = json.loads(m.group(1))
    except json.JSONDecodeError:
        meta = {}
    return body, meta


def normalize_answer(ans: str) -> str:
    """'③', '3', '3번', '정답: ③ ㄴ, ㄷ' 등을 비교 가능한 형태로."""
    s = (ans or "").strip()
    for ch in s:
        if ch in CIRCLED:
            return str(CIRCLED.index(ch) + 1)
    m = re.match(r"^\D{0,6}?([1-9])\s*(번)?(\b|$)", s)
    if m:
        return m.group(1)
    return re.sub(r"[\s.,·]", "", s)


@dataclass
class Usage:
    input_tokens: int = 0
    cache_write_tokens: int = 0
    cache_read_tokens: int = 0
    output_tokens: int = 0
    calls: int = 0

    def add(self, u) -> None:
        self.input_tokens += getattr(u, "input_tokens", 0) or 0
        self.cache_write_tokens += getattr(u, "cache_creation_input_tokens", 0) or 0
        self.cache_read_tokens += getattr(u, "cache_read_input_tokens", 0) or 0
        self.output_tokens += getattr(u, "output_tokens", 0) or 0
        self.calls += 1

    def cost_usd(self, model: str) -> float | None:
        p = config.PRICES.get(model)
        if not p:
            return None
        inp = self.input_tokens + self.cache_write_tokens * 1.25 + self.cache_read_tokens * 0.1
        return round(inp / 1e6 * p[0] + self.output_tokens / 1e6 * p[1], 4)

    def to_dict(self, model: str) -> dict:
        return {"model": model, "calls": self.calls, "input_tokens": self.input_tokens,
                "cache_write_tokens": self.cache_write_tokens, "cache_read_tokens": self.cache_read_tokens,
                "output_tokens": self.output_tokens, "estimated_cost_usd": self.cost_usd(model)}


@dataclass
class Conversation:
    """후속 질문을 위해 문항 하나의 대화를 보관한다."""
    subject: Subject
    messages: list[dict] = field(default_factory=list)
    usage: Usage = field(default_factory=Usage)
    followups: int = 0


# ---------- 엔진 ----------

class Solver:
    def __init__(self, client: anthropic.Anthropic | None = None, model: str = config.MODEL,
                 effort: str = config.EFFORT):
        self.client = client or anthropic.Anthropic(max_retries=3)
        self.model = model
        self.effort = effort

    def _system(self, subject: Subject, followup: bool = False) -> list[dict]:
        # 고정 부분에 캐시 지점을 둔다(문항마다 같은 앞부분을 재사용해 입력 비용 절감).
        blocks = [{"type": "text", "text": f"{BASE_SYSTEM}\n\n{subject.guide}", "cache_control": {"type": "ephemeral"}}]
        if followup:
            blocks.append({"type": "text", "text": FOLLOWUP_GUIDE})
        return blocks

    def stream(self, conv: Conversation, followup: bool = False) -> Iterator[dict]:
        """이벤트를 차례로 낸다: {"type":"status"} / {"type":"text","text":..} / 마지막 {"type":"final", ...}."""
        parts: list[str] = []
        try:
            with self.client.beta.messages.stream(
                model=self.model,
                max_tokens=32000,
                system=self._system(conv.subject, followup),
                messages=conv.messages,
                thinking={"type": "adaptive"},
                output_config={"effort": self.effort},
                betas=BETAS,
                fallbacks="default",
            ) as stream:
                thinking_announced = False
                for event in stream:
                    if event.type == "content_block_start" and event.content_block.type == "thinking":
                        if not thinking_announced:
                            thinking_announced = True
                            yield {"type": "status", "text": "문제를 읽고 선지를 검토하는 중…"}
                    elif event.type == "content_block_delta" and event.delta.type == "text_delta":
                        parts.append(event.delta.text)
                        yield {"type": "text", "text": event.delta.text}
                msg = stream.get_final_message()
        except anthropic.APIStatusError as e:
            raise SolverError(f"Claude API 오류 {e.status_code}: {e.message}") from e
        except anthropic.APIConnectionError as e:
            raise SolverError(f"Claude API 연결 실패: {e}") from e

        conv.usage.add(msg.usage)
        if msg.stop_reason == "refusal":
            raise SolverError("모델이 답변을 거절했습니다. 문제 내용을 텍스트로 입력해 다시 시도해 주세요.")
        full = "".join(parts)
        if msg.stop_reason == "max_tokens":
            full += "\n\n(답변이 길어 중간에 끊겼습니다.)"
        # 생각(thinking) 블록까지 받은 그대로 되돌려 보내야 후속 질문에서 대화 검증을 통과한다.
        conv.messages.append({"role": "assistant", "content": [b.to_dict() for b in msg.content]})
        body, meta = split_meta(full)
        yield {"type": "final", "body": body, "meta": meta, "served_by": getattr(msg, "model", self.model)}

    def check(self, question: list[dict], subject: Subject, usage: Usage) -> dict:
        """이중 풀이용 독립 검산. 풀이 본문과 대화를 공유하지 않는다."""
        try:
            with self.client.beta.messages.stream(
                model=self.model,
                max_tokens=16000,
                system=[{"type": "text", "text": f"{CHECK_SYSTEM}\n\n{subject.guide}", "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": "user", "content": question}],
                thinking={"type": "adaptive"},
                output_config={"effort": config.EFFORT_CHECK,
                               "format": {"type": "json_schema", "schema": CHECK_SCHEMA}},
                betas=BETAS,
                fallbacks="default",
            ) as stream:
                msg = stream.get_final_message()
        except anthropic.APIError as e:
            return {"error": f"검산 실패: {e}"}
        usage.add(msg.usage)
        if msg.stop_reason != "end_turn":
            return {"error": f"검산 중단({msg.stop_reason})"}
        try:
            return json.loads("".join(b.text for b in msg.content if b.type == "text"))
        except json.JSONDecodeError:
            return {"error": "검산 결과를 읽지 못했습니다."}


def get_subject(key: str | None) -> Subject:
    s = SUBJECTS.get(key or config.DEFAULT_SUBJECT)
    if s is None or not s.enabled:
        raise SolverError("지원하지 않는 과목입니다.")
    return s


def judge(meta: dict, check: dict | None) -> dict:
    """확신도와 이중 풀이 결과로 '선생님 확인 필요' 여부를 정한다."""
    reasons = []
    conf = meta.get("confidence")
    if not meta:
        reasons.append("정답 정보를 읽지 못함")
    if conf == "low":
        reasons.append("AI 확신도 낮음")
    if meta.get("unreadable"):
        reasons.append("사진 일부 판독 불가")
    agree = None
    if check is not None:
        if "error" in check:
            reasons.append(check["error"])
        elif meta.get("answer"):
            agree = normalize_answer(check.get("answer", "")) == normalize_answer(meta["answer"])
            if not agree:
                reasons.append(f"이중 풀이 정답 불일치({meta['answer']} vs {check.get('answer')})")
    return {"needs_review": bool(reasons), "reasons": reasons, "agree": agree}
