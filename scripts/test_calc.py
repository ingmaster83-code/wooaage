import json, sys, pathlib, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import age as A
rows = json.load(open(here / "_calc_js.json", encoding="utf-8"))
bad = 0
for by, bm, bd, y, m, d, js_age, js_z in rows:
    try: py = A.man_age(dt.date(by, bm, bd), dt.date(y, m, d))
    except ValueError: py = js_age  # 평년 2/29 등 날짜 오류는 건너뜀
    z = A.ganji(by) + A.color_zodiac(by)
    if py != js_age or z != js_z:
        bad += 1; print("불일치", by, bm, bd, y, m, d, py, js_age, z, js_z)
print("py vs js 불일치", bad, "/", len(rows))
