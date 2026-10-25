# -*- coding: utf-8 -*-
"""우아건기식 정적 사이트 생성기 → _site/.  사용: python scripts/build_site.py  (data/items.json.gz 필요: scripts/build_data.py)"""
import sys, json, gzip, re, shutil, time, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

A = json.loads(gzip.decompress((ROOT / "data" / "items.json.gz").read_bytes()).decode("utf-8"))
ASOF = "식품의약품안전처 건강기능식품정보"

def table(heads, rows, num=()):
    th = "".join('<th%s>%s</th>' % (' class="num"' if i in num else "", h) for i, h in enumerate(heads))
    body = "".join("<tr>%s</tr>" % "".join('<td%s>%s</td>' % (' class="num"' if i in num else "", v) for i, v in enumerate(r)) for r in rows)
    return '<div class="tbl-wrap"><table class="tbl"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, body)

def chips(items): return '<div class="chips">%s</div>' % "".join('<a class="chip" href="%s">%s</a>' % (u, esc(t)) for t, u in items)
def sl(s): return re.sub(r"[^0-9A-Za-z가-힣]+", "-", s).strip("-") or "x"
def dtf(s): return "%s.%s.%s" % (s[:4], s[4:6], s[6:8]) if len(s) >= 8 else s
def para(s): return "<br>".join(esc(l) for l in s.split("\n") if l.strip())
NOTE = "건강기능식품 정보는 식품의약품안전처 공공데이터를 정리한 참고용입니다. 건강기능식품은 질병의 예방·치료를 위한 의약품이 아니며 기능성은 식약처가 인정한 표시 내용입니다. 질환이 있거나 의약품을 복용 중이면 섭취 전 의사·약사와 상담하세요. 제품 추천·판매를 하지 않습니다."

CATS = [("프로바이오틱스·유산균", ["프로바이오틱스", "유산균", "락토바실러스", "비피도"]), ("홍삼·인삼", ["홍삼", "인삼", "진세노사이드", "흑삼"]), ("오메가3(EPA·DHA)", ["EPA", "DHA", "오메가", "혈중 중성지질", "크릴"]), ("루테인·눈 건강", ["루테인", "지아잔틴", "눈 건강", "시력", "망막", "헤마토코쿠스", "아스타잔틴", "빌베리", "블루베리"]),
        ("간 건강·밀크씨슬", ["밀크씨슬", "실리마린", "간 건강", "간건강"]), ("콜라겐·피부", ["콜라겐", "피부 건강", "피부건강", "히알루론", "피부 보습"]), ("비타민D", ["비타민D", "비타민 D"]), ("비타민C", ["비타민C", "비타민 C"]), ("비타민B·종합비타민", ["비타민B", "비타민 B", "종합비타민", "멀티비타민", "엽산", "비오틴", "나이아신"]),
        ("칼슘·뼈 건강", ["칼슘", "뼈 건강", "뼈건강", "골다공증"]), ("마그네슘", ["마그네슘"]), ("관절·연골", ["관절", "연골", "글루코사민", "MSM", "콘드로이친", "보스웰리아", "초록입홍합"]), ("체지방·다이어트", ["체지방", "가르시니아", "다이어트", "CLA", "공액리놀레산", "L-카르니틴"]),
        ("혈행·콜레스테롤", ["혈행", "콜레스테롤", "혈중 중성지질", "혈소판", "혈압"]), ("기억력·인지", ["기억력", "인지력"]), ("면역력", ["면역력", "면역 기능", "프로폴리스", "베타글루칸"]), ("장 건강·식이섬유", ["식이섬유", "배변", "장 건강", "장건강", "차전자피", "이눌린"]), ("전립선·남성 건강", ["전립선", "쏘팔메토", "정자"]),
        ("갱년기·여성 건강", ["갱년기", "질 건강", "이소플라본", "크랜베리", "여성"]), ("수면·스트레스", ["수면", "스트레스", "긴장", "테아닌"]), ("혈당", ["혈당", "바나바"]), ("치아·잇몸·구강", ["치아", "잇몸", "구강"]), ("모발·손톱", ["모발", "탈모", "손톱"]), ("스피루리나·클로렐라", ["스피루리나", "클로렐라"]), ("위·소화", ["위 점막", "위 건강", "소화", "위장", "매스틱"]), ("피로 개선", ["피로 개선", "피로개선"])]
