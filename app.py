
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# =====================================
# 기본 설정
# =====================================

st.set_page_config(
    page_title="청소년 진로 선택 기준 분석기",
    page_icon="📊",
    layout="centered"
)

st.title("청소년 진로 선택 기준 분석기")
st.caption("중·고등학생이 진로를 정할 때 가장 중요하게 생각하는 요소를 알아봅니다.")

FACTORS = [
    "흥미와 적성",
    "경제적 수입",
    "직업의 안정성",
    "취업 가능성",
    "사회적 인식",
    "주변 사람의 의견",
    "미래 전망",
    "기타"
]

# =====================================
# Supabase 연결 설정
# =====================================

try:
    SUPABASE_URL = st.secrets["supabase"]["url"].strip().rstrip("/")
    SUPABASE_KEY = st.secrets["supabase"]["anon_key"].strip()

    if not SUPABASE_KEY.isascii():
        st.error("Supabase Publishable key를 확인해 주세요.")
        st.stop()

except Exception:
    st.error("Supabase 설정을 확인해 주세요.")
    st.stop()

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json; charset=utf-8",
    "Prefer": "return=minimal"
}

TABLE_URL = f"{SUPABASE_URL}/rest/v1/career_responses"

# =====================================
# 세션 상태 초기화
# =====================================

if "survey_step" not in st.session_state:
    st.session_state.survey_step = 1

if "school_level" not in st.session_state:
    st.session_state.school_level = "중학생"

if "factor" not in st.session_state:
    st.session_state.factor = FACTORS[0]

if "other_text" not in st.session_state:
    st.session_state.other_text = ""

if "career_path" not in st.session_state:
    st.session_state.career_path = ""

if "survey_message" not in st.session_state:
    st.session_state.survey_message = ""

# =====================================
# 데이터 불러오기
# =====================================

def get_data():
    try:
        response = requests.get(
            TABLE_URL,
            headers=HEADERS,
            params={
                "select": "school_level,factor,other_text,career_path",
                "order": "created_at.desc"
            },
            timeout=20
        )

        response.raise_for_status()

        return pd.DataFrame(response.json())

    except requests.RequestException as e:
        st.error("응답 데이터를 불러오지 못했습니다.")
        st.caption(str(e))
        return pd.DataFrame()


# =====================================
# 페이지 선택
# =====================================

page = st.sidebar.radio(
    "페이지",
    [
        "1. 설문 참여",
        "2. 전체 결과",
        "3. 학교급별 비교",
        "4. 최종 분석"
    ]
)

# =====================================
# 1페이지: 학교급 선택
# =====================================

