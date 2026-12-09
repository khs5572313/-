const pptxgen = require("pptxgenjs");
const fs = require("fs");
const { applyTheme } = require("/root/.claude/skills/synced/acccd04d-f237-4c35-a110-3355e5ea6193_8c0d59b4-9dc1-4ac5-887e-455e1b9b088f/pptx/scripts/apply_theme.js");

const OUT_DIR = "/home/user/-/예체능입시고찰";
const OUT = OUT_DIR + "/03_예체능입시고찰_PPT.pptx";

const THEME = {
  name: "Yechae Ipsi",
  headFontFace: "Malgun Gothic",
  bodyFontFace: "Malgun Gothic",
  colors: {
    dk1: "1A1A2E", lt1: "FFFFFF", dk2: "23264A", lt2: "F1F2F6",
    accent1: "F25F4C", accent2: "F2B134", accent3: "2A9D8F",
    accent4: "6C63FF", accent5: "8D8FA8", accent6: "E9C46A",
    hlink: "2A9D8F", folHlink: "6C63FF",
  },
};
const H = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.title = "예체능 대입 입시에 대한 고찰";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------- Layouts ----------
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: 0.8, y: 1.6, w: 11.7, h: 0.5, fontSize: 18, bold: true, color: C.accent2, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", align: "left", x: 0.8, y: 2.2, w: 11.7, h: 1.9, fontSize: 48, bold: true, color: C.background1, valign: "top", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: 0.8, y: 4.3, w: 11.7, h: 1.2, fontSize: 22, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "tag", type: "body", x: 0.6, y: 0.35, w: 9, h: 0.4, fontSize: 14, bold: true, color: C.accent1, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", align: "left", x: 0.6, y: 0.75, w: 12.1, h: 0.85, fontSize: 32, bold: true, color: C.text2, valign: "top", margin: 0 }, text: "" } },
    { text: { text: "예체능 대입 입시에 대한 고찰", options: { x: 0.6, y: 7.05, w: 6, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

pres.defineSlideMaster({
  title: "STATEMENT_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "tag", type: "body", x: 0.8, y: 0.6, w: 11.7, h: 0.4, fontSize: 16, bold: true, color: C.accent2, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", align: "left", x: 0.8, y: 1.1, w: 11.7, h: 1.0, fontSize: 36, bold: true, color: C.background1, valign: "top", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

// ---------- helpers ----------
const NOTES = [];
let slideNo = 0;
function newSlide(master, section, tag, title, note) {
  slideNo++;
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  if (tag) s.addText(tag, { placeholder: master === "TITLE_DARK" ? "kicker" : "tag" });
  s.addText(title, { placeholder: "title" });
  s.addNotes(note);
  NOTES.push({ no: slideNo, section, title, note });
  return s;
}
function shadow() { return { type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 }; }
function card(s, x, y, w, h, fill, name) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill || C.background2 }, line: { color: fill || C.background2 }, shadow: shadow(), objectName: name || "card" });
}
function dot(s, x, y, d, label, fill, fontSize) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: "badge" });
  s.addText(label, { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: fontSize || 16, bold: true, color: C.background1, margin: 0, isTextBox: true });
}
function txt(s, text, o) { s.addText(text, Object.assign({ isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 15 }, o)); }
function source(s, text) { txt(s, "출처: " + text, { x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 10, color: C.accent5, valign: "bottom" }); }
const chartFont = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", legendFontFace: "+mn-lt" };

// ================= SLIDES =================
// 1. Cover
pres.addSection({ title: "오프닝" });
{
  const s = newSlide("TITLE_DARK", "오프닝", "입시 고찰 시리즈 · 예체능 편", "예체능 대입 입시에 대한 고찰",
`[오프닝 0:00~0:40]
안녕하세요. 오늘은 예체능, 그중에서도 미술 입시를 준비하는 학생과 학부모님께 꼭 드리고 싶은 이야기를 가져왔습니다.
상담을 하다 보면 가장 많이 듣는 말이 있습니다. "저는 수시 실기로 끝낼 거예요." 그리고 또 하나. "정시는 생각 안 해요."
오늘은 이 두 문장이 실제 입시 데이터로 보면 어떤 의미인지, 그리고 예고·예술중점고·일반고 학생, 전문대까지 포함해서 현실적인 방향은 무엇인지 차분하게 고찰해 보겠습니다.`);
  s.addText("수시 실기만으로 끝낼 수 있는가 · 정시와 전문대까지 다시 보기", { placeholder: "sub" });
  dot(s, 10.9, 5.6, 0.55, "", C.accent1);
  dot(s, 11.6, 5.6, 0.55, "", C.accent2);
  dot(s, 12.3, 5.6, 0.55, "", C.accent3);
}

// 2. Hook stat
{
  const s = newSlide("STATEMENT_DARK", "오프닝", "질문 하나", "실기전형인데, 실기장 입장 학생의 내신 평균이",
`[훅 0:40~1:30]
숫자 하나 보시죠. 2.07. 서울과학기술대학교 산업디자인 수시 실기전형에서 1단계를 통과한 학생들의 내신 평균으로 공개된 수치입니다.
실기전형인데 평균이 2등급 초반입니다. 이 전형은 1단계에서 학생부 100%로 8배수를 먼저 뽑고, 그 학생들만 2단계 실기를 봅니다.
무슨 뜻일까요? 그림을 아무리 잘 그려도, 내신이 받쳐주지 않으면 실기 시험장에 들어갈 기회조차 없다는 뜻입니다.
"실기로 승부하겠다"는 말, 오늘 그 말을 데이터로 하나씩 따져보겠습니다.`);
  txt(s, "2.07", { x: 0.8, y: 2.4, w: 6, h: 2.2, fontSize: 140, bold: true, color: C.accent1, fontFace: "Arial" });
  txt(s, "등급", { x: 5.3, y: 3.6, w: 2, h: 0.9, fontSize: 40, bold: true, color: C.background1 });
  card(s, 7.6, 2.6, 4.9, 2.1, C.background1);
  txt(s, [
    { text: "서울과기대 산업디자인 · 수시 실기", options: { bold: true, color: C.text2, fontSize: 16, breakLine: true } },
    { text: "1단계 학생부 100% (8배수)", options: { color: C.text1, fontSize: 15, breakLine: true } },
    { text: "→ 2단계 실기 100%", options: { color: C.text1, fontSize: 15, breakLine: true } },
    { text: "1단계 통과자 평균 2.07 / 최저 2.51", options: { color: C.accent1, bold: true, fontSize: 15 } },
  ], { x: 7.9, y: 2.85, w: 4.4, h: 2.2, paraSpaceAfter: 6 });
  txt(s, "실기를 보기도 전에, 내신이 먼저 거른다", { x: 0.8, y: 5.6, w: 11.7, h: 0.6, fontSize: 24, bold: true, color: C.accent2 });
  txt(s, "출처: 미대 입시 정보 사이트 공개 1단계 통계(9등급 기준) · 대학 공식 입결로 재확인 후 사용", { x: 0.8, y: 6.6, w: 11.7, h: 0.35, fontSize: 10, color: C.accent5 });
}

