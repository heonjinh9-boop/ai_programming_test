import pandas as pd


def 정제(df):
    # 원본을 직접 고치지 않기 위해 복사본을 만든다
    df = df.copy()
    print("시작", len(df))

    # 1) 점수가 비어 있는 행을 삭제한다
    df = df.dropna(subset=["점수"])
    print("빈 칸 제거", len(df))

    # 2) 모든 열이 완전히 같은 행은 하나만 남긴다
    df = df.drop_duplicates()
    print("중복 제거", len(df))

    # 3) 반과 과목의 앞뒤 공백을 제거한다
    df["반"] = df["반"].str.strip()
    df["과목"] = df["과목"].str.strip()
    print("공백 제거", len(df))

    # 4) 점수가 0~100 밖인 행을 삭제한다
    df = df[(df["점수"] >= 0) & (df["점수"] <= 100)]
    print("범위 밖 제거", len(df))

    return df


def 반별평균(df):
    # 반 이름을 키로 하는 평균값 Series를 반환한다
    return df.groupby("반")["점수"].mean()


if __name__ == "__main__":
    # STEP 2: 불러오기 및 정제
    df = pd.read_csv("scores_2026.csv")
    clean_df = 정제(df)
    print("반 종류:", sorted(clean_df["반"].unique()))
    print("과목 종류:", sorted(clean_df["과목"].unique()))

    # STEP 3-①: 필터링 (프롬프트 B)
    math_df = clean_df[clean_df["과목"] == "수학"]
    print("\n[필터링] 수학 행 수:", len(math_df))
    top_class1 = clean_df[(clean_df["반"] == "1반") & (clean_df["점수"] >= 90)]
    print("[필터링 응용] 1반 90점 이상 행 수:", len(top_class1))

    # STEP 3-②: 그룹화 (프롬프트 C)
    print("\n[그룹화] 반별 평균:")
    print(반별평균(clean_df))
    print("\n[그룹화] 과목 × 반별 평균:")
    print(clean_df.groupby(["과목", "반"])["점수"].mean())

    # STEP 3-③: 통계 (프롬프트 D)
    print("\n[통계] 반별 요약:")
    summary = clean_df.groupby("반")["점수"].agg(["count", "mean", "median", "max"]).round(2)
    print(summary)

    # 합계·개수 검증
    print("\n[검증] 그룹 합계의 합:", clean_df.groupby("반")["점수"].sum().sum(), "/ 전체 합계:", clean_df["점수"].sum())
    print("[검증] 그룹 개수의 합:", clean_df.groupby("반")["점수"].count().sum(), "/ 전체 행 수:", len(clean_df))