FORMS = [("정제", ["정제"]), ("분말", ["분말"]), ("연질캡슐", ["연질"]), ("액상", ["액상"]), ("경질캡슐", ["경질"]), ("젤리", ["젤리"]), ("환", ["환"]), ("과립", ["과립"]), ("스틱·포", ["스틱"]), ("필름", ["필름"]), ("농축액", ["농축"])]
FSLUG = {n: sl(n) for n, _ in CATS}; FMSLUG = {n: sl(n) for n, _ in FORMS}

for a in A:
    a["slug"] = sl(a["n"])[:30] + "-" + a["i"]; a["path"] = "/item/%s/" % a["slug"]
    a["year"] = a["dt"][:4] or "미상"
    t = a["fn"] + " " + a["n"]
    a["cats"] = [n for n, kws in CATS if any(k in t for k in kws)]
    s = a["sg"] + " " + a["n"]
    a["forms"] = [n for n, kws in FORMS if any(k in s for k in kws)][:1]
    a["raw"] = "원료로 사용" in a["us"]
A.sort(key=lambda a: (a["dt"], a["n"]), reverse=True)
BY_CAT = collections.defaultdict(list); BY_CO = collections.defaultdict(list); BY_YEAR = collections.defaultdict(list); BY_FORM = collections.defaultdict(list)
for a in A:
    for c in a["cats"]: BY_CAT[c].append(a)
    BY_CO[a["co"]].append(a); BY_YEAR[a["year"]].append(a)
    for f in a["forms"]: BY_FORM[f].append(a)
used = set(); COSLUG = {}
for c in sorted(BY_CO, key=lambda c: -len(BY_CO[c])):
    s = sl(c)[:30]; n = 2; b = s
    while s in used: s = "%s-%d" % (b, n); n += 1
    used.add(s); COSLUG[c] = s
def irow(a): return ['<a href="%s">%s</a>' % (a["path"], esc(a["n"])), '<a href="/company/%s/">%s</a>' % (COSLUG[a["co"]], esc(a["co"])), dtf(a["dt"])]
IH = ["제품", "제조사", "신고일"]
def first_func(a, n=70):
    f = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]|[①-⑨]|\(국문\)|\(영문\).*", " ", a["fn"])).strip()
    return f[:n] + ("…" if len(f) > n else "")