if page == "1. 설문 참여":

    step = st.session_state.survey_step

    st.progress(step / 3)

    if step == 1:

        st.subheader("1페이지. 현재 학교급")

        st.write("현재 학교급을 선택해 주세요.")

        st.radio(
            "학교급",
            ["중학생", "고등학생"],
            key="school_level"
        )

        if st.button("다음 페이지", use_container_width=True):

            st.session_state.survey_step = 2
            st.rerun()

    # =================================
    # 2페이지: 진로 선택 기준
    # =================================

    elif step == 2:

        st.subheader("2페이지. 진로 선택 기준")

        st.write(
            "진로를 정할 때 가장 중요하게 생각하는 요소 한 가지는 무엇인가요?"
        )

        st.radio(
            "선택 항목",
            FACTORS,
            key="factor"
        )

        if st.session_state.factor == "기타":

            st.text_input(
                "기타 의견을 입력해 주세요.",
                key="other_text"
            )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("이전 페이지", use_container_width=True):
                st.session_state.survey_step = 1
                st.rerun()

        with col2:
            if st.button("다음 페이지", use_container_width=True):

                if (
                    st.session_state.factor == "기타"
                    and not st.session_state.other_text.strip()
                ):
                    st.warning("기타 의견을 입력해 주세요.")

                else:
                    st.session_state.survey_step = 3
                    st.rerun()

    # =================================
    # 3페이지: 장래 희망을 갖게 된 경로
    # =================================

    elif step == 3:

        st.subheader("3페이지. 장래 희망을 갖게 된 경로")

        st.write(
            "현재 생각하고 있는 장래 희망을 어떤 경로로 갖게 되었나요?"
        )

        st.caption(
            "예: 부모님의 추천, 학교 수업, 책이나 영상, 직접 경험 등"
        )

        st.text_area(
            "장래 희망을 갖게 된 경로를 작성해 주세요.",
            key="career_path",
            height=150
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("이전 페이지", use_container_width=True):
                st.session_state.survey_step = 2
                st.rerun()

        with col2:
            if st.button("설문 제출", type="primary", use_container_width=True):

                if not st.session_state.career_path.strip():
                    st.warning("장래 희망을 갖게 된 경로를 작성해 주세요.")

                else:

                    payload = {
                        "school_level": st.session_state.school_level,
                        "factor": st.session_state.factor,
                        "other_text": (
                            st.session_state.other_text
                            if st.session_state.factor == "기타"
                            else ""
                        ),
                        "career_path": st.session_state.career_path
                    }

                    try:
                        response = requests.post(
                            TABLE_URL,
                            headers=HEADERS,
                            json=payload,
                            timeout=20
                        )

                        response.raise_for_status()

                        st.success(
                            "설문이 성공적으로 제출되었습니다. 참여해 줘서 고마워요!"
                        )

                        st.session_state.survey_step = 1
                        st.session_state.school_level = "중학생"
                        st.session_state.factor = FACTORS[0]
                        st.session_state.other_text = ""
                        st.session_state.career_path = ""

                        st.rerun()

                    except requests.RequestException as e:

                        st.error("응답 저장에 실패했습니다.")

                        if e.response is not None:
                            st.code(e.response.text)
                        else:
                            st.write(str(e))

# =====================================
# 2. 전체 결과
# =====================================

elif page == "2. 전체 결과":

    st.subheader("전체 응답 결과")

    df = get_data()

    if df.empty:

        st.info("아직 등록된 응답이 없습니다.")

    else:

        counts = (
            df["factor"]
            .value_counts()
            .reindex(FACTORS, fill_value=0)
            .reset_index()
        )

        counts.columns = ["선택 요소", "응답 수"]

        st.metric("전체 응답 수", len(df))

        fig = px.bar(
            counts,
            x="선택 요소",
            y="응답 수",
            title="진로 선택 기준별 응답 수"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            counts,
            hide_index=True,
            use_container_width=True
        )

        st.subheader("기타 의견")

        other_answers = df[
            (df["factor"] == "기타")
            & (df["other_text"].fillna("") != "")
        ]

        if other_answers.empty:
            st.info("등록된 기타 의견이 없습니다.")
        else:
            for answer in other_answers["other_text"]:
                st.write("- " + str(answer))

# =====================================
# 3. 학교급별 비교
# =====================================

elif page == "3. 학교급별 비교":

    st.subheader("중학생과 고등학생 결과 비교")

    df = get_data()

    if df.empty:

        st.info("아직 등록된 응답이 없습니다.")

    else:

        counts = (
            df.groupby(["factor", "school_level"])
            .size()
            .unstack(fill_value=0)
            .reindex(FACTORS, fill_value=0)
        )

        st.bar_chart(counts)

        st.dataframe(
            counts,
            use_container_width=True
        )

# =====================================
# 4. 최종 분석
# =====================================

elif page == "4. 최종 분석":

    st.subheader("최종 분석")

    df = get_data()

    if df.empty:

        st.info("응답이 모이면 최종 분석이 표시됩니다.")

    else:

        counts = df["factor"].value_counts()

        top_factor = counts.idxmax()
        top_count = int(counts.max())
        total = len(df)

        percent = top_count / total * 100

        st.metric(
            "가장 많이 선택된 요소",
            top_factor
        )

        st.write(
            f"전체 {total}명 중 {top_count}명 "
            f"({percent:.1f}%)이 "
            f"**{top_factor}**을(를) 가장 중요하게 선택했습니다."
        )

        st.write(
            "이 결과는 이번 설문에 참여한 학생들의 응답을 바탕으로 한 것이며, "
            "모든 청소년의 생각을 대표하지는 않습니다."
        )

        st.subheader("장래 희망을 갖게 된 경로")

        for _, row in df.iterrows():

            if pd.notna(row["career_path"]) and str(row["career_path"]).strip():
                st.write(
                    f"- ({row['school_level']}) {row['career_path']}"
                )

        if len(counts) > 1:

            st.write(
                "다른 요소들도 선택되어 있어 진로 선택에는 "
                "여러 기준이 함께 작용할 수 있음을 알 수 있습니다."
            )
