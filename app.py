
import streamlit as st
import pandas as pd
from supabase import create_client

st.set_page_config(
    page_title="청소년 진로 선택 기준 분석기",
    page_icon="📊",
    layout="centered"
)

st.title("청소년 진로 선택 기준 분석기")
st.caption("중·고등학생이 진로를 정할 때 가장 중요하게 생각하는 요소를 알아봅니다.")

FACTORS = [
    "흥미와 적성", "경제적 수입", "직업의 안정성",
    "취업 가능성", "사회적 인식", "주변 사람의 의견",
    "미래 전망", "기타"
]

@st.cache_resource
def connect_supabase():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["anon_key"]
    return create_client(url, key)

try:
    supabase = connect_supabase()
except Exception as e:
    st.error(f"Supabase 연결 실패: {e}")
    st.stop()

# 설문 진행 상태
if "survey_step" not in st.session_state:
    st.session_state.survey_step = 1

def go_to_step2():
    st.session_state.survey_step = 2

def get_data():
    result = supabase.table("career_responses").select(
        "school_level,factor,other_text,career_path"
    ).execute()
    return pd.DataFrame(result.data or [])

page = st.sidebar.radio(
    "페이지",
    ["1. 설문 참여", "2. 전체 결과", "3. 학교급별 비교", "4. 최종 분석"]
)

# 1페이지: 학교급 선택
if page == "1. 설문 참여":

    step = st.session_state.survey_step

    if step == 1:
        st.subheader("1페이지. 학교급 선택")

        st.radio(
            "현재 학교급을 선택해 주세요.",
            ["중학생", "고등학생"],
            index=None,
            key="school_level",
            on_change=go_to_step2
        )

        st.caption("학교급을 선택하면 다음 페이지로 자동 이동합니다.")

    # 2페이지: 진로 선택 기준
    elif step == 2:
        st.subheader("2페이지. 진로 선택 기준")

        factor = st.radio(
            "진로를 정할 때 가장 중요하게 생각하는 요소 한 가지는?",
            FACTORS,
            index=None,
            key="factor"
        )

        other_text = ""

        if factor == "기타":
            other_text = st.text_input(
                "기타 선택 이유를 직접 입력해 주세요.",
                key="other_text"
            )

        if st.button(
            "다음 페이지",
            disabled=(factor is None or (factor == "기타" and not other_text.strip()))
        ):
            st.session_state.survey_step = 3
            st.rerun()

    # 3페이지: 장래 희망을 갖게 된 경로
    elif step == 3:
        st.subheader("3페이지. 장래 희망을 갖게 된 경로")

        st.write("현재 생각하고 있는 장래 희망을 어떤 경로로 갖게 되었나요?")

        career_path = st.text_area(
            "예: 부모님의 추천, 학교 수업, 책이나 영상, 직접 경험 등",
            key="career_path"
        )

        if st.button("설문 제출"):
            if not career_path.strip():
                st.warning("장래 희망을 갖게 된 경로를 작성해 주세요.")
            else:
                try:
                    supabase.table("career_responses").insert({
                        "school_level": st.session_state.school_level,
                        "factor": st.session_state.factor,
                        "other_text": st.session_state.get("other_text", ""),
                        "career_path": career_path
                    }).execute()

                    st.success("응답이 제출되었습니다. 참여해 줘서 고마워요!")
                    st.session_state.survey_step = 1

                    for key in ["school_level", "factor", "other_text", "career_path"]:
                        st.session_state.pop(key, None)

                    st.rerun()

                except Exception as e:
                    st.error(f"응답 저장 실패: {e}")

# 2페이지: 전체 결과
elif page == "2. 전체 결과":
    st.subheader("전체 응답 결과")

    try:
        df = get_data()

        if df.empty:
            st.info("아직 등록된 응답이 없습니다.")
        else:
            counts = (
                df["factor"].value_counts()
                .reindex(FACTORS, fill_value=0)
                .reset_index()
            )
            counts.columns = ["선택 요소", "응답 수"]

            st.metric("전체 응답 수", len(df))
            st.bar_chart(counts.set_index("선택 요소"))
            st.dataframe(counts, hide_index=True, use_container_width=True)

    except Exception as e:
        st.error(f"결과를 불러오지 못했습니다: {e}")

# 3페이지: 학교급별 비교
elif page == "3. 학교급별 비교":
    st.subheader("중학생과 고등학생 결과 비교")

    try:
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
            st.dataframe(counts, use_container_width=True)

    except Exception as e:
        st.error(f"결과를 불러오지 못했습니다: {e}")

# 4페이지: 최종 분석
else:
    st.subheader("최종 분석")

    try:
        df = get_data()

        if df.empty:
            st.info("응답이 모이면 최종 분석 결과가 표시됩니다.")
        else:
            counts = df["factor"].value_counts()
            top_factor = counts.idxmax()
            top_count = int(counts.max())
            percent = top_count / len(df) * 100

            st.metric("전체 응답 수", len(df))
            st.metric("가장 많이 선택된 요소", top_factor)

            st.write(
                f"전체 {len(df)}명 중 {top_count}명"
                f"({percent:.1f}%)이 {top_factor}을(를) "
                "가장 중요하게 선택했습니다."
            )

            st.write(
                "이 결과는 이번 설문에 참여한 학생들의 응답을 바탕으로 한 것이며, "
                "모든 청소년의 생각을 대표하지는 않습니다."
            )

            st.subheader("장래 희망을 갖게 된 경로")
            for i, path in enumerate(df["career_path"].dropna(), 1):
                if str(path).strip():
                    st.write(f"{i}. {path}")

    except Exception as e:
        st.error(f"최종 분석을 불러오지 못했습니다: {e}")
