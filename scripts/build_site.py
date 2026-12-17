# -*- coding: utf-8 -*-
"""우아나이 정적 사이트 생성기 → _site/.  사용: python scripts/build_site.py  (기준 연도는 빌드 시점 KST 연도, WOOAAGE_YEAR 로 덮어쓰기)"""
import sys, os, shutil, time, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *
import age as A

YEAR = int(os.environ.get("WOOAAGE_YEAR") or (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).year)
YEARS = list(range(YEAR - 100, YEAR + 1))
AGES = list(range(0, 101))

def table(heads, rows, num=()):
    th = "".join('<th%s>%s</th>' % (' class="num"' if i in num else "", h) for i, h in enumerate(heads))
    body = "".join("<tr>%s</tr>" % "".join('<td%s>%s</td>' % (' class="num"' if i in num else "", v) for i, v in enumerate(r)) for r in rows)
    return '<div class="tbl-wrap"><table class="tbl"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, body)

def chips(items): return '<div class="chips">%s</div>' % "".join('<a class="chip" href="%s">%s</a>' % (u, esc(t)) for t, u in items)
def by(y): return '<a href="/birth/%d년생/">%d년생</a>' % (y, y) if y in YEARS else "%d년생" % y
def near(lst, v, k=4):
    i = lst.index(v); return lst[max(0, i - k): i + k + 1]

NOTE = ("만 나이는 2023년 6월 28일 시행된 만 나이 통일법에 따라 행정·민사 영역의 기본 기준입니다. 세는 나이(태어난 해 1살, 해가 바뀌면 +1)는 법적 효력이 없고 관습으로 쓰이며, 연 나이(기준 연도 − 출생 연도)는 병역·청소년 보호 등 일부 법령에서 쓰입니다.")

SCHOOLS = [("초1", "초등학교 1학년", 7), ("초2", "초등학교 2학년", 8), ("초3", "초등학교 3학년", 9), ("초4", "초등학교 4학년", 10), ("초5", "초등학교 5학년", 11), ("초6", "초등학교 6학년", 12),
           ("중1", "중학교 1학년", 13), ("중2", "중학교 2학년", 14), ("중3", "중학교 3학년", 15), ("고1", "고등학교 1학년", 16), ("고2", "고등학교 2학년", 17), ("고3", "고등학교 3학년", 18),
           ("대1", "대학교 1학년(신입생)", 19), ("대2", "대학교 2학년", 20), ("대3", "대학교 3학년", 21), ("대4", "대학교 4학년", 22)]

# ───────────────────────── 출생연도별 ─────────────────────────
def milestones(y):
    ps = A.pension_start_age(y)
    return [("초등학교 입학", y + 7, "만 6~7세"), ("중학교 입학", y + 13, "만 12~13세"), ("고등학교 입학", y + 16, "만 15~16세"), ("대학수능 응시(고3)", y + 18, "만 17~18세"), ("대학 입학·%02d학번" % ((y + 19) % 100), y + 19, "만 18~19세"),
            ("병역판정검사(만 19세가 되는 해)", y + 19, "만 18~19세"), ("청소년보호법상 성인(연 19세)", y + 19, "만 18~19세"), ("4년제 대학 졸업(군 복무 제외)", y + 23, "만 22~23세"),
            ("법정 정년(만 60세)·환갑", y + 60, "만 59~60세"), ("국민연금 수급 개시(만 %d세)" % ps, y + ps, "만 %d세" % ps), ("기초연금·지하철 무임승차(만 65세)", y + 65, "만 64~65세"), ("칠순(세는 나이 70세)", y + 69, "만 68~69세")]

