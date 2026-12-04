# 청소년 진로 선택 기준 분석기 (Python 버전)

## 1. 필요한 프로그램
- Python 3.10 이상
- 터미널(명령 프롬프트 또는 VS Code 터미널)

## 2. 설치
압축을 푼 폴더에서 아래 명령어를 실행합니다.

```bash
pip install -r requirements.txt
```

## 3. Supabase 데이터베이스 연결
1. https://supabase.com 에서 새 프로젝트를 만듭니다.
2. Supabase의 SQL Editor에 `schema.sql` 내용을 붙여 넣고 실행합니다.
3. Project Settings → API에서 Project URL과 anon/public key를 복사합니다.
4. 프로젝트 폴더 안에 `.streamlit` 폴더를 만들고, 그 안에 `secrets.toml` 파일을 만듭니다.
5. 아래 내용을 붙여 넣고 실제 값으로 바꿉니다.

```toml
[supabase]
url = "여기에_Project_URL"
anon_key = "여기에_anon_public_key"
```

`service_role` 키는 절대 넣거나 공개하지 마세요.

## 4. 사이트 실행
프로젝트 폴더에서 실행합니다.

```bash
streamlit run app.py
```

브라우저에서 사이트가 열립니다. 기본적으로 내 컴퓨터에서만 접속할 수 있는 로컬 실행입니다.

## 5. 여러 사람이 참여하게 온라인 공개하기
여러 사람이 접속하려면 Streamlit Community Cloud 등에 배포하고, 배포 설정의 Secrets에 위 `secrets.toml` 내용을 등록해야 합니다.
Supabase를 통해 응답이 한 데이터베이스에 모입니다.

## 참고
- 설문은 학교급과 진로 선택 요소만 저장하며 이름, 연락처 등은 수집하지 않습니다.
- 현재 결과 페이지는 익명 응답 행을 읽어 집계합니다. 응답 내용이 공개적으로 읽힐 수 있으므로 민감한 내용을 입력하지 않는 설문으로만 사용하세요.
- 설문을 실제로 배포하기 전 담당 교사에게 설문 및 개인정보 관련 운영 방식을 확인하세요.