// 3. Executive summary
{
  const s = newSlide("CONTENT", "오프닝", "오늘의 결론 먼저", "세 가지만 기억하세요",
`[결론 선공개 1:30~2:30]
결론부터 말씀드리겠습니다. 세 가지입니다.
첫째, "수시 실기 하나로 끝낸다"는 전략이 성립하는 학생은 실기가 최상위권인 일부뿐입니다. 나머지는 내신 필터에 먼저 걸립니다.
둘째, 정시는 피해야 할 대상이 아니라 '조건부 기회'입니다. 조건은 하나, 국어·영어·탐구 기준 수능 3등급 이내를 만들 수 있느냐입니다.
셋째, 전문대도 "정시로 가면 더 좋은 곳 간다"는 말은 상위 전문대에선 오히려 반대입니다. 진짜 틈새는 수능 이후에 원서를 받는 '수시 2차'입니다. 단, 여기엔 함정이 있습니다.
지금부터 하나씩 근거를 보여드리겠습니다.`);
  const items = [
    ["1", "수시 실기 '단독' 전략은\n실기 최상위만의 전략", "나머지는 실기 전에 내신 1단계에서 걸러진다", C.accent1],
    ["2", "정시는 기피가 아니라\n조건부 기회", "조건: 국·영·탐 수능 3등급 이내", C.accent3],
    ["3", "전문대의 틈새는\n정시가 아니라 수시 2차", "단, 합격하면 4년제 정시 지원 불가", C.accent2],
  ];
  items.forEach((it, i) => {
    const x = 0.6 + i * 4.15;
    card(s, x, 1.95, 3.85, 4.4, C.background2);
    dot(s, x + 0.35, 2.3, 0.75, it[0], it[3], 24);
    txt(s, it[1], { x: x + 0.35, y: 3.3, w: 3.2, h: 1.3, fontSize: 20, bold: true, color: C.text2 });
    txt(s, it[2], { x: x + 0.35, y: 4.8, w: 3.2, h: 1.2, fontSize: 15, color: C.text1 });
  });
}

// 4. Recruitment numbers chart
pres.addSection({ title: "1. 숫자로 보는 구조" });
{
  const s = newSlide("CONTENT", "1. 숫자로 보는 구조", "01 숫자로 보는 구조", "실기 전형 인원은 수시에 83%가 몰려 있다",
`[구조 1 2:30~3:40]
먼저 전체 구조입니다. 대교협 시행계획 기준 2027학년도 실기·실적 위주 전형은 수시 21,954명, 정시 4,574명입니다. 정시는 전년보다 152명 줄었습니다.
비율로 보면 수시가 약 83%, 정시가 약 17%입니다. 그러니 학생들이 "정시는 자리도 없다"고 생각하는 것, 이해합니다.
그런데 여기에 첫 번째 함정이 있습니다. 수시는 6장을 쓰고, 정시는 3장을 씁니다. 수시 경쟁률은 한 학생이 여러 곳에 중복 지원해서 부풀려진 '명목 경쟁률'입니다.
인원이 많다는 것과 합격이 쉽다는 것은 전혀 다른 이야기입니다.
참고로 이 숫자는 체육특기자 같은 실적 전형까지 포함한 전 계열 합계라는 점, 꼭 말씀드립니다.`);
  s.addChart(pres.charts.BAR, [
    { name: "수시", labels: ["2026학년도", "2027학년도"], values: [21865, 21954] },
    { name: "정시", labels: ["2026학년도", "2027학년도"], values: [4726, 4574] },
  ], Object.assign({
    x: 0.6, y: 1.8, w: 7.4, h: 4.7, barDir: "col", barGrouping: "clustered",
    chartColors: [H.dk2, H.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0",
    dataLabelColor: H.dk1, dataLabelFontSize: 13, catAxisLabelColor: H.dk1, catAxisLabelFontSize: 14,
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "t", legendFontSize: 13, legendColor: H.dk1,
    showTitle: true, title: "실기·실적 위주 전형 모집인원(명)", titleFontSize: 14, titleColor: H.dk2,
  }, chartFont));
  card(s, 8.4, 1.9, 4.3, 2.1, C.background2);
  txt(s, "17%", { x: 8.7, y: 2.05, w: 3.8, h: 1.1, fontSize: 54, bold: true, color: C.accent1, fontFace: "Arial" });
  txt(s, "2027 정시 비중 (전년 대비 −152명)", { x: 8.7, y: 3.2, w: 3.8, h: 0.6, fontSize: 14, color: C.text1 });
  card(s, 8.4, 4.3, 4.3, 2.1, C.background2);
  txt(s, [
    { text: "함정", options: { bold: true, color: C.accent1, fontSize: 18, breakLine: true } },
    { text: "수시 6장 vs 정시 3장. 수시 경쟁률은 중복 지원으로 부풀려진 '명목' 경쟁률", options: { fontSize: 15, color: C.text1 } },
  ], { x: 8.7, y: 4.5, w: 3.8, h: 1.8, paraSpaceAfter: 6 });
  source(s, "한국대학교육협의회 2027학년도 대학입학전형 시행계획(2025.4.30.) · 전 계열, 실적 전형 포함");
}

// 5. Susi vs Jeongsi structure table
{
  const s = newSlide("CONTENT", "1. 숫자로 보는 구조", "01 숫자로 보는 구조", "수시와 정시는 '거르는 기준'이 다르다",
`[구조 2 3:40~4:40]
수시와 정시의 차이를 표로 정리했습니다.
가장 중요한 줄은 '1차 필터'입니다. 수시 실기 중 단계형 전형은 내신으로 먼저 거르고, 정시는 수능으로 거릅니다. 즉, 수시냐 정시냐는 결국 "나는 내신으로 걸러질 사람인가, 수능으로 걸러질 사람인가"의 문제입니다.
그리고 마지막 줄. 수시에 합격하면 정시는 쓸 수 없습니다. 흔히 '수시 납치'라고 하죠. 이 규칙이 뒤에서 정시를 해석하는 핵심 열쇠가 됩니다.`);
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 15, align: "center", valign: "middle" } });
  const cell = (t, o) => ({ text: t, options: Object.assign({ fontSize: 14, color: C.text1, valign: "middle" }, o || {}) });
  const lab = (t) => cell(t, { bold: true, color: C.text2, fill: { color: C.background2 } });
  s.addTable([
    [hdr("구분"), hdr("수시 실기"), hdr("정시 실기")],
    [lab("지원 횟수"), cell("6회 (실기일 겹치면 실제 3~5회)"), cell("3회 (가·나·다군)")],
    [lab("1차 필터"), cell("내신 (단계형) 또는 없음 (일괄합산)", { bold: true, color: C.accent1 }), cell("수능 점수", { bold: true, color: C.accent1 })],
    [lab("경쟁률"), cell("인기 학과 수십 대 1 (명목)"), cell("대체로 낮음, 인기 학과는 예외")],
    [lab("실기 성격"), cell("대학별 유형·당일 주제"), cell("실기 최저 기준 둔 대학 있음")],
    [lab("합격 후"), cell("정시 지원 불가 (수시 납치)", { bold: true }), cell("제약 없음")],
  ], { x: 0.6, y: 1.9, w: 12.1, colW: [2.3, 4.9, 4.9], rowH: 0.7, border: { type: "solid", pt: 1, color: "D9DBE5" }, objectName: "compareTable" });
  source(s, "대학별 모집요강 일반 원칙 · 경쟁률 경향은 2026 수시·정시 공개 경쟁률 기반 해석");
}