def page_birth(y):
    path = "/birth/%d년생/" % y
    a = YEAR - y
    gj, cz = A.ganji(y), A.color_zodiac(y)
    lead = (f"<p class=\"lead\"><b>{y}년생</b>은 {YEAR}년 기준 <b>만 {max(a - 1, 0)}세</b>(생일 전) 또는 <b>만 {a}세</b>(생일 후)입니다. 세는 나이는 {a + 1}세, 연 나이는 {a}세이고 {gj} <b>{cz}</b>입니다. "
            f"주민등록번호 앞자리는 {y % 100:02d}로 시작하고 뒷자리 첫 숫자는 {'남 1·여 2' if y < 2000 else '남 3·여 4'}입니다.</p>")
    t1 = table(["나이 종류", f"{y}년생 ({YEAR}년 기준)", "쓰이는 곳"], [["만 나이", f"{max(a - 1, 0)}세(생일 전) · {a}세(생일 후)", "법령·행정·의료 등 공식 기준"], ["세는 나이", f"{a + 1}세", "관습(명절·제사 등)"], ["연 나이", f"{a}세", "병역·청소년보호법 등 일부 법령"]])
    rows = [[n, "%d년" % yr, age, ("지남" if yr < YEAR else "올해" if yr == YEAR else "예정")] for n, yr, age in milestones(y)]
    t2 = table(["인생 이정표", "해당 연도", "나이(대략)", "시점"], rows)
    same = [x for x in range(y - 36, y + 37, 12) if x in YEARS and x != y]
    t3 = table(["출생연도", "띠", "만 나이(생일 후)"], [[by(x), A.color_zodiac(x), "%d세" % (YEAR - x)] for x in sorted(same + [y])])
    nb = table(["출생연도", "만 나이", "세는 나이", "띠"], [[by(x) if x != y else "<b>%d년생</b>" % x, "%d~%d세" % (max(YEAR - x - 1, 0), YEAR - x), "%d세" % (YEAR - x + 1), A.color_zodiac(x)] for x in near(YEARS, y)], (1, 2))
    body = f"""
<div class="page-head"><h1>{y}년생 나이 — 만 {max(a - 1, 0)}~{a}세, {cz} ({YEAR}년 기준)</h1><p>{gj} · 세는 나이 {a + 1}세 · 연 나이 {a}세</p></div>
{lead}
<div class="stat-row"><div class="stat"><small>만 나이</small><b>{max(a - 1, 0)}~{a}세</b></div><div class="stat"><small>세는 나이</small><b>{a + 1}세</b></div><div class="stat"><small>띠</small><b>{A.zodiac(y)}띠</b></div><div class="stat"><small>간지</small><b>{gj}</b></div></div>
{ad()}
<h2 class="group-title">🎂 나이 종류별</h2>
{t1}
<h2 class="group-title">🗓️ 인생 이정표</h2>
{t2}
<h2 class="group-title">🐾 같은 띠 {A.zodiac(y)}띠</h2>
{t3}
<h2 class="group-title">📈 비슷한 출생연도</h2>
{nb}
<p class="note">{NOTE} 이정표 연도는 일반적인 제도 기준이며 개인의 생일·입학 시기·병역 일정에 따라 다를 수 있습니다.</p>
{chips([(f"{A.zodiac(y)}띠 출생연도", "/zodiac/%s띠/" % A.zodiac(y)), ("만 나이 계산기", "/calculator/"), ("출생연도 전체 표", "/birth/"), (f"만 {a}세", "/age/%d세/" % a) if a in AGES else ("몇 살", "/age/")])}
"""
    faq = [(f"{y}년생은 몇 살인가요?", f"{YEAR}년 기준 만 {max(a - 1, 0)}세(생일 전) 또는 만 {a}세(생일 후)이고 세는 나이로는 {a + 1}세입니다."), (f"{y}년생은 무슨 띠인가요?", f"{gj}으로 {cz}입니다."),
           (f"{y}년생은 몇 학번인가요?", f"일반적으로 {y + 19}년에 대학에 입학해 {(y + 19) % 100:02d}학번입니다(재수·휴학 등에 따라 달라짐).")]
    write(path, layout(path, f"{y}년생 나이 — 만 {max(a - 1, 0)}~{a}세, {cz} ({YEAR}년 기준)", f"{y}년생은 {YEAR}년 기준 만 {max(a - 1, 0)}~{a}세, 세는 나이 {a + 1}세, {gj} {cz}. 학번·정년·연금 수령 시기 등 인생 이정표 정리.", body, faq, [("홈", "/"), ("출생연도별", "/birth/"), (f"{y}년생", path)], coupang=(y % 10 == 0)), "0.7" if y % 5 == 0 else "0.6")

