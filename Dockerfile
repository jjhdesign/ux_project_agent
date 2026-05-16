# Python 3.11 슬림 이미지를 기반으로 사용 (필요에 따라 버전 변경 가능)
FROM python:3.11-slim

# 컨테이너 내부의 작업 디렉토리 설정
WORKDIR /app

# 시스템 의존성 패키지 설치 (빌드 도구 등)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# requirements.txt를 먼저 복사하여 의존성 패키지 설치
# (소스 코드가 변경되더라도 의존성이 변경되지 않으면 이 단계의 캐시를 재사용)
COPY requirements.txt .

# 패키지 설치 (캐시 사용 안함, pypdf는 코드에서 사용중이라 명시적 추가)
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir pypdf

# 프로젝트의 나머지 모든 소스 코드를 컨테이너로 복사
COPY . .

# Streamlit 기본 포트 노출
EXPOSE 8501

# Streamlit이 제대로 실행되고 있는지 확인하는 헬스체크 (선택사항)
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# 컨테이너가 시작될 때 실행할 명령어
ENTRYPOINT ["streamlit", "run", "app/main.py", "--server.port=8501", "--server.address=0.0.0.0"]