// 6. Stage-type practical: SeoulTech chart
pres.addSection({ title: "2. 수시 실기·비실기의 진실" });
{
  const s = newSlide("CONTENT", "2. 수시 실기·비실기의 진실", "02 수시 실기의 진실", "단계형 실기전형: 내신이 '입장권'이다",
`[수시 1 4:40~5:50]
서울과기대 실기전형을 학과별로 보겠습니다. 1단계 학생부 100%로 8배수, 2단계 실기 100%입니다.
1단계 통과자 평균이 산업디자인 2.07, 시각디자인 2.12. 2024학년도 자료로 금속공예디자인 2.67, 도예 2.82, 조형예술 3.29입니다.
보시면 디자인 계열은 2등급 초반, 공예·순수 계열은 2등급 후반에서 3등급 초반입니다. 같은 대학 안에서도 학과에 따라 입장권 가격이 다릅니다.
그래서 일반고 학생에게 단계형 전형은 오히려 무기입니다. 실기 최상위권 예고생과 정면승부 하기 전에, 내신에서 먼저 이길 수 있으니까요.
반대로 내신이 3등급 중반 아래라면, 이 유형의 전형은 지원 리스트에서 과감히 빼는 것이 맞습니다.`);
  s.addChart(pres.charts.BAR, [
    { name: "1단계 통과자 평균 등급", labels: ["산업디자인", "시각디자인", "금속공예디자인*", "도예*", "조형예술*"], values: [2.07, 2.12, 2.67, 2.82, 3.29] },
  ], Object.assign({
    x: 0.6, y: 1.8, w: 7.6, h: 4.7, barDir: "bar", chartColors: [H.accent3],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelColor: H.dk1, dataLabelFontSize: 14,
    catAxisLabelColor: H.dk1, catAxisLabelFontSize: 14, catAxisOrientation: "maxMin",
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 4, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "서울과기대 실기전형 1단계 통과자 내신 평균(9등급)", titleFontSize: 14, titleColor: H.dk2,
  }, chartFont));
  card(s, 8.6, 1.9, 4.1, 4.5, C.background2);
  txt(s, [
    { text: "전형 구조", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "1단계 학생부 100% (8배수)", options: { bullet: true, breakLine: true } },
    { text: "2단계 실기 100%", options: { bullet: true, breakLine: true } },
    { text: "판단 기준", options: { bold: true, fontSize: 18, color: C.accent1, breakLine: true } },
    { text: "내신 2등급대 + 실기 상위권 → 적극 지원", options: { bullet: true, breakLine: true } },
    { text: "내신 3등급 중반 이하 → 리스트에서 제외", options: { bullet: true } },
  ], { x: 8.9, y: 2.15, w: 3.6, h: 4.1, fontSize: 15, paraSpaceAfter: 8 });
  source(s, "미대 입시 정보 사이트 공개 통계(* 2024학년도) · 서울과기대 입학처 입결로 재확인 필요");
}

// 7. Non-practical
{
  const s = newSlide("CONTENT", "2. 수시 실기·비실기의 진실", "02 비실기 전형", "비실기는 '평균'이 아니라 '분포'를 봐야 한다",
`[수시 2 5:50~7:00]
다음은 실기 없이 서류와 면접으로 뽑는 비실기 전형입니다.
홍익대 미술우수자 전형은 1단계 교과 20, 서류 80으로 3배수를 뽑고, 2단계 서류 40, 면접 60입니다. 실기고사가 없습니다.
국민대 학생부종합 2024 입결을 보면 시각디자인 평균이 3.09등급입니다. 이 숫자만 보면 "3등급이면 되겠네" 싶죠.
그런데 같은 자료에서 10명 중 9등까지는 전부 2등급대였다고 합니다. 평균을 끌어내린 건 극소수의 예외입니다.
그래서 비실기는 현실적으로 9등급 기준 '2등급 이내'가 핵심이라는 판단, 저는 인서울 상위권 기준에서는 맞다고 봅니다. 여기에 미술 관련 동아리, 세특, 진로활동이 일관되게 쌓여 있어야 합니다.`);
  card(s, 0.6, 1.9, 5.8, 4.5, C.background2);
  txt(s, "홍익대 미술우수자 (2026)", { x: 0.9, y: 2.1, w: 5.2, h: 0.5, fontSize: 18, bold: true, color: C.text2 });
  dot(s, 0.9, 2.85, 0.6, "1", C.text2);
  txt(s, "교과 20% + 서류 80%\n→ 3배수", { x: 1.7, y: 2.8, w: 4.4, h: 0.9, fontSize: 16 });
  dot(s, 0.9, 3.95, 0.6, "2", C.accent1);
  txt(s, "서류 40% + 면접 60%\n→ 최종", { x: 1.7, y: 3.9, w: 4.4, h: 0.9, fontSize: 16 });
  txt(s, "실기고사 없음 · 생기부의 미술 기록과 면접이 당락", { x: 0.9, y: 5.2, w: 5.2, h: 0.9, fontSize: 15, bold: true, color: C.accent3 });

  card(s, 6.8, 1.9, 5.9, 4.5, C.background1);
  txt(s, "국민대 학생부종합 시각디자인 (2024)", { x: 7.1, y: 2.1, w: 5.4, h: 0.5, fontSize: 18, bold: true, color: C.text2 });
  txt(s, "3.09", { x: 7.1, y: 2.75, w: 2.6, h: 1.1, fontSize: 54, bold: true, color: C.accent5, fontFace: "Arial" });
  txt(s, "평균 등급", { x: 7.1, y: 3.85, w: 2.6, h: 0.4, fontSize: 14, color: C.accent5 });
  txt(s, "2등급대", { x: 9.8, y: 2.75, w: 2.8, h: 1.1, fontSize: 44, bold: true, color: C.accent1 });
  txt(s, "10명 중 9명", { x: 9.8, y: 3.85, w: 2.8, h: 0.4, fontSize: 14, color: C.accent1 });
  txt(s, "평균을 끌어내린 건 소수의 예외.\n비실기 인서울 상위권 = 9등급 2등급 이내가 현실선", { x: 7.1, y: 4.6, w: 5.4, h: 1.4, fontSize: 15, bold: true, color: C.text1 });
  source(s, "홍익대 2026 수시 모집요강 요약(산에듀) · 국민대 2024 입결(미대 입시 정보 사이트 공개 자료)");
}