def hub_birth():
    rows = [[by(y), "%d~%d세" % (max(YEAR - y - 1, 0), YEAR - y), "%d세" % (YEAR - y + 1), A.ganji(y), A.color_zodiac(y)] for y in reversed(YEARS)]
    body = f"""
<div class="page-head"><h1>출생연도별 나이표 — {YEAR}년 기준 만 나이·세는 나이·띠</h1><p>{YEARS[0]}~{YEAR}년생 · 만 나이 통일법 반영</p></div>
<p class="lead">{YEAR}년 기준으로 출생연도별 <b>만 나이</b>(생일 전·후), 세는 나이, 간지와 띠를 한눈에 정리했습니다. 출생연도를 누르면 학번·정년·연금 수령 시기 같은 인생 이정표도 볼 수 있습니다. 정확한 만 나이는 <a href="/calculator/">만 나이 계산기</a>에 생년월일을 넣어 확인하세요.</p>
{ad()}
{table(['출생연도', '만 나이', '세는 나이', '간지', '띠'], rows, (1, 2))}
<p class="note">{NOTE}</p>
{chips([("몇 살 몇 년생", "/age/"), ("띠별 출생연도", "/zodiac/"), ("학년별 출생연도", "/school/"), ("만 나이 계산기", "/calculator/")])}
"""
    faq = [("만 나이는 어떻게 계산하나요?", "기준일의 연도에서 출생 연도를 뺀 뒤, 올해 생일이 아직 지나지 않았으면 1을 더 뺍니다."), ("만 나이 통일법이란?", "2023년 6월 28일부터 민법·행정기본법에 따라 공식 나이를 만 나이로 통일한 제도입니다.")]
    write("/birth/", layout("/birth/", f"출생연도별 나이표 — {YEAR}년 기준 만 나이·세는 나이·띠", f"{YEARS[0]}~{YEAR}년생 출생연도별 만 나이와 세는 나이, 간지, 띠 표({YEAR}년 기준). 만 나이 통일법 반영.", body, faq, [("홈", "/"), ("출생연도별", "/birth/")], coupang=True), "0.9")

# ───────────────────────── 몇 살 ─────────────────────────
def page_age(n):
    path = "/age/%d세/" % n
    y_after, y_before = YEAR - n, YEAR - n - 1
    lead = (f"<p class=\"lead\"><b>만 {n}세</b>는 {YEAR}년 기준 <b>{y_after}년생</b>(올해 생일이 지난 경우) 또는 <b>{y_before}년생</b>(생일 전)입니다. 세는 나이로 {n}세는 {YEAR - n + 1}년생이고 연 나이 {n}세는 {y_after}년생입니다. "
            f"{y_after}년생은 {A.color_zodiac(y_after)}, {y_before}년생은 {A.color_zodiac(y_before)}입니다.</p>")
    rows = [["만 %d세" % n, "%s / %s" % (by(y_after), by(y_before)), "생일 후 / 생일 전"], ["세는 나이 %d세" % n, by(YEAR - n + 1), "태어난 해 1살"], ["연 나이 %d세" % n, by(y_after), "기준 연도 − 출생 연도"]]
    t = table(["나이", "출생연도", "설명"], rows)
    nb = table(["나이", "만 나이 기준 출생연도(생일 후)", "띠"], [['<a href="/age/%d세/">만 %d세</a>' % (x, x) if x != n else "<b>만 %d세</b>" % x, "%d년생" % (YEAR - x), A.color_zodiac(YEAR - x)] for x in near(AGES, n, 5)], (1,))
    body = f"""
<div class="page-head"><h1>만 {n}세는 몇 년생? — {y_after}년생·{y_before}년생 ({YEAR}년)</h1><p>세는 나이 {n}세는 {YEAR - n + 1}년생</p></div>
{lead}
{ad()}
{t}
<h2 class="group-title">📈 다른 나이</h2>
{nb}
<p class="note">{NOTE}</p>
{chips([("출생연도별 나이표", "/birth/"), ("만 나이 계산기", "/calculator/"), (f"{y_after}년생", "/birth/%d년생/" % y_after) if y_after in YEARS else ("출생연도", "/birth/")])}
"""
    faq = [(f"만 {n}세는 몇 년생인가요?", f"{YEAR}년 기준 생일이 지났으면 {y_after}년생, 생일 전이면 {y_before}년생입니다."), (f"{n}살은 몇 년생인가요?", f"세는 나이 {n}살은 {YEAR - n + 1}년생, 만 {n}세는 {y_after}년생(생일 후)입니다."), ("몇 년생인지 정확히 알려면?", "생년월일을 알면 만 나이 계산기에서 바로 확인할 수 있습니다.")]
    write(path, layout(path, f"만 {n}세는 몇 년생? {y_after}년생·{y_before}년생 ({YEAR}년 기준)", f"만 {n}세는 {YEAR}년 기준 {y_after}년생(생일 후) 또는 {y_before}년생(생일 전). 세는 나이 {n}살은 {YEAR - n + 1}년생. 띠 정리.", body, faq, [("홈", "/"), ("몇 살", "/age/"), (f"만 {n}세", path)]), "0.6" if n % 5 == 0 else "0.5")

