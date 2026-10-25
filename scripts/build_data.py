# -*- coding: utf-8 -*-
"""식약처 건강기능식품정보(HtfsInfoService03/getHtfsItem01) 전량 JSON → data/items.json.gz. 사용: python scripts/build_data.py <_newdata/htfs.json>"""
import sys, json, gzip, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
def cl(s, n=None):
    s = re.sub(r"[ \t\u3000]+", " ", (s or "").replace("\r", "")).strip(); s = re.sub(r"\n\s*\n+", "\n", s)
    return s[:n] if n else s
out = []; seen = set()
for x in src:
    i = (x.get("STTEMNT_NO") or "").strip()
    if not i or i in seen: continue
    seen.add(i)
    out.append(dict(i=i, co=cl(x.get("ENTRPS")), n=cl(x.get("PRDUCT")), dt=(x.get("REGIST_DT") or "")[:8], ex=cl(x.get("DISTB_PD"), 120), sg=cl(x.get("SUNGSANG"), 500), us=cl(x.get("SRV_USE"), 400), pr=cl(x.get("PRSRV_PD"), 300),
                    cn=cl(x.get("INTAKE_HINT1"), 900), fn=cl(x.get("MAIN_FNCTN"), 900), st=cl(x.get("BASE_STANDARD"), 700)))
(ROOT / "data").mkdir(exist_ok=True)
raw = json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
(ROOT / "data" / "items.json.gz").write_bytes(gzip.compress(raw, 9))
print(len(out), "raw", len(raw) // 1024 // 1024, "MB gz", (ROOT / "data" / "items.json.gz").stat().st_size // 1024 // 1024, "MB")