// 8. 5-grade system
{
  const s = newSlide("CONTENT", "2. 수시 실기·비실기의 진실", "02 2028학년도부터 달라지는 것", "'2등급 이내'는 5등급제에선 '1등급'이다",
`[수시 3 7:00~7:50]
여기서 현재 고2, 고1 학생과 학부모님은 꼭 들으셔야 합니다.
지금까지 말씀드린 등급은 전부 9등급제 기준입니다. 9등급제 2등급 이내는 누적 상위 약 11%입니다.
그런데 현재 고2부터 적용되는 5등급제에서 1등급이 상위 10%입니다. 그러니까 "2등급 이내"라는 기준은 5등급제로 바꾸면 사실상 "1등급"입니다.
5등급제 2등급은 상위 34%까지라서, 숫자 2만 보고 안심하시면 완전히 다른 이야기가 됩니다. 입결을 보실 때 반드시 몇 등급제 기준인지부터 확인하세요.`);
  const bars = [
    ["9등급제 1등급", 4, C.accent5], ["9등급제 2등급 이내", 11, C.accent1], ["5등급제 1등급", 10, C.accent1], ["5등급제 2등급 이내", 34, C.accent5],
  ];
  bars.forEach((b, i) => {
    const y = 2.0 + i * 1.05;
    txt(s, b[0], { x: 0.6, y: y + 0.15, w: 3.2, h: 0.5, fontSize: 16, bold: true, color: C.text2 });
    const w = 6.0 * b[1] / 34;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 3.9, y, w, h: 0.75, rectRadius: 0.1, fill: { color: b[2] }, line: { color: b[2] }, objectName: "pctBar" });
    txt(s, "상위 " + b[1] + "%", { x: 3.9 + w + 0.15, y: y + 0.15, w: 1.6, h: 0.5, fontSize: 16, bold: true, color: C.text1 });
  });
  card(s, 0.6, 6.0, 12.1, 0.55, C.background2);
  txt(s, "입결을 볼 때 첫 질문: \"이건 몇 등급제 기준인가?\"", { x: 0.9, y: 6.08, w: 11.5, h: 0.4, fontSize: 15, bold: true, color: C.accent1 });
}

// 9. Practical ranking
{
  const s = newSlide("CONTENT", "2. 수시 실기·비실기의 진실", "02 실기 서열화", "실기 서열은 '하나'가 아니라 '유형별'로 생긴다",
`[수시 4 7:50~8:50]
흔히 실기는 1등, 2등, 3등으로 서열화되고, 그 서열대로 대학이 정리된다고 말합니다. 절반은 맞습니다.
하지만 서열은 실기 유형별로 따로 생깁니다. 기초디자인에서 1등인 학생이 사고의 전환에서는 중간일 수 있습니다.
그리고 당일 주제와 채점의 변동이 큽니다. 실제로 미대 정시 배치표 사이트조차 "실기 반영 비율에 따라 합격자 점수 편차가 커서 합격을 보장하지 않는다"고 밝힙니다.
그래서 저는 이렇게 판단하시길 권합니다. 같은 유형 안에서 연합 모의 실기 기준 상위 10%면 인서울 실기 일괄합산까지 상향으로 쓰고, 10~30%면 단계형 실기와 정시 실기를 주력으로, 그 아래면 수도권·지방 실기와 전문대를 현실적으로 함께 봅니다.`);
  const types = ["기초디자인", "사고의 전환", "발상과 표현", "소묘·수채화"];
  types.forEach((t, i) => {
    const x = 0.6 + i * 3.05;
    card(s, x, 1.9, 2.8, 1.2, C.background2);
    txt(s, t, { x: x + 0.2, y: 2.25, w: 2.4, h: 0.5, fontSize: 17, bold: true, color: C.text2, align: "center" });
  });
  txt(s, "유형마다 다른 서열 + 당일 주제·채점 변동 → 학원 등수 ≠ 결과", { x: 0.6, y: 3.3, w: 12.1, h: 0.5, fontSize: 16, bold: true, color: C.accent1 });
  const tiers = [
    ["상위 10%", "인서울 실기 일괄합산 상향 지원", C.accent1],
    ["10~30%", "단계형 실기 + 정시 실기 주력", C.accent3],
    ["그 아래", "수도권·지방 실기 + 전문대 병행", C.accent5],
  ];
  tiers.forEach((t, i) => {
    const y = 4.05 + i * 0.85;
    dot(s, 0.6, y, 0.65, String(i + 1), t[2], 18);
    txt(s, t[0], { x: 1.45, y: y + 0.12, w: 2.2, h: 0.45, fontSize: 17, bold: true, color: C.text2 });
    txt(s, t[1], { x: 3.7, y: y + 0.12, w: 8.9, h: 0.45, fontSize: 16 });
  });
  source(s, "같은 유형 내 연합 모의 실기 위치 기준(제안) · 배치표 유의사항: 미대 정시 배치표 사이트(그리날다)");
}