# ── 제품 ──
DUPK = collections.Counter((a["n"], a["co"]) for a in A)
def page_item(a):
    ncat = a["cats"][:4]
    rel = [x for x in (BY_CAT[a["cats"][0]] if a["cats"] else BY_CO[a["co"]]) if x is not a][:5]
    lead = (f"<p class=\"lead\"><b>{esc(a['n'])}</b>은(는) <b>{esc(a['co'])}</b>이(가) {dtf(a['dt'])}에 신고한 {'건강기능식품 <b>원료</b>' if a['raw'] else '건강기능식품'}입니다(신고번호 {a['i']}). "
            f"{('식약처에 신고된 주된 기능성은 ‘' + esc(first_func(a, 90)) + '’입니다. ') if a['fn'] else ''}{('섭취 방법은 ' + esc(a['us'][:80]) + (' ' if a['us'][:80].endswith('.') else '. ')) if a['us'] and not a['raw'] else ''}{('유통기한은 ' + esc(a['ex']) + '입니다.') if a['ex'] else ''}</p>")
    rows = [["제품명", esc(a["n"])], ["제조·판매사", '<a href="/company/%s/">%s</a>' % (COSLUG[a["co"]], esc(a["co"]))], ["신고번호", a["i"]], ["신고일", dtf(a["dt"])]]
    if a["ex"]: rows.append(["유통기한", esc(a["ex"])])
    if a["forms"]: rows.append(["형태", '<a href="/form/%s/">%s</a>' % (FMSLUG[a["forms"][0]], a["forms"][0])])
    if a["pr"]: rows.append(["보관 방법", esc(a["pr"])])
    sec = ""
    if a["fn"]: sec += '<h2 class="group-title">✅ 주된 기능성(식약처 인정 표시)</h2><p class="lead">%s</p>' % para(a["fn"])
    if a["us"] and not a["raw"]: sec += '<h2 class="group-title">💊 섭취 방법</h2><p class="lead">%s</p>' % para(a["us"])
    if a["cn"]: sec += '<h2 class="group-title">⚠️ 섭취 시 주의사항</h2><p class="lead">%s</p>' % para(a["cn"])
    if a["sg"]: sec += '<h2 class="group-title">🔎 성상</h2><p class="lead">%s</p>' % para(a["sg"])
    if a["st"]: sec += '<h2 class="group-title">📏 기준 및 규격</h2><p class="lead">%s</p>' % para(a["st"])
    rl = ('<h2 class="group-title">🔁 비슷한 건강기능식품</h2>' + table(IH, [irow(x) for x in rel])) if rel else ""
    body = f"""
<div class="page-head"><h1>{esc(a['n'])} — 기능성·섭취방법·주의사항</h1><p>{esc(a['co'])} · 신고 {dtf(a['dt'])}</p></div>
{lead}
{ad()}
<h2 class="group-title">📋 제품 정보</h2>
{table(['항목', '내용'], rows)}
{sec}
{rl}
<p class="note">{NOTE}</p>
{chips([(c, "/function/%s/" % FSLUG[c]) for c in ncat] + [(a["co"], "/company/%s/" % COSLUG[a["co"]]), (a["year"] + "년 신고", "/year/%s/" % a["year"])])}
"""
    sfx = (" (%s)" % a["i"][-6:]) if DUPK[(a["n"], a["co"])] > 1 else ""
    write(a["path"], layout(a["path"], f"{a['n']}{sfx} — 건강기능식품 기능성·섭취방법·주의사항 | {a['co']}", f"{a['n']}({a['co']}) 건강기능식품. {('기능성: ' + first_func(a, 60) + '. ') if a['fn'] else ''}섭취방법·주의사항·유통기한·성상 안내(식약처 공공데이터).", body, None,
          [("홈", "/"), ("기능성별", "/function/")] + ([(ncat[0], "/function/%s/" % FSLUG[ncat[0]])] if ncat else []) + [(a["n"], a["path"])]), "0.4")

# ── 허브 ──
def pg(title, h1, sub, lead, lst, path, crumbs, more=None, limit=300, desc=None, faq=None, pr="0.7", cof=True):
    top = lst[:limit]
    body = f"""
<div class="page-head"><h1>{h1}</h1><p>{sub}</p></div>
<p class="lead">{lead}</p>
{ad()}
{(more or '')}
{table(IH, [irow(a) for a in top])}
{('<p class="note">최근 신고순 ' + str(limit) + '개만 표시했습니다.</p>') if len(lst) > limit else ''}
<p class="note">{NOTE}</p>
{chips([("기능성별", "/function/"), ("제조사별", "/company/"), ("제품 형태", "/form/"), ("연도별", "/year/")])}
"""
    write(path, layout(path, title, desc or lead[:140], body, faq, crumbs, coupang=not cof), pr)

