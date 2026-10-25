# 우아건기식 (wooagungi.wooahouse.com)
식약처 건강기능식품정보 API(15056760, HtfsInfoService03/getHtfsItem01) 46,040건 기반 정적 사이트(약 46,600페이지, 산출물 ~470MB).
- 수집: 루트 `_fetch_htfs_car.py htfs` → `_newdata/htfs.json` → `python scripts/build_data.py <htfs.json>` → `data/items.json.gz`(9MB, 커밋) → `python scripts/build_site.py` → `_site/` (끝에 샘플 링크 검증)
- 기능성·형태 분류는 키워드 자동 분류(multi-label), 기능성 문구는 식약처 인정 표시 원문. 질병 치료 효능 표현 금지·면책 문구 유지.