// 10. School types
pres.addSection({ title: "3. 출신고별 전략" });
{
  const s = newSlide("CONTENT", "3. 출신고별 전략", "03 출신고별 전략", "예고·예술중점고·일반고, 강점이 작동하는 전형이 다르다",
`[출신고 8:50~10:10]
예고, 예술중점고, 일반고. 출신고별 합격 비율이 궁금하실 텐데요, 솔직히 말씀드리면 미대에 한정한 출신고별 합격 통계는 공식 자료가 없습니다. 그래서 숫자 대신 구조로 말씀드리겠습니다.
예고는 실기가 강하고 전공 기록이 풍부합니다. 대신 실기 잘하는 친구들끼리 내신 경쟁을 하니 내신이 불리합니다. 실기 일괄합산과 순수미술에서 강합니다.
예술중점고는 일반고 내신 체계에 미술 교과 이수 기록까지 있습니다. 비실기 학생부종합에서 가장 유리한 구조입니다.
일반고 미술 지망생은 내신이 상대적으로 유리하지만 실기와 전공 기록이 약합니다. 그래서 예고생과 실기로 정면승부하지 말고, 내신으로 거르는 단계형 전형과 정시에서 승부하는 게 맞습니다.
한 입시 칼럼에서도 순수미술은 예고가 월등하지만, 디자인 계열은 일반고도 크게 뒤처지지 않는다고 설명합니다.`);
  const cols = [
    ["예고", C.accent1, "내신 불리 · 실기 강 · 기록 풍부", "실기 일괄합산\n순수미술 상위권", "교과 비실기\n내신 1단계 필터 전형"],
    ["예술중점고", C.accent3, "일반고 내신 · 실기 중 · 기록 풍부", "비실기 학생부종합\n(가장 유리)", "최상위 실기\n일괄합산 정면승부"],
    ["일반고 미술 지망", C.accent4, "내신 유리 · 실기 편차 · 기록 빈약", "단계형 실기\n정시 실기·비실기", "전공 기록 경쟁\n학생부종합"],
  ];
  cols.forEach((c, i) => {
    const x = 0.6 + i * 4.15;
    card(s, x, 1.85, 3.85, 4.6, C.background2);
    dot(s, x + 0.3, 2.1, 0.55, "", c[1]);
    txt(s, c[0], { x: x + 1.0, y: 2.15, w: 2.7, h: 0.5, fontSize: 20, bold: true, color: C.text2 });
    txt(s, c[2], { x: x + 0.3, y: 2.85, w: 3.3, h: 0.5, fontSize: 13, color: C.accent5 });
    txt(s, "유리한 전형", { x: x + 0.3, y: 3.45, w: 3.3, h: 0.4, fontSize: 14, bold: true, color: c[1] });
    txt(s, c[3], { x: x + 0.3, y: 3.85, w: 3.3, h: 0.9, fontSize: 16, bold: true });
    txt(s, "불리한 전형", { x: x + 0.3, y: 4.9, w: 3.3, h: 0.4, fontSize: 14, bold: true, color: C.accent5 });
    txt(s, c[4], { x: x + 0.3, y: 5.3, w: 3.3, h: 0.9, fontSize: 15 });
  });
  source(s, "미대 한정 출신고별 합격 통계는 공식 자료 없음 → 전형 구조 기반 분석 · 참고: 내일교육 미대입시 칼럼");
}

// 11. Jeongsi competition chart
pres.addSection({ title: "4. 정시 다시 보기" });
{
  const s = newSlide("CONTENT", "4. 정시 다시 보기", "04 정시 다시 보기", "정시 경쟁률, 낮은 곳도 있고 높은 곳도 있다",
`[정시 1 10:10~11:10]
이제 정시입니다. 정시 실기 경쟁률, 실제로 보겠습니다. 모두 2026학년도 정시 수치입니다.
홍익대 정시 전체 4.86대 1, 서울캠퍼스 디자인학부는 18명 모집에 46명 지원, 2.56대 1이었습니다. 숙명여대 정시 전체는 4.35대 1입니다.
여기까지 보면 "정시가 훨씬 쉽네" 싶으실 겁니다. 그런데 같은 숙명여대 회화과 서양화 전공은 7명 모집에 109명, 15.57대 1이었고, 경희대 나군 실기위주 전형은 45명 모집에 473명, 10.51대 1이었습니다.
그러니까 "정시는 다 낮다"는 말은 틀립니다. 인기 학과, 실기 비중이 높은 학과는 정시에서도 경쟁이 몰립니다.`);
  s.addChart(pres.charts.BAR, [
    { name: "2026 정시 경쟁률", labels: ["홍익대 디자인학부(서울)", "숙명여대 정시 전체", "홍익대 정시 전체", "경희대 나군 실기위주", "숙명여대 서양화"], values: [2.56, 4.35, 4.86, 10.51, 15.57] },
  ], Object.assign({
    x: 0.6, y: 1.8, w: 8.0, h: 4.7, barDir: "bar", chartColors: [H.accent3, H.accent5, H.accent5, H.accent1, H.accent1],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00\"대1\"", dataLabelColor: H.dk1, dataLabelFontSize: 14,
    catAxisLabelColor: H.dk1, catAxisLabelFontSize: 13, catAxisOrientation: "maxMin",
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 19, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "2026학년도 정시 경쟁률 (대 1)", titleFontSize: 14, titleColor: H.dk2,
  }, chartFont));
  card(s, 9.0, 1.9, 3.7, 4.5, C.background2);
  txt(s, [
    { text: "읽는 법", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "전체·디자인 일부는 낮다", options: { bullet: true, breakLine: true } },
    { text: "인기·실기 비중 높은 학과는 정시도 10대1 이상", options: { bullet: true, breakLine: true } },
    { text: "\"정시는 다 쉽다\"는 틀린 말", options: { bullet: true, bold: true, color: C.accent1 } },
  ], { x: 9.3, y: 2.15, w: 3.2, h: 4.0, fontSize: 15, paraSpaceAfter: 10 });
  source(s, "베리타스알파(홍익대) · 숙명여대 공식 보도 · 스마트경제(경희대) · 모두 2026학년도 정시 원서접수 결과");
}

// 12. Opportunity vs risk
{
  const s = newSlide("CONTENT", "4. 정시 다시 보기", "04 정시 다시 보기", "정시의 기회와 위험은 같은 구조에서 나온다",
`[정시 2 11:10~12:20]
그럼 정시는 유리할까요, 불리할까요? 기회와 위험이 동시에 있습니다.
기회부터. 아까 말씀드린 수시 납치 규칙 때문에, 실기와 내신 최상위 학생은 수시에서 먼저 빠져나갑니다. 정시 지원자 집단은 구조적으로 그 아래에서 형성됩니다. 그래서 정시 기피 분위기가 강한 예체능에서는, 수능을 준비한 학생에게 상대적으로 기회가 생깁니다.
위험도 있습니다. 첫째, 정시에는 재수생이 많습니다. 서울대 2026 정시 합격자는 재수 37.8%, 삼수 이상 17.6%였습니다. 미대만의 통계는 아니지만, 미대 재수생은 실기를 1년 더 한 학생들입니다. "정시는 실기가 고만고만한 학생끼리 경쟁한다"는 생각은 위험합니다.
둘째, 수능 비중입니다. 수능 60, 실기 40 구조가 많고, 실기가 총점의 60%에 못 미치면 바로 불합격시키는 대학도 있습니다.`);
  card(s, 0.6, 1.9, 5.9, 4.5, C.background2);
  dot(s, 0.9, 2.15, 0.6, "+", C.accent3, 22);
  txt(s, "기회", { x: 1.7, y: 2.2, w: 4.5, h: 0.5, fontSize: 22, bold: true, color: C.accent3 });
  txt(s, [
    { text: "수시 합격자는 정시 지원 불가 → 실기·내신 최상위가 먼저 빠짐", options: { bullet: true, breakLine: true } },
    { text: "예체능의 정시 기피 → 수능 준비생에게 상대적 기회", options: { bullet: true, breakLine: true } },
    { text: "3장 각각의 경쟁률은 수시보다 낮은 곳이 많음", options: { bullet: true } },
  ], { x: 0.9, y: 3.0, w: 5.3, h: 3.2, fontSize: 15, paraSpaceAfter: 10 });
  card(s, 6.8, 1.9, 5.9, 4.5, C.background2);
  dot(s, 7.1, 2.15, 0.6, "!", C.accent1, 22);
  txt(s, "위험", { x: 7.9, y: 2.2, w: 4.5, h: 0.5, fontSize: 22, bold: true, color: C.accent1 });
  txt(s, [
    { text: "N수생 비중 큼 (서울대 2026 정시: 재수 37.8% + 삼수 이상 17.6%, 전 계열)", options: { bullet: true, breakLine: true } },
    { text: "미대 재수생 = 실기 1년 더 한 학생", options: { bullet: true, breakLine: true } },
    { text: "수능 60 : 실기 40 구조가 많음 · 실기 최저 기준(총점 60% 미만 불합격) 대학 존재", options: { bullet: true } },
  ], { x: 7.1, y: 3.0, w: 5.3, h: 3.2, fontSize: 15, paraSpaceAfter: 10 });
  source(s, "교육을비추다·베리타스알파(서울대 2026 정시) · 대학별 2026 정시 모집요강(명지대 등)");
}

