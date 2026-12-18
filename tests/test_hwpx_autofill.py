"""HWPX 양식 자동 채우기 엔진 테스트 (합성 양식 사용, 한글 프로그램 불필요)."""
import importlib.util
import json
import zipfile
from pathlib import Path

import pytest
from lxml import etree

SPEC = importlib.util.spec_from_file_location(
    "hwpx_autofill", Path(__file__).resolve().parents[1] / "skills/hwpx-autofill/scripts/hwpx_autofill.py")
hx = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hx)

NS = ('xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph" '
      'xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section" '
      'xmlns:hh="http://www.hancom.co.kr/hwpml/2011/head"')
LS = '<hp:linesegarray><hp:lineseg textpos="0" vertpos="0"/></hp:linesegarray>'


def P(*runs, pid="0"):
    body = "".join(f'<hp:run charPrIDRef="{c}">{"<hp:t>%s</hp:t>" % t if t is not None else ""}</hp:run>' for c, t in runs)
    return f'<hp:p id="{pid}" paraPrIDRef="0" styleIDRef="0">{body}{LS}</hp:p>'


SECTION = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes" ?><hs:sec {NS}>
{P(("1", "OOO 신사업 보고서"))}
{P(("2", " □ 헤드라인M 폰트_15 POINT"))}
{P(("3", "  ○ 휴먼명조 폰트_14 POINT"))}
{P(("4", "       ※ "), ("3", "휴먼명조 폰트_11 POINT"), ("3", " "))}
<hp:p id="0" paraPrIDRef="0" styleIDRef="0"><hp:run charPrIDRef="3"><hp:tbl><hp:tr><hp:tc><hp:subList>{P(("3", "맑은 고딕_12"))}</hp:subList><hp:cellAddr colAddr="0" rowAddr="0"/></hp:tc></hp:tr></hp:tbl></hp:run>{LS}</hp:p>
{P(("3", "2026. 2. 14."))}
{P(("3", "삭제할 줄"))}
</hs:sec>'''

HEADER = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes" ?><hh:head {NS}><hh:refList>
<hh:fontfaces><hh:fontface lang="HANGUL"><hh:font id="0" face="HY헤드라인M"/><hh:font id="1" face="휴먼명조"/></hh:fontface></hh:fontfaces>
<hh:charProperties>
<hh:charPr id="1" height="1800"><hh:fontRef hangul="0"/></hh:charPr>
<hh:charPr id="2" height="1500"><hh:fontRef hangul="0"/></hh:charPr>
<hh:charPr id="3" height="1400"><hh:fontRef hangul="1"/></hh:charPr>
<hh:charPr id="4" height="1100"><hh:fontRef hangul="1"/></hh:charPr>
</hh:charProperties></hh:refList></hh:head>'''


@pytest.fixture
def form(tmp_path):
    path = tmp_path / "form.hwpx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/hwp+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("Contents/header.xml", HEADER, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("Contents/section0.xml", SECTION, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("Preview/PrvText.txt", "old")
    return path


def texts(path):
    return [r["text"] for r in hx.describe(hx.Package(path))]


def test_inspect_roles_and_fonts(form):
    rows = {r["id"]: r for r in hx.describe(hx.Package(form))}
    assert rows["s0.p0"]["font"] == "HY헤드라인M" and rows["s0.p0"]["pt"] == 18.0
    assert rows["s0.p0"]["role"] == "title"
    assert rows["s0.p5"]["where"] == "table" and rows["s0.p5"]["cell"] == "r0c0"
    assert rows["s0.p3"]["runs"] is not None


def test_fill_keeps_bullets_and_package(form, tmp_path):
    out = tmp_path / "out.hwpx"
    pkg = hx.Package(form)
    hx.fill(pkg, {
        "s0.p0": "고교학점제 대응 보고서",
        "s0.p1": "추진 배경",                       # □ 자동 유지
        "s0.p2": ["첫째 줄", {"like": "s0.p1", "text": "둘째 묶음"}],
        "s0.p3": "확정 후 기입",                    # ※ run 서식 유지
        "s0.p5": "준비",
        "s0.p6": "2026. 12. 18.",
        "s0.p7": None,
    })
    pkg.save(out, preview_text=hx.preview_from(pkg))
    t = texts(out)
    assert t[0] == "고교학점제 대응 보고서"
    assert t[1] == " □ 추진 배경"
    assert t[2] == "  ○ 첫째 줄"
    assert t[3] == " □ 둘째 묶음"
    assert t[4] == "       ※ 확정 후 기입"
    assert "준비" in t and "2026. 12. 18." in t and "삭제할 줄" not in t

    with zipfile.ZipFile(out) as z:
        first = z.infolist()[0]
        assert first.filename == "mimetype" and first.compress_type == zipfile.ZIP_STORED
        root = etree.fromstring(z.read("Contents/section0.xml"))
        assert "고교학점제" in z.read("Preview/PrvText.txt").decode()
    # 바뀐 문단은 줄 배치 캐시가 지워져야 한다
    for p in root.iter("{%s}p" % hx.HP):
        if "추진 배경" in hx.para_text(p):
            assert not [c for c in p if hx.ln(c) == "linesegarray"]
    assert hx.check(str(out)) == 0


def test_explicit_marker_and_raw(form):
    pkg = hx.Package(form)
    hx.fill(pkg, {"s0.p2": "- 다른 글머리", "s0.p1": {"text": "그대로", "raw": True}})
    t = [hx.para_text(p) for _, p in hx.all_paragraphs(pkg)]
    assert t[2] == "  - 다른 글머리"
    assert t[1] == "그대로"


def test_date_not_treated_as_bullet(form):
    pkg = hx.Package(form)
    hx.fill(pkg, {"s0.p6": "2026년 12월"})
    assert hx.para_text(dict(hx.all_paragraphs(pkg))["s0.p6"]) == "2026년 12월"


def test_table_paragraph_keeps_table(form):
    pkg = hx.Package(form)
    hx.fill(pkg, {"s0.p4": None})
    assert any(hx.ln(e) == "tbl" for e in pkg.tree("Contents/section0.xml").getroot().iter())


def test_unknown_id_and_hwp_rejected(form, tmp_path):
    with pytest.raises(SystemExit):
        hx.fill(hx.Package(form), {"s0.p999": "x"})
    bad = tmp_path / "old.hwpx"
    bad.write_bytes(b"\xd0\xcf\x11\xe0" + b"\0" * 100)  # HWP(OLE) 서명
    with pytest.raises(SystemExit):
        hx.Package(bad)


def test_cli_roundtrip(form, tmp_path):
    content = tmp_path / "c.json"
    content.write_text(json.dumps({"s0.p0": "새 제목"}, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "o.hwpx"
    hx.main(["fill", str(form), str(content), "-o", str(out)])
    assert texts(out)[0] == "새 제목"