def hub_age():
    rows = [['<a href="/age/%d세/">만 %d세</a>' % (n, n), "%d년생 / %d년생" % (YEAR - n, YEAR - n - 1), "%d년생" % (YEAR - n + 1)] for n in range(10, 81, 1) if n % 5 == 0 or n in (19, 20, 25, 28, 33, 35, 38)]
    rows.sort(key=lambda r: int(r[0].split("만 ")[1].split("세")[0]))
    body = f"""
<div class="page-head"><h1>몇 살은 몇 년생? — 나이별 출생연도표 ({YEAR}년)</h1><p>만 나이(생일 후·전)와 세는 나이 기준</p></div>
<p class="lead">나이를 알 때 몇 년생인지 알려 드립니다. {YEAR}년 기준 만 나이는 생일 후이면 {YEAR} − 나이, 생일 전이면 한 해 더 이른 해에 태어난 사람입니다. 세는 나이는 {YEAR} − 나이 + 1년생입니다. 나이를 눌러 띠와 비슷한 나이도 확인하세요.</p>
{ad()}
{table(['나이', '만 나이 기준(생일 후 / 전)', '세는 나이 기준'], rows, (1, 2))}
{chips([("출생연도별 나이표", "/birth/"), ("만 나이 계산기", "/calculator/")])}
"""
    faq = [("30살은 몇 년생인가요?", f"만 30세는 {YEAR - 30}년생(생일 후) 또는 {YEAR - 31}년생(생일 전), 세는 나이 30살은 {YEAR - 29}년생입니다."), ("20살은 몇 년생인가요?", f"만 20세는 {YEAR - 20}년생 또는 {YEAR - 21}년생입니다.")]
    write("/age/", layout("/age/", f"몇 살은 몇 년생? 나이별 출생연도표 ({YEAR}년 기준)", f"{YEAR}년 기준 나이별 출생연도. 만 나이(생일 전·후)와 세는 나이로 30살·40살·50살이 몇 년생인지.", body, faq, [("홈", "/"), ("몇 살", "/age/")], coupang=True), "0.9")

# ───────────────────────── 띠 ─────────────────────────
def page_zodiac(i):
    z = A.ZODIAC[i]; path = "/zodiac/%s띠/" % z
    ys = [y for y in YEARS if (y - 4) % 12 == i]
    rows = [[by(y), A.ganji(y), A.color_zodiac(y), "%d~%d세" % (max(YEAR - y - 1, 0), YEAR - y), "%d세" % (YEAR - y + 1)] for y in reversed(ys)]
    sample = ", ".join("%d" % y for y in reversed(ys[-5:]))
    body = f"""
<div class="page-head"><h1>{z}띠 출생연도 — {sample}년생 ({YEAR}년 기준 나이)</h1><p>{A.BRANCHES[i]}({z}) · 12년마다 돌아오는 띠</p></div>
<p class="lead"><b>{z}띠</b>는 12지의 {A.BRANCHES[i]}에 해당하며 12년마다 돌아옵니다. 최근 {z}띠 해는 {', '.join(str(y) for y in reversed(ys[-3:]))}년이고 {YEAR}년 기준 나이를 아래 표에 정리했습니다. 출생연도를 누르면 자세한 나이와 인생 이정표를 볼 수 있습니다.</p>
{ad()}
{table(['출생연도', '간지', '띠', '만 나이', '세는 나이'], rows, (3, 4))}
<p class="note">띠는 음력 설 기준이 아니라 양력 출생 연도로 단순 계산한 값입니다. 입춘 이전에 태어난 경우 명리학에서는 전년도 띠로 보기도 합니다.</p>
{chips([("12띠 전체", "/zodiac/"), ("출생연도별 나이표", "/birth/"), ("만 나이 계산기", "/calculator/")])}
"""
    faq = [(f"{z}띠는 몇 년생인가요?", f"최근 {z}띠는 {', '.join(str(y) for y in reversed(ys[-4:]))}년생입니다. 12년 간격입니다."), (f"{ys[-1]}년생은 몇 살인가요?", f"{YEAR}년 기준 만 {max(YEAR - ys[-1] - 1, 0)}~{YEAR - ys[-1]}세입니다.")]
    write(path, layout(path, f"{z}띠 출생연도 — {sample}년생 ({YEAR}년 기준 나이)", f"{z}띠는 {sample}년생. {YEAR}년 기준 만 나이·세는 나이와 간지(갑자·병오 등) 전체 표.", body, faq, [("홈", "/"), ("띠", "/zodiac/"), (f"{z}띠", path)]), "0.7")