def page_cat(c):
    lst = BY_CAT[c]; path = "/function/%s/" % FSLUG[c]; cos = collections.Counter(a["co"] for a in lst).most_common(8)
    more = '<h2 class="group-title">🏭 제품이 많은 제조사</h2>' + chips([("%s %d" % (k, v), "/company/%s/" % COSLUG[k]) for k, v in cos])
    pg(f"{c} 건강기능식품 {len(lst):,}개 — 기능성·섭취방법·제조사", f"{c} 건강기능식품 {len(lst):,}개", "최근 신고순",
       f"<b>{esc(c)}</b> 관련 기능성을 가진 건강기능식품은 식약처 공공데이터에 {len(lst):,}개가 신고되어 있습니다. 제품 이름을 누르면 인정된 기능성, 섭취 방법, 주의사항을 볼 수 있습니다. 이 목록은 제품명이나 기능성 표시에 ‘{esc(c)}’ 관련 문구가 있는 제품입니다.",
       lst, path, [("홈", "/"), ("기능성별", "/function/"), (c, path)], more=more, faq=[(f"{c} 건강기능식품은 몇 개인가요?", f"식약처 공공데이터 기준 {len(lst):,}개입니다."), ("건강기능식품은 의약품인가요?", "아닙니다. 건강기능식품은 인체에 유용한 기능성을 가진 원료로 만든 식품이며 질병의 치료·예방을 위한 의약품이 아닙니다.")],
       desc=f"{c} 건강기능식품 {len(lst):,}개의 기능성·섭취방법·주의사항·제조사(식약처 공공데이터).")

def hub_cat():
    rows = [['<a href="/function/%s/">%s</a>' % (FSLUG[c], esc(c)), "{:,}".format(len(BY_CAT[c]))] for c, _ in CATS if BY_CAT.get(c)]
    body = f"""
<div class="page-head"><h1>기능성별 건강기능식품 — 프로바이오틱스·홍삼·오메가3·루테인</h1><p>식약처 인정 기능성 분류</p></div>
<p class="lead">건강기능식품을 기능성별로 나눠 정리했습니다. 기능성을 누르면 해당 제품 목록과 섭취 방법·주의사항을 볼 수 있습니다. 분류는 제품명과 인정된 기능성 문구에서 키워드로 구분한 것이라 한 제품이 여러 분류에 들어갈 수 있습니다.</p>
{ad()}
{table(['기능성', '제품 수'], rows, (1,))}
<p class="note">{NOTE}</p>
"""
    write("/function/", layout("/function/", "기능성별 건강기능식품 — 프로바이오틱스·홍삼·오메가3·루테인·비타민", f"건강기능식품 {len(A):,}개를 기능성별로 정리했습니다. 프로바이오틱스·홍삼·오메가3·루테인·밀크씨슬·콜라겐·비타민.", body, [("건강기능식품 기능성은 누가 인정하나요?", "식품의약품안전처가 과학적 근거를 평가해 인정한 기능성만 표시할 수 있습니다.")], [("홈", "/"), ("기능성별", "/function/")], coupang=True), "0.9")
    for c, _ in CATS:
        if BY_CAT.get(c): page_cat(c)

def page_form(f):
    lst = BY_FORM[f]; path = "/form/%s/" % FMSLUG[f]
    pg(f"{f} 건강기능식품 {len(lst):,}개 — 제품 목록", f"{f} 형태 건강기능식품 {len(lst):,}개", "최근 신고순", f"성상 정보에 ‘{esc(f)}’ 형태로 표시된 건강기능식품은 {len(lst):,}개입니다. 제품을 누르면 기능성과 섭취 방법을 볼 수 있습니다.", lst, path, [("홈", "/"), ("제품 형태", "/form/"), (f, path)], faq=[(f"{f} 건강기능식품은 몇 개인가요?", f"식약처 공공데이터 기준 {len(lst):,}개입니다.")], desc=f"{f} 형태 건강기능식품 {len(lst):,}개 목록.", pr="0.5")

def hub_form():
    rows = [['<a href="/form/%s/">%s</a>' % (FMSLUG[f], esc(f)), "{:,}".format(len(BY_FORM[f]))] for f, _ in FORMS if BY_FORM.get(f)]
    body = f"""
<div class="page-head"><h1>제품 형태별 건강기능식품 — 정제·분말·캡슐·액상·젤리</h1><p>성상 기준 분류</p></div>
<p class="lead">건강기능식품을 제품 형태별로 정리했습니다. 형태는 성상 정보의 표현을 기준으로 구분했습니다.</p>
{ad()}
{table(['형태', '제품 수'], rows, (1,))}
<p class="note">{NOTE}</p>
"""
    write("/form/", layout("/form/", "제품 형태별 건강기능식품 — 정제·분말·캡슐·액상·젤리", "건강기능식품을 정제·분말·연질캡슐·액상·젤리 등 형태별로 정리.", body, [("건강기능식품 형태는 어떻게 구분하나요?", "성상 정보에 적힌 제형 표현을 기준으로 구분합니다.")], [("홈", "/"), ("제품 형태", "/form/")], coupang=True), "0.7")
    for f, _ in FORMS:
        if BY_FORM.get(f): page_form(f)