// 13. 2x2 matrix
{
  const s = newSlide("CONTENT", "4. 정시 다시 보기", "04 정시 다시 보기", "정시가 유리한 학생은 '수능 3등급 이내'다",
`[정시 3 12:20~13:20]
그래서 정리하면 이렇습니다. 실기 수준과 수능 수준, 두 축으로 보시면 됩니다.
실기가 최상위라면 수시에서 끝내는 게 맞습니다. 정시까지 갈 필요가 없습니다.
실기가 중상위이고 국어·영어·탐구 평균 3등급 이내라면, 정시가 오히려 유리합니다. 수시 최상위가 빠진 집단에서 수능으로 앞서 나갈 수 있기 때문입니다.
실기가 약해도 수능이 2등급대라면 수능 100% 비실기 정시가 길입니다.
반대로 실기가 중간인데 수능이 4등급 이하라면, 정시도 어렵습니다. 수능 비중을 실기로 뒤집기 힘들기 때문입니다.
그러니까 "애매하면 정시가 유리하다"가 아니라, "수능 3등급 이내를 만들 수 있으면 정시가 유리하다"가 정확한 표현입니다.`);
  // axes labels
  txt(s, "수능 (국·영·탐)", { x: 0.6, y: 1.9, w: 2.0, h: 0.5, fontSize: 14, bold: true, color: C.accent5 });
  txt(s, "실기 →", { x: 11.2, y: 6.2, w: 1.5, h: 0.4, fontSize: 14, bold: true, color: C.accent5, align: "right" });
  txt(s, "3등급 이내", { x: 0.6, y: 3.0, w: 1.8, h: 0.5, fontSize: 15, bold: true, color: C.text2 });
  txt(s, "4등급 이하", { x: 0.6, y: 5.0, w: 1.8, h: 0.5, fontSize: 15, bold: true, color: C.text2 });
  const q = [
    [2.6, 2.4, "실기 약 · 수능 강", "비실기 정시(수능 100%)", C.accent4, C.background2],
    [7.7, 2.4, "실기 중상위 · 수능 3등급 이내", "정시 주력 → 유리", C.accent3, C.background2],
    [2.6, 4.4, "실기 약 · 수능 약", "수도권·지방 실기, 전문대", C.accent5, C.background2],
    [7.7, 4.4, "실기 중상위 · 수능 4등급 이하", "정시 불리 → 수시 비중↑", C.accent1, C.background2],
  ];
  q.forEach((b) => {
    card(s, b[0], b[1], 4.9, 1.8, b[5]);
    dot(s, b[0] + 0.25, b[1] + 0.3, 0.45, "", b[4]);
    txt(s, b[2], { x: b[0] + 0.85, y: b[1] + 0.3, w: 3.9, h: 0.5, fontSize: 15, color: C.text1 });
    txt(s, b[3], { x: b[0] + 0.85, y: b[1] + 0.85, w: 3.9, h: 0.7, fontSize: 19, bold: true, color: C.text2 });
  });
  txt(s, "실기 최상위 → 수시에서 종결", { x: 2.6, y: 6.3, w: 7.5, h: 0.4, fontSize: 14, bold: true, color: C.accent1 });
}

// 14. Junior college overview
pres.addSection({ title: "5. 전문대의 진실" });
{
  const s = newSlide("CONTENT", "5. 전문대의 진실", "05 전문대의 진실", "전문대는 90.7%를 수시로 뽑는다",
`[전문대 1 13:20~14:10]
이제 전문대입니다. "전문대도 정시로 가면 더 좋은 곳에 갈 수 있다"는 말, 따져보겠습니다.
2026학년도 전문대 전체 모집인원 169,940명 중 수시가 90.7%, 정시는 9.3%입니다. 최종 정시 모집은 15,126명이었습니다.
다만 수시에서 못 채운 인원은 정시로 넘어옵니다. 그래서 실제 정시 규모는 계획보다 늘어납니다.
여기서 갈립니다. 학생이 몰리는 상위 전문대는 수시에서 거의 다 채우니 정시로 넘어오는 인원이 적고, 학생이 덜 몰리는 중위권 전문대는 이월 인원이 많습니다.`);
  card(s, 0.6, 1.9, 3.9, 2.4, C.background2);
  txt(s, "90.7%", { x: 0.9, y: 2.05, w: 3.4, h: 1.2, fontSize: 60, bold: true, color: C.text2, fontFace: "Arial" });
  txt(s, "수시 154,195명", { x: 0.9, y: 3.4, w: 3.4, h: 0.5, fontSize: 16, color: C.text1 });
  card(s, 0.6, 4.5, 3.9, 1.95, C.background2);
  txt(s, "9.3%", { x: 0.9, y: 4.6, w: 3.4, h: 1.0, fontSize: 48, bold: true, color: C.accent1, fontFace: "Arial" });
  txt(s, "정시 15,745명 계획 → 최종 15,126명", { x: 0.9, y: 5.65, w: 3.4, h: 0.6, fontSize: 14, color: C.text1 });
  card(s, 4.9, 1.9, 7.8, 4.55, C.background1);
  txt(s, "수시 미충원 → 정시 이월", { x: 5.2, y: 2.1, w: 7.2, h: 0.5, fontSize: 20, bold: true, color: C.text2 });
  const rows = [
    ["상위 전문대", "수시에서 거의 충원 → 이월 적음 → 정시 좁은 문", C.accent1],
    ["중위권 전문대", "이월 많음 → 정시 인원 증가 → 정시가 기회", C.accent3],
  ];
  rows.forEach((r, i) => {
    const y = 2.9 + i * 1.6;
    dot(s, 5.2, y, 0.6, String(i + 1), r[2], 18);
    txt(s, r[0], { x: 6.0, y: y + 0.05, w: 6.4, h: 0.5, fontSize: 18, bold: true, color: r[2] });
    txt(s, r[1], { x: 6.0, y: y + 0.6, w: 6.4, h: 0.8, fontSize: 15 });
  });
  source(s, "전문대교협 2026 시행계획(대학저널) · 한국대학신문 [2026 전문대 정시] 1만5126명 선발");
}