def hub_zodiac():
    rows = []
    for i, z in enumerate(A.ZODIAC):
        ys = [y for y in YEARS if (y - 4) % 12 == i]
        rows.append(['<a href="/zodiac/%s띠/">%s띠</a>' % (z, z), A.BRANCHES[i], ", ".join("%d" % y for y in reversed(ys[-4:]))])
    body = f"""
<div class="page-head"><h1>띠별 출생연도표 — 12띠 나이 ({YEAR}년 기준)</h1><p>쥐띠부터 돼지띠까지</p></div>
<p class="lead">12지 띠별로 최근 출생연도를 정리했습니다. 띠를 누르면 {YEARS[0]}년부터 {YEAR}년까지 해당 띠의 출생연도와 나이를 볼 수 있습니다. {YEAR}년은 {A.ganji(YEAR)} <b>{A.color_zodiac(YEAR)}</b> 해입니다.</p>
{ad()}
{table(['띠', '지지', '최근 출생연도'], rows)}
{chips([("출생연도별 나이표", "/birth/"), ("몇 살 몇 년생", "/age/")])}
"""
    faq = [("올해는 무슨 띠 해인가요?", f"{YEAR}년은 {A.ganji(YEAR)} {A.color_zodiac(YEAR)} 해입니다."), ("띠는 12년마다 돌아오나요?", "네. 12지(자축인묘진사오미신유술해)가 12년 주기로 반복됩니다.")]
    write("/zodiac/", layout("/zodiac/", f"띠별 출생연도표 — 12띠 나이 ({YEAR}년 기준)", f"쥐띠부터 돼지띠까지 12띠 출생연도와 {YEAR}년 기준 나이. 올해는 {A.ganji(YEAR)} {A.color_zodiac(YEAR)}.", body, faq, [("홈", "/"), ("띠", "/zodiac/")], coupang=True), "0.9")

# ───────────────────────── 학년 ─────────────────────────
def page_school(slug, name, off):
    path = "/school/%s/" % slug; y = YEAR - off
    lead = f"<p class=\"lead\"><b>{name}</b>은 {YEAR}년 기준 <b>{y}년생</b>이 다닙니다({A.color_zodiac(y)}). 같은 해 태어난 학생이 한 학년을 이룹니다. 만 나이로는 {YEAR - y - 1}~{YEAR - y}세입니다.</p>"
    rows = [['<a href="/school/%s/">%s</a>' % (s, n) if s != slug else "<b>%s</b>" % n, "%d년생" % (YEAR - o), A.color_zodiac(YEAR - o)] for s, n, o in SCHOOLS]
    body = f"""
<div class="page-head"><h1>{name} 몇 년생? — {y}년생 ({YEAR}년)</h1><p>{A.color_zodiac(y)} · 만 {YEAR - y - 1}~{YEAR - y}세</p></div>
{lead}
{ad()}
{table(['학년', '출생연도', '띠'], rows)}
<p class="note">정상적으로 입학·진급한 경우 기준이며 조기·유예 입학, 재수·휴학 등은 반영하지 않았습니다. 대학교는 신입생 기준입니다.</p>
{chips([("학년별 출생연도", "/school/"), (f"{y}년생 나이", "/birth/%d년생/" % y) if y in YEARS else ("출생연도", "/birth/"), ("만 나이 계산기", "/calculator/")])}
"""
    faq = [(f"{name}은 몇 년생인가요?", f"{YEAR}년 기준 {y}년생입니다."), ("학년은 어떻게 정해지나요?", "초등학교는 만 6세가 되는 해의 다음 해 3월(대부분 출생연도+7년)에 입학하고 같은 해 태어난 아이가 한 학년입니다.")]
    write(path, layout(path, f"{name} 몇 년생? {y}년생 ({YEAR}년 기준)", f"{YEAR}년 {name}은 {y}년생({A.color_zodiac(y)}). 초·중·고·대학교 학년별 출생연도 표.", body, faq, [("홈", "/"), ("학년", "/school/"), (name, path)]), "0.6")