def page_year(y):
    lst = BY_YEAR[y]; path = "/year/%s/" % y
    pg(f"{y}년 신고 건강기능식품 {len(lst):,}개 — 제품 목록", f"{y}년 신고 건강기능식품 {len(lst):,}개", "신고일 순", f"{y}년에 식약처에 신고된 건강기능식품은 {len(lst):,}개입니다. 최근 신고순으로 보여 드립니다.", lst, path, [("홈", "/"), ("연도별", "/year/"), (y, path)], faq=[(f"{y}년에 신고된 건강기능식품은 몇 개인가요?", f"{len(lst):,}개입니다.")], desc=f"{y}년 신고 건강기능식품 {len(lst):,}개.", pr="0.5")

def hub_year():
    ys = sorted(BY_YEAR, reverse=True)
    body = f"""
<div class="page-head"><h1>연도별 신고 건강기능식품</h1><p>신고일 기준</p></div>
<p class="lead">건강기능식품을 식약처 신고 연도별로 정리했습니다. 신제품을 찾을 때 최근 연도를 선택하세요.</p>
{ad()}
{chips([("%s년 %s개" % (y, "{:,}".format(len(BY_YEAR[y]))), "/year/%s/" % y) for y in ys])}
<p class="note">{NOTE}</p>
"""
    write("/year/", layout("/year/", "연도별 신고 건강기능식품 — 신제품 찾기", "건강기능식품을 식약처 신고 연도별로 정리했습니다.", body, [("신규 건강기능식품은 어떻게 찾나요?", "최근 연도를 선택하면 신고순으로 보입니다.")], [("홈", "/"), ("연도별", "/year/")]), "0.6")
    for y in ys: page_year(y)

def page_co(c):
    lst = BY_CO[c]; path = "/company/%s/" % COSLUG[c]; cc = collections.Counter(x for a in lst for x in a["cats"]).most_common(5)
    pg(f"{c} 건강기능식품 {len(lst):,}개 — 제품 목록·기능성", f"{esc(c)} 건강기능식품 {len(lst):,}개", "최근 신고순", f"<b>{esc(c)}</b>이(가) 식약처에 신고한 건강기능식품은 {len(lst):,}개입니다{(' (' + ', '.join('%s %d' % (k, v) for k, v in cc) + ')') if cc else ''}. 제품을 누르면 기능성과 섭취 방법을 볼 수 있습니다.",
       lst, path, [("홈", "/"), ("제조사별", "/company/"), (c, path)], faq=[(f"{c} 건강기능식품은 몇 개인가요?", f"식약처 공공데이터 기준 {len(lst):,}개입니다.")], desc=f"{c} 건강기능식품 {len(lst):,}개의 기능성·섭취방법.", pr="0.5" if len(lst) >= 5 else "0.3")

def hub_co():
    cs = sorted(BY_CO, key=lambda c: -len(BY_CO[c]))
    rows = [['<a href="/company/%s/">%s</a>' % (COSLUG[c], esc(c)), "{:,}".format(len(BY_CO[c]))] for c in cs[:300]]
    body = f"""
<div class="page-head"><h1>제조사별 건강기능식품 — {len(cs)}개 업체</h1><p>제품 수 많은 순</p></div>
<p class="lead">건강기능식품을 신고한 업체 {len(cs)}곳을 제품 수 순으로 정리했습니다. 업체를 누르면 제품 목록을 볼 수 있습니다.</p>
{ad()}
{table(['업체', '제품 수'], rows, (1,))}
<p class="note">{NOTE}</p>
"""
    write("/company/", layout("/company/", f"제조사별 건강기능식품 — {len(cs)}개 업체 제품 수", f"건강기능식품 신고 업체 {len(cs)}곳을 제품 수 순으로 정리했습니다.", body, [("건강기능식품 업체는 몇 곳인가요?", f"식약처 공공데이터 기준 {len(cs)}곳입니다.")], [("홈", "/"), ("제조사별", "/company/")], coupang=True), "0.7")
    for c in cs: page_co(c)

