# 우아나이 (wooaage.wooahouse.com)
출생연도별 만 나이·세는 나이·띠·인생 이정표, 몇 살은 몇 년생, 띠별, 학년별 출생연도 pSEO(237페이지). 데이터 없이 계산만 사용.
- 기준 연도 = 빌드 시점 KST 연도(`WOOAAGE_YEAR` 환경변수로 덮어쓰기). deploy.yml에 매년 KST 1월 1일 cron 재빌드가 있어 연도가 자동 갱신됨.
- 빌드: `python scripts/build_site.py` → `_site/`, 검증: `python scripts/check_site.py`, JS 쌍둥이 테스트: `node scripts/test_calc.js && python scripts/test_calc.py`