def hub_school():
    rows = [['<a href="/school/%s/">%s</a>' % (s, n), "%d년생" % (YEAR - o), A.color_zodiac(YEAR - o)] for s, n, o in SCHOOLS]
    body = f"""
<div class="page-head"><h1>학년별 출생연도표 — 초1부터 대학교 4학년까지 ({YEAR}년)</h1><p>몇 학년이 몇 년생인지</p></div>
<p class="lead">{YEAR}년 기준 초등학교 1학년부터 대학교 4학년(신입생 기준)까지 몇 년생이 다니는지 정리했습니다. 학년을 눌러 자세한 표를 확인하세요. 초등학교 1학년은 {YEAR - 7}년생, 고등학교 3학년은 {YEAR - 18}년생입니다.</p>
{ad()}
{table(['학년', '출생연도', '띠'], rows)}
{chips([("출생연도별 나이표", "/birth/"), ("만 나이 계산기", "/calculator/")])}
"""
    faq = [("올해 초등학교 1학년은 몇 년생인가요?", f"{YEAR - 7}년생입니다."), ("올해 고3은 몇 년생인가요?", f"{YEAR - 18}년생입니다.")]
    write("/school/", layout("/school/", f"학년별 출생연도표 — 초1~대4 몇 년생 ({YEAR}년 기준)", f"{YEAR}년 초등학교 1학년부터 대학교 4학년까지 학년별 출생연도와 띠. 올해 고3은 {YEAR - 18}년생.", body, faq, [("홈", "/"), ("학년", "/school/")], coupang=True), "0.9")

# ───────────────────────── 계산기·기타 ─────────────────────────
def page_calc():
    body = """
<div class="page-head"><h1>만 나이 계산기 — 생년월일로 만 나이·띠·세는 나이</h1><p>입력한 값은 서버로 전송되지 않습니다</p></div>
<p class="lead">생년월일과 기준일을 넣으면 <b>만 나이</b>, 세는 나이, 연 나이, 띠와 다음 생일까지 남은 날을 알려 드립니다. 기준일을 비워 두면 오늘 날짜로 계산합니다.</p>
<div class="tool-box"><div class="tool-row"><div><label for="b-d">생년월일</label><input id="b-d" type="date" value="2000-01-01"></div><div><label for="b-t">기준일(선택)</label><input id="b-t" type="date"></div><button class="btn-p" id="b-go">계산</button></div><div class="tool-out" id="b-out">계산 결과가 여기에 표시됩니다.</div></div>
""" + ad() + """
<script src="/assets/js/age.js"></script>
"""
    faq = [("만 나이는 어떻게 계산하나요?", "기준일 연도에서 출생 연도를 빼고, 기준일이 올해 생일보다 이르면 1을 뺍니다."), ("입력한 생년월일은 저장되나요?", "아니요. 모든 계산은 브라우저 안에서만 이루어지고 서버로 전송되지 않습니다.")]
    write("/calculator/", layout("/calculator/", "만 나이 계산기 — 생년월일로 만 나이·띠·세는 나이", "생년월일을 넣으면 만 나이, 세는 나이, 연 나이, 띠, 다음 생일까지 남은 날을 계산합니다. 입력값은 서버로 전송되지 않습니다.", body, faq, [("홈", "/"), ("계산기", "/calculator/")]), "0.9")