// 15. Kaywon table
{
  const s = newSlide("CONTENT", "5. 전문대의 진실", "05 전문대의 진실", "상위 전문대 정시는 오히려 더 좁다",
`[전문대 2 14:10~15:10]
상위 전문대 사례로 계원예술대학교를 보겠습니다. 2026학년도 정시 모집인원은 전체 265명입니다.
진학사에 공개된 경쟁률을 보면, 영상디자인과는 수시 1차 30.5대 1, 정시는 37.5대 1입니다. 광고·브랜드디자인과도 수시 1차 9.4대 1, 정시 13대 1입니다. 정시가 오히려 더 높습니다. 4년제에서 떨어진 학생들이 좁은 정시 문으로 한꺼번에 몰리기 때문입니다.
그런데 눈여겨볼 칸이 있습니다. 수시 2차. 시각디자인과 2.4대 1, 영상디자인과 3.65대 1입니다.
수시 2차는 수능 이후에 원서를 받습니다. 그리고 전문대 수시는 4년제 수시 6회 제한에 포함되지 않습니다. 진짜 틈새는 여기입니다.
단, 이 수치는 연도 표기가 명확하지 않은 자료라 대학 공식 발표로 꼭 다시 확인해야 합니다.`);
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 16, align: "center", valign: "middle" } });
  const c = (t, o) => ({ text: t, options: Object.assign({ fontSize: 18, align: "center", valign: "middle", color: C.text1 }, o || {}) });
  const lab = (t) => ({ text: t, options: { fontSize: 16, bold: true, color: C.text2, fill: { color: C.background2 }, valign: "middle" } });
  const hot = { bold: true, color: C.accent3, fill: { color: "E3F4F1" } };
  const red = { bold: true, color: C.accent1 };
  s.addTable([
    [hdr("학과"), hdr("수시 1차"), hdr("수시 2차"), hdr("정시")],
    [lab("시각디자인과"), c("26.33"), c("2.4", hot), c("–")],
    [lab("영상디자인과"), c("30.5"), c("3.65", hot), c("37.5", red)],
    [lab("광고·브랜드디자인과"), c("9.4"), c("–"), c("13", red)],
    [lab("디지털미디어디자인과"), c("–"), c("–"), c("15.5", red)],
  ], { x: 0.6, y: 1.9, w: 8.2, colW: [2.8, 1.8, 1.8, 1.8], rowH: 0.8, border: { type: "solid", pt: 1, color: "D9DBE5" }, objectName: "kaywonTable" });
  card(s, 9.2, 1.9, 3.5, 4.0, C.background2);
  txt(s, [
    { text: "핵심", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "정시 > 수시 1차 (영상·광고)", options: { bullet: true, color: C.accent1, bold: true, breakLine: true } },
    { text: "수시 2차가 진짜 틈새", options: { bullet: true, color: C.accent3, bold: true, breakLine: true } },
    { text: "정시 모집 전체 265명", options: { bullet: true } },
  ], { x: 9.5, y: 2.15, w: 3.0, h: 3.6, fontSize: 15, paraSpaceAfter: 10 });
  source(s, "진학사 계원예술대학교 입시정보(연도 표기 불명확 → 대학 공식 발표로 재확인 필수) · 한국대학신문(정시 265명)");
}

// 16. Susi 2nd round trap
{
  const s = newSlide("CONTENT", "5. 전문대의 진실", "05 전문대의 진실", "수시 2차의 함정: 붙으면 4년제 정시는 끝",
`[전문대 3 15:10~16:00]
그런데 수시 2차에는 반드시 아셔야 할 함정이 있습니다.
수시에 합격하면, 전문대 수시라도 4년제 정시에 지원할 수 없습니다.
순서를 보시죠. 수능을 보고, 가채점을 하고, 전문대 수시 2차 원서를 씁니다. 합격하면 그 순간 4년제 정시 카드 3장이 사라집니다.
그래서 전문대 수시 2차를 쓸지 말지는 감으로 정하면 안 됩니다. 수능 가채점 점수를 보고, "내 점수로 4년제 정시 실기에서 갈 곳이 있는가"를 먼저 따져본 다음에 결정해야 합니다.`);
  const steps = [["1", "수능 응시"], ["2", "가채점"], ["3", "전문대 수시 2차 원서"], ["4", "수시 2차 합격"]];
  steps.forEach((st, i) => {
    const x = 0.6 + i * 3.1;
    card(s, x, 2.1, 2.8, 1.9, i === 3 ? C.accent1 : C.background2);
    dot(s, x + 0.2, 2.3, 0.6, st[0], i === 3 ? C.text2 : C.accent3, 18);
    txt(s, st[1], { x: x + 0.2, y: 3.05, w: 2.4, h: 0.8, fontSize: 18, bold: true, color: i === 3 ? C.background1 : C.text2 });
  });
  card(s, 0.6, 4.4, 12.1, 1.9, C.text2);
  txt(s, "4년제 정시 지원 불가 (가·나·다 3장 소멸)", { x: 0.9, y: 4.6, w: 11.5, h: 0.6, fontSize: 24, bold: true, color: C.accent2 });
  txt(s, "→ 2단계 가채점에서 \"4년제 정시 실기로 갈 곳이 있는가\"를 먼저 판단한 뒤 원서를 쓴다", { x: 0.9, y: 5.3, w: 11.5, h: 0.8, fontSize: 17, color: C.background1 });
}

