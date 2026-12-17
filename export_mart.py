# export_mart.py
# 목적: 대시보드용 마트 데이터를 CSV 스냅샷(deploy_data/mart.csv)으로 만든다.
#       DB(tb_product + tb_ranking)를 거치지 않고, DB에 적재했던 것과 같은
#       정제 CSV(data/raw/glowpick_20260906_clean.csv)에서 같은 컬럼을 만든다.
#       배포 환경(Streamlit Cloud)에서 DB에 접속하지 못할 때 repository.py가 이 파일을 읽는다.
#
# 대응 관계 (collector/loader.py, db/schema.sql 기준)
#   product_id   = 정제 CSV의 행 순서 + 1 (loader가 적재할 때와 동일)
#   name         = product_name
#   rank_change  = rank_change_value (정수, 하락·신규는 0 이하)
#   정렬          = category_id 오름차순, score 내림차순 (repository.py 쿼리와 동일)
from pathlib import Path

import pandas as pd

SRC = Path("data/raw/glowpick_20260906_clean.csv")
OUT = Path("deploy_data/mart.csv")

df = pd.read_csv(SRC, encoding="utf-8-sig")
df["product_id"] = range(1, len(df) + 1)

mart = (
    df.rename(columns={"product_name": "name", "rank_change": "rank_change_raw"})
      .rename(columns={"rank_change_value": "rank_change"})
      [["product_id", "category_id", "brand", "name", "current_rank",
        "previous_rank", "rank_change", "rating", "review_count", "price", "score"]]
      .sort_values(["category_id", "score"], ascending=[True, False])
)

OUT.parent.mkdir(exist_ok=True)
mart.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"저장 완료: {OUT} ({len(mart)}행)")