def page_guide():
    items = [("건강기능식품이란?", "인체에 유용한 기능성을 가진 원료나 성분을 사용해 만든 식품으로 식약처가 기능성을 인정합니다. 질병의 예방·치료 목적의 의약품과는 다릅니다."), ("기능성 표시 읽는 법", "‘~에 도움을 줄 수 있음’처럼 식약처가 인정한 문구만 표시할 수 있습니다. 인정되지 않은 효능을 내세우는 광고는 주의하세요."),
             ("섭취 시 주의", "질환이 있거나 의약품을 복용 중이면 섭취 전 의사·약사와 상담하세요. 임산부·수유부·영유아는 제품 주의사항을 확인하고 권장 섭취량을 지키세요."), ("이상사례가 생기면", "섭취를 중단하고 전문가와 상담하세요. 식약처 민원 콜센터는 1399입니다."), ("제품 확인 방법", "제품 포장에 ‘건강기능식품’ 마크와 신고번호가 있는지 확인하고 이 사이트에서 신고번호나 제품명으로 기능성 표시를 비교해 보세요.")]
    body = f"""
<div class="page-head"><h1>건강기능식품 안내 — 기능성 표시와 섭취 주의</h1><p>일반 안내</p></div>
<p class="lead">건강기능식품을 고르고 먹을 때 알아 두면 좋은 내용을 정리했습니다. 이 사이트는 제품 추천이나 의료 상담을 제공하지 않습니다.</p>
{ad()}
{''.join('<h2 class="group-title">%d. %s</h2><p class="lead">%s</p>' % (i + 1, t, d) for i, (t, d) in enumerate(items))}
<p class="note">{NOTE}</p>
{chips([("기능성별", "/function/"), ("제조사별", "/company/")])}
"""
    faq = [("건강기능식품과 일반 건강식품의 차이는?", "건강기능식품은 식약처가 기능성을 인정한 제품만 해당하며 일반 건강식품은 기능성 표시가 인정되지 않은 식품입니다."), ("건강기능식품도 부작용이 있나요?", "개인 체질이나 복용 중인 약물에 따라 이상반응이 있을 수 있어 주의사항을 확인해야 합니다.")]
    write("/guide/", layout("/guide/", "건강기능식품 안내 — 기능성 표시 읽는 법과 섭취 주의", "건강기능식품이란, 기능성 표시 읽는 법, 섭취 시 주의사항과 이상사례 대처를 정리했습니다.", body, faq, [("홈", "/"), ("안내", "/guide/")]), "0.7")

def page_home():
    body = f"""
<div class="hero"><h1>💊 건강기능식품 {len(A):,}개 — 기능성·섭취방법·주의사항</h1><p>식약처 신고 제품의 인정 기능성을 쉽게 찾아보세요.</p></div>
{ad()}
<div class="card-grid">
<a class="card" href="/function/"><b>✅ 기능성별</b><span>프로바이오틱스·홍삼·오메가3·루테인</span></a>
<a class="card" href="/company/"><b>🏭 제조사별</b><span>{len(BY_CO)}개 업체</span></a>
<a class="card" href="/form/"><b>💊 제품 형태</b><span>정제·분말·캡슐·액상</span></a>
<a class="card" href="/year/"><b>📅 연도별 신고</b><span>신제품 찾기</span></a>
<a class="card" href="/guide/"><b>📖 안내</b><span>기능성 표시·섭취 주의</span></a>
</div>
<h2 class="group-title">🆕 최근 신고 제품</h2>
{table(IH, [irow(a) for a in A[:10]])}
<p class="lead">우아건기식은 식품의약품안전처 건강기능식품정보 공공데이터로 건강기능식품 {len(A):,}개의 제조사, 신고일, 인정된 기능성, 섭취 방법, 주의사항, 기준·규격을 정리한 사이트입니다. 질병의 치료·예방을 위한 정보나 제품 추천은 제공하지 않으며 자세한 기준은 <a href="/about/">데이터 설명</a>을 참고하세요.</p>
<p class="note">{NOTE}</p>
"""
    faq = [("정보는 어디서 가져오나요?", "식품의약품안전처가 공공데이터포털에 공개한 ‘건강기능식품정보’를 사용합니다."), ("건강기능식품의 효능은 믿을 수 있나요?", "식약처가 인정한 기능성 표시만 정리했으며 개인에 따라 효과가 다를 수 있고 질병 치료 효과를 의미하지 않습니다.")]
    write("/", layout("/", f"우아건기식 — 건강기능식품 {len(A):,}개 기능성·섭취방법·주의사항", f"식약처 신고 건강기능식품 {len(A):,}개의 인정 기능성·섭취방법·주의사항을 기능성·제조사별로 확인하세요.", body, faq), "1.0")

