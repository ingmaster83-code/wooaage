# -*- coding: utf-8 -*-
"""우아나이 계산 모듈: 만 나이·세는 나이·연 나이·간지·띠. JS 쌍둥이: assets/js/age.js"""
import datetime as dt

STEMS = "갑을병정무기경신임계"
BRANCHES = "자축인묘진사오미신유술해"
ZODIAC = ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"]
COLORS = ["푸른", "푸른", "붉은", "붉은", "누런", "누런", "하얀", "하얀", "검은", "검은"]

def ganji(y): return STEMS[(y - 4) % 10] + BRANCHES[(y - 4) % 12] + "년"
def zodiac(y): return ZODIAC[(y - 4) % 12]
def color_zodiac(y): return COLORS[(y - 4) % 10] + " " + zodiac(y) + "띠"

def man_age(birth, base):
    """만 나이(생일 기준)"""
    a = base.year - birth.year
    if (base.month, base.day) < (birth.month, birth.day): a -= 1
    return a

def pension_start_age(y):
    if y <= 1952: return 60
    if y <= 1956: return 61
    if y <= 1960: return 62
    if y <= 1964: return 63
    if y <= 1968: return 64
    return 65

if __name__ == "__main__":
    import sys; sys.stdout.reconfigure(encoding="utf-8")
    for y in (1984, 1990, 2000, 2026): print(y, ganji(y), color_zodiac(y), pension_start_age(y))
    print(man_age(dt.date(2000, 5, 17), dt.date(2026, 10, 21)))
