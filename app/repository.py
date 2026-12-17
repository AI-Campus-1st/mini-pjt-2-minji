import os
from pathlib import Path

import pymysql
import pandas as pd
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

# DB 접속 실패 시 사용할 마트 스냅샷 (export_mart.py로 생성, 저장소에 함께 커밋)
SNAPSHOT_PATH = Path(__file__).resolve().parent.parent / "deploy_data" / "mart.csv"

QUERY = """
SELECT
    p.product_id,
    p.category_id,
    p.brand,
    p.name,
    r.current_rank,
    r.previous_rank,
    r.rank_change,
    r.rating,
    r.review_count,
    r.price,
    r.score
FROM tb_product p
JOIN tb_ranking r
    ON p.product_id = r.product_id
ORDER BY p.category_id, r.score DESC;
"""


@st.cache_data(ttl=3600)
def load_mart_data() -> pd.DataFrame:
    """대시보드용 마트 데이터를 불러온다.

    1순위: 환경변수(DB_HOST 등)로 지정한 MariaDB에서 조회한다.
    2순위: DB 접속에 실패하거나 환경변수가 없으면 deploy_data/mart.csv 스냅샷을 읽는다.
           (배포 환경에서 DB 서버가 꺼져 있어도 대시보드가 열리도록 하기 위함)

    호출 위치: app/main.py
    반환값: 상품 60건의 순위·평점·점수 데이터프레임 (카테고리, 점수 내림차순 정렬)
    """
    try:
        conn = pymysql.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            connect_timeout=5,  # 응답 없는 서버를 오래 기다리지 않도록 5초 제한
        )
        try:
            return pd.read_sql(QUERY, conn)
        finally:
            conn.close()  # 조회 성공·실패와 관계없이 연결은 항상 닫는다
    except (pymysql.err.OperationalError, TypeError, ValueError):
        # OperationalError: DB 접속 실패 / TypeError·ValueError: 환경변수 누락
        return pd.read_csv(SNAPSHOT_PATH, encoding="utf-8-sig")