def page_about():
    body = f"""
<div class="page-head"><h1>데이터 설명</h1><p>정보의 출처와 한계</p></div>
<h2 class="group-title">📚 출처</h2><p class="lead">식품의약품안전처 ‘건강기능식품정보’(공공데이터포털 15056760, HtfsInfoService03)의 품목 {len(A):,}건을 사용했습니다. 제조사, 제품명, 신고번호, 신고일, 유통기한, 성상, 섭취 방법, 보관 방법, 섭취 시 주의사항, 주된 기능성, 기준 및 규격을 반영했고 긴 문구는 일부만 표시했습니다. 일부 항목은 완제품이 아닌 ‘건강기능식품 원료’이며 제품 페이지에 원료로 표시했습니다.</p>
<h2 class="group-title">🧭 분류 방법</h2><p class="lead">기능성별·형태별 분류는 제품명과 기능성·성상 문구의 키워드로 자동 구분했으며 한 제품이 여러 기능성에 들어갈 수 있습니다. 분류 결과가 제품의 효능을 보증하지 않습니다.</p>
<h2 class="group-title">⚠️ 한계</h2><p class="lead">{NOTE} 판매 중단·단종 제품이 포함될 수 있고 제품 가격과 판매처, 성분 함량은 제공하지 않습니다.</p>
<h2 class="group-title">📬 문의·정정</h2><p class="lead">오류 제보는 <a href="mailto:ingmaster83@gmail.com">ingmaster83@gmail.com</a> 으로 보내 주세요.</p>
"""
    write("/about/", layout("/about/", "데이터 설명 — 출처와 분류 방법", "우아건기식 데이터 출처(식약처 건강기능식품정보)와 기능성 분류 방법, 한계.", body, None, [("홈", "/"), ("데이터 설명", "/about/")]), "0.5")

def page_privacy():
    body = """
<div class="page-head"><h1>개인정보처리방침</h1></div>
<p class="lead">우아건기식(wooagungi.wooahouse.com, 이하 “서비스”)은 회원가입·로그인을 요구하지 않으며 이용자의 개인정보를 직접 수집하지 않습니다.</p>
<h3>자동 수집 정보</h3><p class="lead">서비스 개선을 위해 Google Analytics로 방문자 수·페이지뷰 등 익명 통계를 수집하며, Google AdSense와 쿠팡 파트너스는 맞춤 광고를 위해 쿠키를 사용할 수 있습니다. 쿠키는 브라우저 설정에서 비활성화할 수 있습니다. (<a href="https://policies.google.com/privacy">Google 개인정보처리방침</a>, <a href="https://policies.google.com/technologies/ads">Google 광고 정책</a>)</p>
<h3>쿠팡 파트너스</h3><p class="lead">일부 페이지에는 쿠팡 파트너스 활동의 일환으로 광고가 포함되어 있으며 이에 따른 수수료를 제공받을 수 있습니다.</p>
<h3>문의</h3><p class="lead"><a href="mailto:ingmaster83@gmail.com">ingmaster83@gmail.com</a></p>
<p class="note">최종 수정일: 2026년 10월 25일</p>
"""
    write("/privacy/", layout("/privacy/", "개인정보처리방침", "우아건기식 개인정보처리방침", body, None, [("홈", "/"), ("개인정보처리방침", "/privacy/")]), sitemap=False)