def page_home():
    y30, y20 = YEAR - 30, YEAR - 20
    body = f"""
<div class="hero"><h1>🎂 출생연도별 나이 · 몇 살 몇 년생 · 띠 · 학년</h1><p>{YEAR}년 기준 만 나이와 띠를 한눈에 확인하세요.</p></div>
{ad()}
<div class="card-grid">
<a class="card" href="/birth/"><b>🎂 출생연도별 나이</b><span>{YEARS[0]}~{YEAR}년생 만 나이·띠</span></a>
<a class="card" href="/age/"><b>🔢 몇 살은 몇 년생</b><span>나이로 출생연도 찾기</span></a>
<a class="card" href="/zodiac/"><b>🐲 띠별 출생연도</b><span>12띠 나이표</span></a>
<a class="card" href="/school/"><b>🎒 학년별 출생연도</b><span>초1~대4 몇 년생</span></a>
<a class="card" href="/calculator/"><b>🧮 만 나이 계산기</b><span>생년월일로 계산</span></a>
</div>
<h2 class="group-title">🔥 많이 찾는 나이</h2>
{chips([("2000년생", "/birth/2000년생/"), ("1990년생", "/birth/1990년생/"), ("1985년생", "/birth/1985년생/"), ("1975년생", "/birth/1975년생/"), ("30살 몇 년생", "/age/30세/"), ("20살 몇 년생", "/age/20세/"), ("40살 몇 년생", "/age/40세/"), ("초1은 몇 년생", "/school/초1/"), ("고3은 몇 년생", "/school/고3/")])}
<p class="lead">우아나이는 {YEAR}년 기준 출생연도별 만 나이, 세는 나이, 띠, 학년을 정리한 사이트입니다. 만 나이 통일법(2023년 6월 28일 시행)에 따라 만 나이를 기본으로 보여 드립니다. 세는 나이는 법적 효력이 없는 관습이고 연 나이는 병역·청소년 보호 등 일부 법령에서 쓰입니다. 자세한 기준은 <a href="/about/">계산 기준</a>을 참고하세요. 띠별 운세는 <a href="https://wooaunse.wooahouse.com">우아운세</a>에서 확인하세요. (30살은 {y30}년생, 20살은 {y20}년생)</p>
"""
    faq = [("올해는 몇 년도인가요?", f"{YEAR}년이며 {A.ganji(YEAR)} {A.color_zodiac(YEAR)} 해입니다."), ("만 나이와 세는 나이는 어떻게 다른가요?", "만 나이는 태어난 날을 0살로 시작해 생일마다 1살씩 늘고, 세는 나이는 태어난 해를 1살로 시작해 해가 바뀌면 1살이 늘어납니다.")]
    write("/", layout("/", f"우아나이 — 출생연도별 만 나이, 몇 년생, 띠, 학년 ({YEAR}년)", f"{YEAR}년 기준 출생연도별 만 나이·세는 나이·띠와 나이별 출생연도, 학년별 출생연도를 정리했습니다. 만 나이 계산기 제공.", body, faq), "1.0")

def page_about():
    body = f"""
<div class="page-head"><h1>계산 기준</h1><p>{YEAR}년 기준으로 정리한 내용입니다</p></div>
<h2 class="group-title">🎂 나이</h2><p class="lead">{NOTE} 이 사이트는 생일을 모르는 상태에서 보여 줄 수 있도록 만 나이를 생일 전·후 두 값으로 표시합니다. 기준 연도는 사이트가 빌드된 해이며 매년 1월 1일(한국 시간) 자동으로 갱신됩니다.</p>
<h2 class="group-title">🐲 띠·간지</h2><p class="lead">출생 연도에서 4를 뺀 값을 10과 12로 나눈 나머지로 천간(갑을병정무기경신임계)과 지지(자축인묘진사오미신유술해)를 정하고, 지지에 대응하는 12 동물이 띠입니다. 천간에 따라 청(갑·을)·적(병·정)·황(무·기)·백(경·신)·흑(임·계)을 붙였습니다. 양력 연도 기준이며 입춘·음력 설 이전 출생자의 띠 구분은 반영하지 않았습니다.</p>
<h2 class="group-title">🗓️ 인생 이정표</h2><p class="lead">초등학교 입학은 출생연도+7년, 중학교 +13년, 고등학교 +16년, 대학수능 +18년, 대학 입학 +19년으로 가정했습니다. 병역판정검사는 만 19세가 되는 해, 청소년보호법상 성인은 연 19세가 되는 해, 국민연금 수급 개시는 출생연도별 61~65세(1969년생부터 65세), 기초연금은 만 65세를 기준으로 했습니다. 개인 사정과 제도 개정에 따라 달라질 수 있습니다.</p>
<h2 class="group-title">⚠️ 한계</h2><p class="lead">법령과 제도는 개정될 수 있어 공식 기관(법제처, 병무청, 국민연금공단 등)의 최신 안내를 확인하세요.</p>
<h2 class="group-title">📬 문의·정정</h2><p class="lead">오류 제보는 <a href="mailto:wooahouse02@gmail.com">wooahouse02@gmail.com</a> 으로 보내 주세요.</p>
"""
    write("/about/", layout("/about/", "계산 기준 — 나이·띠·인생 이정표", "우아나이가 사용하는 만 나이·세는 나이 정의와 띠·간지 계산, 인생 이정표 기준을 공개합니다.", body, None, [("홈", "/"), ("계산 기준", "/about/")]), "0.5")