// 17. Types A-D
pres.addSection({ title: "6. 결론과 처방" });
{
  const s = newSlide("CONTENT", "6. 결론과 처방", "06 결론과 처방", "내 유형에 맞는 원서 포트폴리오",
`[처방 1 16:00~17:10]
이제 처방입니다. 네 가지 유형으로 나눠 보겠습니다.
A, 균형형. 내신 2등급대, 실기 상위권, 수능 3등급대. 수시 단계형 실기 3장, 학생부종합 2장, 정시는 보험입니다.
B, 실기 몰빵형. 내신 4등급 이하인데 실기는 최상위. 수시 일괄합산 실기 위주로 쓰되, 반드시 실기 비중이 높은 정시 3장까지 준비하세요.
C, 내신형. 내신 1~2등급 초반, 실기는 약함. 비실기 학생부종합과 교과가 주력입니다.
D, 수능형. 내신·실기는 보통인데 수능이 2등급대. 수시는 꼭 가고 싶은 곳 2~3장만 쓰고, 정시가 주력입니다. 수시 납치를 조심하세요.
여러분은 어디에 해당하시나요?`);
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 15, align: "center", valign: "middle" } });
  const c = (t, o) => ({ text: t, options: Object.assign({ fontSize: 14, valign: "middle", color: C.text1 }, o || {}) });
  const lab = (t, col) => ({ text: t, options: { fontSize: 15, bold: true, color: col, fill: { color: C.background2 }, valign: "middle" } });
  s.addTable([
    [hdr("유형"), hdr("내신"), hdr("실기"), hdr("수능"), hdr("권장 포트폴리오")],
    [lab("A 균형형", C.accent3), c("2등급대"), c("상위권"), c("3등급대"), c("수시 단계형 실기 3 + 학생부종합 2 + 정시 보험")],
    [lab("B 실기 몰빵형", C.accent1), c("4등급 이하"), c("최상위"), c("4등급 이하"), c("수시 일괄합산 실기 + 실기 비중 높은 정시 3장 필수", { bold: true })],
    [lab("C 내신형", C.accent4), c("1~2등급 초반"), c("약함"), c("보통"), c("비실기 학생부종합·교과 주력, 실기는 보조")],
    [lab("D 수능형", C.text2), c("보통"), c("보통"), c("2등급대"), c("수시 2~3장만 + 정시 주력 (수시 납치 주의)", { bold: true })],
  ], { x: 0.6, y: 1.9, w: 12.1, colW: [2.2, 1.6, 1.4, 1.5, 5.4], rowH: 0.85, border: { type: "solid", pt: 1, color: "D9DBE5" }, objectName: "typeTable" });
  source(s, "등급은 9등급제 기준 · 5등급제 학년은 '2등급 이내' ≈ '1등급'으로 환산해 적용");
}

// 18. Decision flow
{
  const s = newSlide("CONTENT", "6. 결론과 처방", "06 결론과 처방", "수능 가채점 한 장으로 원서 방향을 정한다",
`[처방 2 17:10~18:00]
마지막으로, 수능 직후 가장 중요한 결정 흐름입니다.
국어·영어·탐구 평균 3등급 이내라면 4년제 정시 실기·비실기 3장이 주력입니다. 전문대 수시 2차는 쓰지 않습니다.
4등급대라면 4년제 정시 1~2장을 실기 비중이 높은 곳으로 쓰고, 전문대 수시 2차와 비교해서 결정합니다.
5등급 이하라면 상위 전문대 수시 2차가 주력이고, 정시는 중위권 전문대를 보험으로 씁니다.
이 판단은 수능 다음 날이 아니라, 지금부터 준비해야 합니다.`);
  txt(s, "수능 가채점\n(국·영·탐 평균)", { x: 0.6, y: 3.2, w: 2.6, h: 1.2, fontSize: 18, bold: true, color: C.text2, align: "center", valign: "middle" });
  const fl = [
    ["3등급 이내", "4년제 정시 실기·비실기 3장 주력\n전문대 수시 2차는 쓰지 않음", C.accent3],
    ["4등급대", "4년제 정시 1~2장 (실기 비중 높은 곳)\n+ 전문대 수시 2차와 비교 후 결정", C.accent2],
    ["5등급 이하", "상위 전문대 수시 2차 주력\n정시는 중위권 전문대 보험", C.accent1],
  ];
  fl.forEach((f, i) => {
    const y = 1.9 + i * 1.55;
    s.addShape(pres.shapes.LINE, { x: 3.3, y: 3.8, w: 0.9, h: (y + 0.65) - 3.8, line: { color: "B8BACB", width: 2, endArrowType: "triangle" }, flipV: (y + 0.65) < 3.8, objectName: "flowArrow" });
    card(s, 4.3, y, 8.4, 1.3, C.background2);
    dot(s, 4.55, y + 0.33, 0.65, "", f[2]);
    txt(s, f[0], { x: 5.4, y: y + 0.38, w: 1.9, h: 0.5, fontSize: 19, bold: true, color: C.text2 });
    txt(s, f[1], { x: 7.4, y: y + 0.18, w: 5.1, h: 0.95, fontSize: 14, valign: "middle" });
  });
}

// 19. Closing
{
  const s = newSlide("STATEMENT_DARK", "6. 결론과 처방", "마무리", "실기는 무기, 내신과 수능은 입장권",
`[클로징 18:00~19:00]
오늘 이야기를 한 문장으로 정리하면 이렇습니다. 실기는 무기이고, 내신과 수능은 그 무기를 쓸 수 있는 입장권입니다.
수시 실기 하나에 모든 것을 걸기 전에, 내 내신이 1단계 필터를 통과하는지, 내 수능이 정시 3장을 열어줄 수 있는지 먼저 확인하세요.
영상 설명란에 오늘 말씀드린 A부터 D 유형을 스스로 점검할 수 있는 자가진단 시트를 올려두겠습니다. 내 위치가 애매하다면 상담으로 함께 따져보시죠.
다음 영상에서는 실제 대학별 실기 유형과 정시 반영 비율을 정리해서 보여드리겠습니다. 구독과 알림 설정 부탁드립니다. 감사합니다.`);
  const pts = [
    ["1", "수시 실기 단독 전략 = 실기 최상위만", C.accent1],
    ["2", "정시 = 수능 3등급 이내면 기회", C.accent3],
    ["3", "전문대 = 수시 2차가 틈새, 단 정시 포기 각오", C.accent2],
  ];
  pts.forEach((p, i) => {
    const y = 2.6 + i * 1.05;
    dot(s, 0.8, y, 0.7, p[0], p[2], 20);
    txt(s, p[1], { x: 1.8, y: y + 0.12, w: 10.5, h: 0.5, fontSize: 22, bold: true, color: C.background1 });
  });
  txt(s, "설명란: 유형 A~D 자가진단 시트 · 개별 상담 안내", { x: 0.8, y: 6.0, w: 11.7, h: 0.5, fontSize: 16, color: C.accent2 });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  // write script md
  let md = "# 예체능 대입 입시에 대한 고찰 — 촬영 대본\n\n";
  md += "> 슬라이드 번호와 1:1 대응. PPT 발표자 노트에도 같은 내용이 들어 있습니다. 예상 러닝타임 약 19분(말 속도 분당 300음절 기준).\n\n";
  let cur = "";
  for (const n of NOTES) {
    if (n.section !== cur) { md += `\n## ${n.section}\n\n`; cur = n.section; }
    md += `### 슬라이드 ${n.no}. ${n.title}\n\n${n.note}\n\n`;
  }
  fs.writeFileSync(OUT_DIR + "/02_대본.md", md);
  console.log("done", OUT, NOTES.length);
})();
