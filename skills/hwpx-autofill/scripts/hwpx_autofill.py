#!/usr/bin/env python3
"""HWPX 양식 자동 채우기 엔진.

한글(HWPX) 양식의 서식(글꼴·크기·문단 모양·표·여백·로고)은 그대로 두고
글자만 바꿔 새 보고서를 만든다. XML을 통째로 다시 쓰지 않고 문단 단위로
텍스트 노드만 교체하므로 양식이 깨지지 않는다.

    python hwpx_autofill.py inspect 양식.hwpx              # 문단 지도(마크다운) 출력
    python hwpx_autofill.py inspect 양식.hwpx --json o.json # 같은 내용을 JSON으로
    python hwpx_autofill.py fill 양식.hwpx 내용.json -o 결과.hwpx
    python hwpx_autofill.py check 결과.hwpx --template 양식.hwpx

내용.json 형식 (키는 inspect가 준 문단 ID):
    {
      "s0.p3": "2026년 환율 변화가 국내 주식시장에 미치는 영향",   # 문단 텍스트 교체
      "s0.p40": ["첫 줄", "둘째 줄"],      # 같은 서식 문단을 복제해 여러 줄로
      "s0.p41": {"runs": ["□ ", "본문"]},  # 서식 조각(run)별로 지정
      "s0.p42": "",                         # 비우기
      "s0.p43": null,                       # 문단 삭제(표·그림이 든 문단은 비우기만)
      "s0.p87": ["□ 첫 항목",               # 목록 안에서 다른 문단 서식 빌려 쓰기
                 {"like": "s0.p88", "text": "○ 세부 내용"},
                 {"like": "s0.p87", "text": "□ 둘째 항목"}]
    }

글머리(□ ○ - ※ Ⅰ. 1.)와 들여쓰기는 양식 문단 것을 자동으로 이어 붙인다.
본문만 써도 되고, 글머리를 직접 쓰면 그 글머리를 쓴다. 그대로 넣으려면 {"text": ..., "raw": true}.

문자열 안의 "\\n"은 줄 나눔(문단 복제)으로 처리한다.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

from lxml import etree

HP = "http://www.hancom.co.kr/hwpml/2011/paragraph"
# run 안에서 글자가 아닌 개체(표·그림·구역설정·컨트롤 등). 이런 run은 텍스트만 비우고 보존한다.
TEXT_TAGS = {"t"}
# 글머리: 기호류는 바로 붙어도 인정, 번호류(Ⅰ. 1. 가. (1))는 뒤에 공백이 있어야 인정(날짜 "2026. 2." 오인 방지)
MARKER_RE = re.compile(
    r"^\s*([□■○●◦•▪▸▶◆◇※\-ㆍ·＊*]|(?:[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+\.?|\d{1,2}[.)]|[가-하][.)]|\(\d{1,2}\)|[①-⑳])(?=\s))\s*")


def ln(el) -> str:
    return etree.QName(el).localname


# ---------------------------------------------------------------- 패키지 입출력

class Package:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        with open(self.path, "rb") as fh:
            if fh.read(4) != b"PK\x03\x04":
                raise SystemExit(
                    f"{self.path.name}: HWPX(zip) 파일이 아닙니다. HWP 파일이면 한글에서 "
                    "[파일 → 다른 이름으로 저장 → 파일 형식: HWPX]로 다시 저장해 주세요."
                )
        with zipfile.ZipFile(self.path) as z:
            self.infos = z.infolist()
            self.data = {i.filename: z.read(i.filename) for i in self.infos}
        mt = self.data.get("mimetype", b"").strip()
        if mt != b"application/hwp+zip":
            raise SystemExit(f"{self.path.name}: mimetype이 HWPX가 아닙니다 ({mt!r}).")
        self.trees: dict[str, etree._ElementTree] = {}

    def sections(self) -> list[str]:
        names = []
        hpf = self.data.get("Contents/content.hpf")
        if hpf:
            root = etree.fromstring(hpf)
            items = {e.get("id"): e.get("href") for e in root.iter("{*}item")}
            for ref in root.iter("{*}itemref"):
                href = items.get(ref.get("idref"), "")
                if re.search(r"section\d+\.xml$", href):
                    names.append(href if href.startswith("Contents/") else "Contents/" + href.split("/")[-1])
        if not names:
            names = [n for n in self.data if re.match(r"Contents/section\d+\.xml$", n)]
        names = [n for n in names if n in self.data]
        return sorted(set(names), key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)))

    def tree(self, name: str) -> etree._ElementTree:
        if name not in self.trees:
            parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
            self.trees[name] = etree.ElementTree(etree.fromstring(self.data[name], parser))
        return self.trees[name]

    def save(self, out: str | Path, preview_text: str | None = None):
        for name, t in self.trees.items():
            self.data[name] = etree.tostring(t.getroot(), xml_declaration=True, encoding="UTF-8", standalone=True)
        if preview_text is not None and "Preview/PrvText.txt" in self.data:
            old = self.data["Preview/PrvText.txt"]
            enc = "utf-16-le" if old[:2] in (b"\xff\xfe",) or old[1:2] == b"\x00" else "utf-8"
            self.data["Preview/PrvText.txt"] = preview_text[:1000].replace("\n", "\r\n").encode(enc)
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out, "w") as z:
            # mimetype은 반드시 첫 항목, 무압축
            z.writestr(zipfile.ZipInfo("mimetype", date_time=(1980, 1, 1, 0, 0, 0)), self.data["mimetype"],
                       compress_type=zipfile.ZIP_STORED)
            for info in self.infos:
                if info.filename == "mimetype":
                    continue
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.external_attr = info.external_attr
                z.writestr(zi, self.data[info.filename], compress_type=info.compress_type)


# ---------------------------------------------------------------- 서식 정보

class Styles:
    """header.xml에서 charPr id → (글꼴, pt, 굵게) 를 읽는다."""

    def __init__(self, pkg: Package):
        self.char: dict[str, dict] = {}
        raw = pkg.data.get("Contents/header.xml")
        if not raw:
            return
        root = etree.fromstring(raw)
        fonts: dict[str, dict[str, str]] = {}
        for ff in root.iter("{*}fontface"):
            lang = (ff.get("lang") or "").upper()
            fonts[lang] = {f.get("id"): f.get("face") for f in ff.iter("{*}font")}
        for cp in root.iter("{*}charPr"):
            ref = cp.find("{*}fontRef")
            face = ""
            if ref is not None:
                face = fonts.get("HANGUL", {}).get(ref.get("hangul"), "")
            self.char[cp.get("id")] = {
                "font": face,
                "pt": round(int(cp.get("height", "1000")) / 100, 1),
                "bold": cp.find("{*}bold") is not None,
            }

    def of(self, cid: str | None) -> dict:
        return self.char.get(cid or "", {"font": "", "pt": 0, "bold": False})


# ---------------------------------------------------------------- 문단 모델

def text_runs(p) -> list:
    """문단에 직접 속한 run (표 안 문단의 run은 제외)."""
    return [r for r in p if ln(r) == "run"]


def run_text(run) -> str:
    out = []
    for t in run:
        if ln(t) != "t":
            continue
        out.append(t.text or "")
        for ch in t:
            name = ln(ch)
            if name == "tab":
                out.append("\t")
            elif name == "lineBreak":
                out.append("\n")
            out.append(ch.tail or "")
    return "".join(out)


def has_object(run) -> bool:
    return any(ln(c) not in TEXT_TAGS for c in run)


def para_text(p) -> str:
    return "".join(run_text(r) for r in text_runs(p))


def context_of(p) -> dict:
    ctx = {"where": "body"}
    for anc in p.iterancestors():
        name = ln(anc)
        if name == "tc" and "cell" not in ctx:
            addr = anc.find("{*}cellAddr")
            if addr is not None:
                ctx["cell"] = f"r{addr.get('rowAddr')}c{addr.get('colAddr')}"
            ctx["where"] = "table"
        elif name in ("header", "footer"):
            ctx["where"] = name
        elif name in ("footNote", "endNote"):
            ctx["where"] = "note"
        elif name == "drawText":
            ctx["where"] = "textbox"
    return ctx


def all_paragraphs(pkg: Package) -> list[tuple[str, object]]:
    out = []
    for si, name in enumerate(pkg.sections()):
        for pi, p in enumerate(pkg.tree(name).getroot().iter("{%s}p" % HP)):
            out.append((f"s{si}.p{pi}", p))
    return out


def describe(pkg: Package) -> list[dict]:
    styles = Styles(pkg)
    rows = []
    for pid, p in all_paragraphs(pkg):
        runs = text_runs(p)
        segs = []
        for r in runs:
            st = styles.of(r.get("charPrIDRef"))
            segs.append({"text": run_text(r), "charPr": r.get("charPrIDRef"), **st})
        text = "".join(s["text"] for s in segs)
        objs = sorted({ln(c) for r in runs for c in r if ln(c) not in TEXT_TAGS})
        main = max(segs, key=lambda s: len(s["text"].strip()), default={"font": "", "pt": 0, "bold": False})
        rows.append({
            "id": pid, "text": text, "chars": len(text), **context_of(p),
            "font": main.get("font", ""), "pt": main.get("pt", 0), "bold": main.get("bold", False),
            "runs": [s["text"] for s in segs] if len([s for s in segs if s["text"]]) > 1 else None,
            "objects": objs or None,
        })
    # 역할 추정: 글자 수 가중 최빈 크기를 본문 크기로 본다
    sizes = Counter()
    for r in rows:
        if r["where"] == "body" and r["text"].strip():
            sizes[r["pt"]] += len(r["text"])
    body = sizes.most_common(1)[0][0] if sizes else 10
    for r in rows:
        if r["where"] != "body":
            r["role"] = r["where"]
        elif r["pt"] >= body + 4:
            r["role"] = "title"
        elif r["pt"] > body or r["bold"]:
            r["role"] = "heading"
        else:
            r["role"] = "body"
    return rows


def outline_md(pkg: Package, rows: list[dict]) -> str:
    lines = [f"# {pkg.path.name} 문단 지도", "",
             "| ID | 역할 | 위치 | 글꼴 | pt | 글자수 | 현재 텍스트 |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if not r["text"].strip() and not r["objects"] and r["where"] == "body":
            show = "(빈 줄)"
        else:
            show = r["text"].replace("|", "∣").replace("\n", "⏎").replace("\t", "→")
            if len(show) > 70:
                show = show[:70] + "…"
            if r["runs"]:
                show += "  ⟨runs: " + " ∥ ".join(x.replace("|", "∣") for x in r["runs"]) + "⟩"
            if r["objects"]:
                show += f"  [개체: {','.join(r['objects'])}]"
        loc = r.get("cell", "") if r["where"] == "table" else r["where"]
        lines.append(f"| {r['id']} | {r['role']} | {loc} | {r['font']} | {r['pt']} | {r['chars']} | {show} |")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- 채우기

def _drop_lineseg(p):
    # 한글이 저장해 둔 줄 배치 캐시. 글자가 바뀌었는데 남아 있으면 글자가 한 줄에 겹쳐 보인다.
    for ls in [c for c in p if ln(c) == "linesegarray"]:
        p.remove(ls)


def _set_run_text(run, text: str):
    ts = [c for c in run if ln(c) == "t"]
    if not ts:
        if not text:
            return
        t = etree.SubElement(run, "{%s}t" % HP)
        ts = [t]
    first = ts[0]
    for ch in list(first):
        first.remove(ch)
    # 탭은 hp:tab 요소로 복원(목차 점선 등 탭 서식 유지)
    parts = text.split("\t")
    first.text = parts[0]
    for part in parts[1:]:
        tab = etree.SubElement(first, "{%s}tab" % HP)
        tab.tail = part
    for extra in ts[1:]:
        run.remove(extra)


def _lead_ws(s: str) -> str:
    return s[: len(s) - len(s.lstrip())]


def _apply_prefix(old: str, new: str) -> str:
    """양식 문단의 들여쓰기+글머리(  ○ )를 새 텍스트에 자동으로 이어 붙인다."""
    m_old = MARKER_RE.match(old)
    if not m_old or m_old.end() >= len(old.rstrip()):
        return new
    m_new = MARKER_RE.match(new)
    if m_new:
        return _lead_ws(old) + new.lstrip()
    return m_old.group(0) + new.lstrip()


def _split_for_runs(runs, text: str, raw: bool = False) -> list[str]:
    """새 텍스트를 기존 run들에 나눠 담는다. 글머리(□ ○ - ※)가 따로 run이면 그 서식을 지킨다."""
    olds = [run_text(r) for r in runs]
    texty = [i for i, r in enumerate(runs) if olds[i] or not has_object(r)]
    if not texty:
        texty = [0]
    result = [""] * len(runs)
    filled = [i for i in texty if olds[i].strip()]
    if len(filled) >= 2:
        first = filled[0]
        m = MARKER_RE.match(olds[first])
        if m and m.group(0).strip() == olds[first].strip() and not raw:
            body_idx = max(filled[1:], key=lambda i: len(olds[i]))
            nm = MARKER_RE.match(text)
            if nm:
                result[first] = _lead_ws(olds[first]) + nm.group(0).lstrip()
                result[body_idx] = text[nm.end():]
            else:
                result[first] = olds[first]
                result[body_idx] = text.lstrip()
            # 글머리 run 앞의 공백 전용 run도 들여쓰기이므로 남긴다
            for i in range(first):
                result[i] = olds[i]
            return result
        body_idx = max(filled, key=lambda i: len(olds[i]))
        result[body_idx] = text if raw else _apply_prefix("".join(olds[:body_idx + 1]), text)
        for i in range(body_idx):
            if not olds[i].strip():
                result[i] = olds[i]
        if not raw and result[body_idx] != text:
            # 앞 공백 run을 남겼으면 접두 들여쓰기는 한 번만
            lead = "".join(result[:body_idx])
            if lead and result[body_idx].startswith(lead):
                result[body_idx] = result[body_idx][len(lead):]
        return result
    target = filled[0] if filled else texty[0]
    if filled:
        for i in range(target):
            if not olds[i].strip():
                result[i] = olds[i]
        lead = "".join(result[:target])
        new = text if raw else _apply_prefix("".join(olds[:target + 1]), text)
        if lead and new.startswith(lead):
            new = new[len(lead):]
        result[target] = new
    else:
        result[target] = text
    return result


def _fill_paragraph(p, value):
    runs = text_runs(p)
    if not runs:
        runs = [etree.SubElement(p, "{%s}run" % HP)]
        lsa = [c for c in p if ln(c) == "linesegarray"]
        if lsa:
            p.remove(runs[0])
            lsa[0].addprevious(runs[0])
    raw = isinstance(value, dict) and value.get("raw", False)
    if isinstance(value, dict) and "runs" in value:
        segs = list(value["runs"]) + [""] * max(0, len(runs) - len(value["runs"]))
        if len(segs) > len(runs):
            segs = segs[: len(runs) - 1] + ["".join(segs[len(runs) - 1:])]
    else:
        txt = value.get("text", "") if isinstance(value, dict) else str(value)
        segs = _split_for_runs(runs, txt, raw)
    for r, s in zip(runs, segs):
        _set_run_text(r, s)
    _drop_lineseg(p)


def _clone_text_only(p):
    c = copy.deepcopy(p)
    for r in text_runs(c):
        for ch in [x for x in r if ln(x) not in TEXT_TAGS]:
            r.remove(ch)
    for r in [r for r in text_runs(c) if len(r) == 0 and run_text(r) == ""]:
        if len(text_runs(c)) > 1:
            c.remove(r)
    c.set("pageBreak", "0")
    return c


def _is_only_paragraph(p) -> bool:
    parent = p.getparent()
    return parent is not None and sum(1 for x in parent if ln(x) == "p") <= 1


def _item_len(v) -> int:
    if isinstance(v, dict):
        return len("".join(v["runs"])) if "runs" in v else len(v.get("text", ""))
    return len(str(v))


def fill(pkg: Package, content: dict) -> list[str]:
    paras = dict(all_paragraphs(pkg))
    refs = set(content)
    for v in content.values():
        for item in (v if isinstance(v, list) else [v]):
            if isinstance(item, dict) and item.get("like"):
                refs.add(item["like"])
    unknown = [k for k in refs if k not in paras]
    if unknown:
        raise SystemExit(f"없는 문단 ID: {', '.join(sorted(unknown)[:10])}  (inspect 결과의 ID를 쓰세요)")
    # 서식 복제용 원본은 수정 전에 떠 둔다
    snapshot = {k: copy.deepcopy(paras[k]) for k in refs}
    warns = []
    removals = []
    for pid, value in content.items():
        p = paras[pid]
        old = para_text(snapshot[pid])
        has_obj = any(has_object(r) for r in text_runs(p))
        if value is None:
            if has_obj or _is_only_paragraph(p):
                _fill_paragraph(p, "")
            else:
                removals.append(p)
            continue
        if isinstance(value, str) and "\n" in value:
            value = value.split("\n")
        items = value if isinstance(value, list) else [value]
        if not items:
            items = [""]
        first, rest = items[0], items[1:]
        if isinstance(first, dict) and first.get("like") and first["like"] != pid:
            # 첫 항목부터 다른 문단 서식을 쓰겠다면, 이 자리에 그 서식을 복제해 넣고 원래 문단은 지운다
            rest = items
            anchor = p
            if not has_obj and not _is_only_paragraph(p):
                removals.append(p)
            else:
                _fill_paragraph(p, "")
        else:
            _fill_paragraph(p, first)
            anchor = p
        for item in rest:
            src = snapshot[item["like"]] if isinstance(item, dict) and item.get("like") else snapshot[pid]
            c = _clone_text_only(src)
            _fill_paragraph(c, item)
            anchor.addnext(c)
            anchor = c
        new_len = max(_item_len(x) for x in items)
        if context_of(p)["where"] == "table" and old.strip() and new_len > max(12, len(old) * 1.6):
            warns.append(f"{pid}: 표 칸 글자 수 {len(old)}→{new_len}. 칸이 넘치는지 한글에서 확인하세요.")
    for p in removals:
        if p.getparent() is not None:
            p.getparent().remove(p)
    return warns


def preview_from(pkg: Package) -> str:
    out = []
    for _, p in all_paragraphs(pkg):
        if context_of(p)["where"] in ("body", "table"):
            t = para_text(p).strip()
            if t:
                out.append(t)
    return "\n".join(out)


# ---------------------------------------------------------------- 점검

def check(path: str, template: str | None = None) -> int:
    problems = 0
    with zipfile.ZipFile(path) as z:
        first = z.infolist()[0]
        if first.filename != "mimetype" or first.compress_type != zipfile.ZIP_STORED:
            print("✗ mimetype이 첫 항목·무압축이 아닙니다 (한글이 열지 못할 수 있음)")
            problems += 1
        for n in z.namelist():
            if n.endswith((".xml", ".hpf", ".rdf")):
                try:
                    etree.fromstring(z.read(n))
                except etree.XMLSyntaxError as e:
                    print(f"✗ {n}: XML 오류 {e}")
                    problems += 1
    pkg = Package(path)
    rows = {r["id"]: r for r in describe(pkg)}
    stale = 0
    for name in pkg.sections():
        for p in pkg.tree(name).getroot().iter("{%s}p" % HP):
            lsa = [c for c in p if ln(c) == "linesegarray"]
            segs = len(lsa[0]) if lsa else 0
            if segs == 1 and len(para_text(p)) > 60:
                stale += 1
    if stale:
        print(f"! 긴 문단 {stale}개가 줄 배치 캐시 1줄로 남아 있음 (글자 겹침 위험)")
    leftovers = [r for r in rows.values() if re.search(r"OOO|○○○|00억|홍길동|POINT|폰트_|\(예시\)", r["text"])]
    for r in leftovers:
        print(f"! {r['id']}: 양식 예시 문구가 남은 것 같습니다 → {r['text'][:60]}")
    if template:
        base = {r["id"]: r for r in describe(Package(template))}
        same = [i for i, r in rows.items() if i in base and r["text"].strip() and r["text"] == base[i]["text"]
                and r["role"] == "body" and len(r["text"]) > 15]
        for i in same:
            print(f"· {i}: 양식 원문 그대로 → {rows[i]['text'][:60]}")
    print(f"{'✓ 구조 이상 없음' if not problems else f'✗ 구조 문제 {problems}건'} · 문단 {len(rows)}개")
    return problems


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description="HWPX 양식 자동 채우기")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("inspect", help="문단 지도 출력")
    a.add_argument("hwpx")
    a.add_argument("--json", help="JSON으로 저장할 경로")
    a.add_argument("--all", action="store_true", help="머리말·꼬리말·빈 줄까지 모두 표시")
    b = sub.add_parser("fill", help="내용 JSON으로 채우기")
    b.add_argument("hwpx")
    b.add_argument("content")
    b.add_argument("-o", "--out", required=True)
    c = sub.add_parser("check", help="결과 파일 점검")
    c.add_argument("hwpx")
    c.add_argument("--template")
    args = ap.parse_args(argv)

    if args.cmd == "inspect":
        pkg = Package(args.hwpx)
        rows = describe(pkg)
        if args.json:
            Path(args.json).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        shown = rows if args.all else [r for r in rows if r["text"].strip() or r["objects"] or r["where"] == "table"]
        sys.stdout.write(outline_md(pkg, shown))
    elif args.cmd == "fill":
        pkg = Package(args.hwpx)
        content = json.loads(Path(args.content).read_text(encoding="utf-8"))
        content = {k: v for k, v in content.items() if not k.startswith("_")}
        for w in fill(pkg, content):
            print("!", w)
        pkg.save(args.out, preview_text=preview_from(pkg))
        print(f"저장: {args.out} ({len(content)}개 문단 반영)")
    elif args.cmd == "check":
        sys.exit(1 if check(args.hwpx, args.template) else 0)


if __name__ == "__main__":
    main()