def page_privacy():
    body = """
<div class="page-head"><h1>개인정보처리방침</h1></div>
<p class="lead">우아나이(wooaage.wooahouse.com, 이하 “서비스”)는 회원가입·로그인을 요구하지 않으며 이용자의 개인정보를 직접 수집하지 않습니다. 계산기에 입력한 생년월일은 브라우저 안에서만 처리되고 서버로 전송되지 않습니다.</p>
<h3>자동 수집 정보</h3><p class="lead">서비스 개선을 위해 Google Analytics로 방문자 수·페이지뷰 등 익명 통계를 수집하며, Google AdSense와 쿠팡 파트너스는 맞춤 광고를 위해 쿠키를 사용할 수 있습니다. 쿠키는 브라우저 설정에서 비활성화할 수 있습니다. (<a href="https://policies.google.com/privacy">Google 개인정보처리방침</a>, <a href="https://policies.google.com/technologies/ads">Google 광고 정책</a>)</p>
<h3>쿠팡 파트너스</h3><p class="lead">일부 페이지에는 쿠팡 파트너스 활동의 일환으로 광고가 포함되어 있으며 이에 따른 수수료를 제공받을 수 있습니다.</p>
<h3>문의</h3><p class="lead"><a href="mailto:wooahouse02@gmail.com">wooahouse02@gmail.com</a></p>
<p class="note">최종 수정일: 2026년 10월 21일</p>
"""
    write("/privacy/", layout("/privacy/", "개인정보처리방침", "우아나이 개인정보처리방침", body, None, [("홈", "/"), ("개인정보처리방침", "/privacy/")]), sitemap=False)

def make_og():
    f = ROOT / "assets" / "og-image.png"
    if f.exists(): return
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return
    im = Image.new("RGB", (1200, 630), (190, 24, 93)); dr = ImageDraw.Draw(im)
    def font(sz):
        for n in ("malgunbd.ttf", "malgun.ttf", "NanumGothicBold.ttf"):
            try: return ImageFont.truetype(n, sz)
            except Exception: pass
        return ImageFont.load_default()
    dr.rounded_rectangle((90, 90, 1110, 540), 40, fill=(255, 255, 255))
    dr.text((150, 150), "우아나이", font=font(110), fill=(157, 23, 77))
    dr.text((150, 300), "출생연도별 만 나이 · 띠 · 학년", font=font(54), fill=(31, 41, 55))
    dr.text((150, 380), "몇 살 몇 년생", font=font(54), fill=(31, 41, 55))
    dr.text((150, 470), "wooaage.wooahouse.com", font=font(34), fill=(107, 114, 128))
    im.save(f)

def main():
    t0 = time.time(); make_og()
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    for nf in ROOT.glob("naver*.html"): shutil.copy(nf, OUT / nf.name)
    for y in YEARS: page_birth(y)
    hub_birth()
    for n in AGES: page_age(n)
    hub_age()
    for i in range(12): page_zodiac(i)
    hub_zodiac()
    for s, n, o in SCHOOLS: page_school(s, n, o)
    hub_school(); page_calc(); page_home(); page_about(); page_privacy()
    today = time.strftime("%Y-%m-%d")
    urls = "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (BASE, q(p), today, pr) for p, pr in WRITTEN)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % urls, encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE, encoding="utf-8")
    (OUT / "CNAME").write_text("wooaage.wooahouse.com\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    nf = layout("/404.html", "페이지를 찾을 수 없습니다", "요청한 페이지를 찾을 수 없습니다.", '<div class="page-head"><h1>페이지를 찾을 수 없습니다</h1></div><div class="chips"><a class="chip" href="/">홈</a><a class="chip" href="/calculator/">계산기</a></div>', None, None, noindex=True)
    (OUT / "404.html").write_text(nf, encoding="utf-8")
    print("year", YEAR, "pages", len(WRITTEN), "elapsed", round(time.time() - t0), "s")

if __name__ == "__main__":
    main()