def make_og():
    f = ROOT / "assets" / "og-image.png"
    if f.exists(): return
    try: from PIL import Image, ImageDraw, ImageFont
    except Exception: return
    im = Image.new("RGB", (1200, 630), (13, 148, 136)); dr = ImageDraw.Draw(im)
    def font(sz):
        for n in ("malgunbd.ttf", "malgun.ttf", "NanumGothicBold.ttf"):
            try: return ImageFont.truetype(n, sz)
            except Exception: pass
        return ImageFont.load_default()
    dr.rounded_rectangle((90, 90, 1110, 540), 40, fill=(255, 255, 255))
    dr.text((150, 150), "우아건기식", font=font(110), fill=(15, 118, 110))
    dr.text((150, 300), "건강기능식품 기능성 · 섭취방법", font=font(54), fill=(31, 41, 55))
    dr.text((150, 380), "주의사항 · 제조사별 목록", font=font(54), fill=(31, 41, 55))
    dr.text((150, 470), "wooagungi.wooahouse.com", font=font(34), fill=(107, 114, 128))
    im.save(f)

def write_sitemaps():
    today = time.strftime("%Y-%m-%d"); per = 45000
    chunks = [WRITTEN[i:i + per] for i in range(0, len(WRITTEN), per)]
    for n, ch in enumerate(chunks, 1):
        urls = "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (BASE, q(p), today, pr) for p, pr in ch)
        (OUT / ("sitemap-%d.xml" % n)).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % urls, encoding="utf-8")
    idx = "".join("<sitemap><loc>%s/sitemap-%d.xml</loc><lastmod>%s</lastmod></sitemap>" % (BASE, n, today) for n in range(1, len(chunks) + 1))
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</sitemapindex>\n' % idx, encoding="utf-8")

def verify():
    import random, urllib.parse
    paths = {p for p, _ in WRITTEN} | {"/privacy/", "/404.html"}
    random.seed(7)
    hubs = [p for p, _ in WRITTEN if not p.startswith("/item/")]; items = [p for p, _ in WRITTEN if p.startswith("/item/")]
    smp = hubs + random.sample(items, 3000); bad = []
    for p in smp:
        t = (OUT / p.strip("/") / "index.html" if p != "/" else OUT / "index.html").read_text(encoding="utf-8")
        for h in re.findall(r'href="(/[^"#?]*)"', t):
            h = urllib.parse.unquote(h)
            if h.startswith("/assets/") or h in paths or h == "/sitemap.xml": continue
            bad.append((p, h))
    print("sample pages", len(smp), "broken", len(bad), bad[:5])

def main():
    t0 = time.time(); make_og()
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    for nf in ROOT.glob("naver*.html"): shutil.copy(nf, OUT / nf.name)
    for i, a in enumerate(A):
        page_item(a)
        if i % 10000 == 0: print(" item", i, round(time.time() - t0), "s", flush=True)
    hub_cat(); hub_form(); hub_year(); hub_co(); page_guide(); page_home(); page_about(); page_privacy()
    write_sitemaps()
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE, encoding="utf-8")
    (OUT / "CNAME").write_text("wooagungi.wooahouse.com\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    nf = layout("/404.html", "페이지를 찾을 수 없습니다", "요청한 페이지를 찾을 수 없습니다.", '<div class="page-head"><h1>페이지를 찾을 수 없습니다</h1></div><div class="chips"><a class="chip" href="/">홈</a><a class="chip" href="/function/">기능성별</a></div>', None, None, noindex=True)
    (OUT / "404.html").write_text(nf, encoding="utf-8")
    print("pages", len(WRITTEN), "elapsed", round(time.time() - t0), "s")
    verify()

if __name__ == "__main__":
    main()
