import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="봄·가을은 정말 짧아지고 있는가?",
    layout="wide"
)

st.title("봄·가을은 정말 짧아지고 있는가?")
st.subheader("기온 데이터를 이용한 통계 탐구")

FILE_NAME = "ta_20260601093156 (2).csv"

try:
    df = pd.read_csv(
        FILE_NAME,
        encoding="cp949"
    )
except:
    df = pd.read_csv(FILE_NAME)

date_col = df.columns[0]
temp_col = "평균기온(℃)"

df[date_col] = pd.to_datetime(df[date_col])

df["연도"] = df[date_col].dt.year
df["월"] = df[date_col].dt.month
df["일"] = df[date_col].dt.day

results = []

for year in sorted(df["연도"].unique()):

    yearly = df[df["연도"] == year].copy()

    yearly = yearly.sort_values(date_col)

    spring = yearly[
        (yearly[temp_col] >= 5) &
        (yearly[temp_col] < 20)
    ]

    autumn = yearly[
        (yearly[temp_col] >= 5) &
        (yearly[temp_col] < 20) &
        (yearly["월"] >= 8)
    ]

    spring_days = len(
        spring[spring["월"] <= 6]
    )

    autumn_days = len(autumn)

    results.append({
        "연도": year,
        "봄 일수": spring_days,
        "가을 일수": autumn_days,
        "총 일수": spring_days + autumn_days
    })

season_df = pd.DataFrame(results)

st.write("## 계절 길이 데이터")
st.dataframe(season_df)

st.write("## 봄 길이 변화")

st.line_chart(
    season_df.set_index("연도")["봄 일수"]
)

st.write("## 가을 길이 변화")

st.line_chart(
    season_df.set_index("연도")["가을 일수"]
)

st.write("## 봄+가을 총 길이 변화")

st.line_chart(
    season_df.set_index("연도")["총 일수"]
)

x = np.arange(len(season_df))
y = season_df["총 일수"]

slope, intercept = np.polyfit(x, y, 1)

trend = slope * x + intercept

trend_df = pd.DataFrame({
    "실제값": y.values,
    "추세선": trend
},
index=season_df["연도"])

st.write("## 추세선 분석")

st.line_chart(trend_df)

st.metric(
    "추세선 기울기",
    f"{slope:.2f}"
)

first10 = season_df.head(10)["총 일수"].mean()
last10 = season_df.tail(10)["총 일수"].mean()

decrease_rate = (
    (first10 - last10)
    / first10
    * 100
)

st.metric(
    "감소율",
    f"{decrease_rate:.2f}%"
)

st.write("## 탐구 결론")

if slope < 0:
    st.success(
        f"""
        최근으로 갈수록 봄과 가을의 총 길이가 감소하고 있습니다.

        초기 평균: {first10:.1f}일

        최근 평균: {last10:.1f}일

        감소율: {decrease_rate:.2f}%

        따라서 봄·가을은 짧아지고 있다고 볼 수 있습니다.
        """
    )
else:
    st.warning(
        "뚜렷한 감소 추세가 확인되지 않았습니다."
    )
