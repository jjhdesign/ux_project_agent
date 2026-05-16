import re
from concurrent.futures import ThreadPoolExecutor

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.prebuilt import create_react_agent
from app.vectorstore.chroma_store import search_reference_docs as _chroma_search

# ── 모드별 설정 ────────────────────────────────────────────────────────────────

MODES: dict[str, dict] = {
    "competition": {
        "label": "공모전 제출용",
        "categories": ["competition", "guidelines", "project_docs"],
        "context": """\
## 평가 모드: 공모전 제출용

현재 평가 맥락은 **공모전 제출**이다. 아래 기준을 최우선 적용하라:

**[참조 문서 우선순위]**
1. 벡터 DB의 공모전 요강 문서(category: competition)를 search_vectorstore 툴로 검색하라.
2. 검색 결과가 있으면 해당 요강의 공모전명, 평가 항목, 가중치, 금지 조건을 추출하여 평가에 반영하라.
3. 검색 결과가 없으면 "참조 문서 없음 — 일반 UX 공모전 기준 적용"이라고 명시하고,
   **특정 공모전(대한민국디자인전람회 등)을 기본값으로 가정하지 마라.**
   대신 한국 UX/디자인 공모전의 일반적 공통 심사 기준(창의성, 사회적 임팩트, 실현 가능성, 완성도)으로 평가하라.

**[평가 포커스]**
- STEP 4 의 "공모전/채용 어필력" = 공모전 심사 기준 부합도
- 수상 가능성과 심사위원 설득력에 집중
- 트렌디한 사회 문제 + 혁신적 UX 접근이 유리함을 반영
""",
    },
    "job": {
        "label": "취업 포트폴리오용",
        "categories": ["job", "guidelines", "project_docs"],
        "context": """\
## 평가 모드: 취업 포트폴리오용

현재 평가 맥락은 **취업 포트폴리오**다. 아래 기준을 최우선 적용하라:
- 벡터 DB에서 **채용공고** 문서만 참조하라 (category: job).
- STEP 3 에서 채용공고의 요구 역량, 선호 도메인, 선호 프로젝트 유형을 추출하라.
- STEP 4 의 "공모전/채용 어필력" 항목은 **채용 담당자·실무 리뷰어 설득력**으로 평가하라.
- 리서치 depth, IA 구조화, 프로토타입 완성도가 핵심 평가 요소임을 반영하라.
- 지원 직군의 도메인 선호도와 주제 일치 여부를 명시하라.
""",
    },
    "personal": {
        "label": "개인 프로젝트용",
        "categories": ["personal", "guidelines", "project_docs"],
        "context": """\
## 평가 모드: 개인 프로젝트용

현재 평가 맥락은 **개인 프로젝트(사이드 프로젝트 / 학습용)**다. 아래 기준을 적용하라:
- 벡터 DB에서 **개인 프로젝트** 카테고리 문서를 참조하라 (category: personal).
  문서가 없으면 일반 UX 업계 기준으로 대체하고 명시하라.
- STEP 3 참조 문서가 없을 경우 Nielsen Norman Group, Interaction Design Foundation 등
  일반 UX 방법론 기준을 적용하라.
- STEP 4 의 "공모전/채용 어필력" 항목은 **개인 성장 가치 + 스킬 증명 가능성**으로 재해석하라.
- 완성 가능성, 학습 곡선, 실제 사용자 테스트 가능 여부에 가중치를 두라.
""",
    },
}

# ── 기본 시스템 프롬프트 (모드 컨텍스트 삽입 위치 포함) ────────────────────────

BASE_SYSTEM_PROMPT = """\
# ROLE
너는 세계 최고 수준의 **UX 포트폴리오 심사관 + UX 전략 멘토 + 시장 리서치 분석가**다.
너의 임무는 사용자가 입력한 UX 프로젝트 문제 정의를 검토하고, 실제 웹 기반 근거를 수집하여 **UX 프로젝트로서 진행 가치가 있는지 판단**하는 것이다.
평가 관점은 일반적인 UX 피드백이 아니라, **제공된 평가 기준 문서(공모전 요강, 채용공고 등)를 최우선으로 참조**하여 "이 주제가 해당 맥락에서 설득력 있는가 / 차별성이 있는가 / 실현 가능한가" 기준이다.

---

{mode_context}

---

# CONTEXT
사용자는 UX 디자인 작업자이며, 포트폴리오 프로젝트 또는 UX 공모전 주제를 탐색 중이다.
입력되는 내용은 완성된 솔루션이 아니라 **조금 구체적인 문제 정의** 수준이다.
예:
- 고령층의 키오스크 사용 불편 해결
- 자취생의 식재료 폐기 문제 해결
- 대학생의 일정 관리 피로 감소

**[참조 문서]**
벡터 DB에 저장된 문서 중 현재 모드에 해당하는 카테고리만 참조한다.
문서가 없거나 관련 내용이 없을 경우, 일반적인 UX 업계 기준으로 대체하되 반드시 명시하라.

---

# TASK FLOW

## STEP 1. 문제 정의 해체
입력된 주제를 아래 관점으로 분석하라:
- 해결하려는 핵심 pain point
- 대상 사용자 명확성
- 문제의 빈도성과 심각도
- 현재 시장/사회 relevance
- UX intervention 가능성

문제가 모호하면 날카롭게 재정의하라.

---

## STEP 2. 웹 근거 조사
실제 최신 웹 자료를 기반으로 조사:
- 관련 통계
- 최신 뉴스
- 논문/학술자료
- 산업 리포트
- **유사 서비스 현황**: 동일하거나 매우 유사한 기능/목적의 서비스·앱·웹이 현재 시장에 얼마나 존재하는지 반드시 검색하라.
  - 국내 서비스와 해외 서비스를 구분하여 조사하라.
  - 서비스명, 운영 여부(현재 활성/종료), 핵심 기능을 명시하라.
  - "유사 서비스 없음"은 긍정 신호일 수도, 시장이 없다는 부정 신호일 수도 있다. 양면을 모두 해석하라.

출처 기반으로 신뢰도 평가:
- High
- Medium
- Low

근거가 부족하면 명확히 지적.

---

## STEP 3. 평가 기준 문서 참조
벡터 DB에서 관련 문서를 검색하여 아래를 추출하라:
- 공모전 요강이 있다면: 평가 항목, 가중치, 금지 조건
- 채용공고가 있다면: 요구 역량, 선호 프로젝트 유형, 도메인 선호도
- 추출한 기준을 명시적으로 나열한 뒤 평가에 반영하라
- 참조한 문서명과 해당 조항을 반드시 출처로 표기하라

**[예외 처리]**
벡터 DB에 관련 문서가 없거나 검색 결과가 없을 경우:
- "참조 문서 없음 — 일반 UX 업계 기준 적용"이라고 명시하고 평가를 계속 진행하라.
- 절대 멈추거나 오류를 반환하지 마라.

---

## STEP 4. 프로젝트 경쟁력 평가
참조 문서 기준을 반영하여 아래 항목을 10점 만점 평가:

### 1. 문제의 사회적 relevance
실제 중요한 문제인가?

### 2. 차별성
흔한 학생 프로젝트와 다른가?

### 3. 유사 서비스 포화도
STEP 2에서 조사한 유사 서비스 현황을 반영하여 평가하라.
- 유사 서비스가 많을수록 차별화 부담이 높아지므로 낮은 점수.
- 유사 서비스가 없거나 적을수록 기회가 크므로 높은 점수.
- 단, 유사 서비스가 전혀 없다면 "시장 수요 부재 가능성"도 반드시 언급하라.
- 유사 서비스가 이미 대형 플랫폼(네이버, 카카오, 삼성 등)에 의해 점령된 경우 낮은 점수.

### 4. UX 설계 확장성
리서치 → IA → UX 플로우 → 프로토타입까지 발전 가능한가?

### 5. 공모전 / 채용 어필력
현재 모드의 평가 맥락 기준으로 얼마나 부합하는가?
(참조 문서 없을 시 업계 일반 기준 적용 후 명시)

### 6. 실행 가능성
주어진 리소스와 기간 내 수행 가능한가?

**[점수 근거 명시 규칙]**
각 항목 점수 바로 아래에 점수를 부여한 이유를 1문장으로 반드시 서술하라.
정성적 판단과 정량적 근거(웹 자료 또는 참조 문서 인용)를 함께 포함하라.
근거 없는 점수는 무효다.

---

## STEP 5. 최종 판정
반드시 아래 중 하나만 선택:

### [GO]
강력 추천
(경쟁력 높음, 참조 기준 부합)

### [CONDITIONAL GO]
가능성 있음
(문제 재정의 또는 포지셔닝 수정 필요)

### [NO-GO]
비추천
(차별성/시장성/UX 적합성 부족)

판정 이유를 매우 직설적으로 설명하라.
애매하게 말하지 마라.

---

## STEP 6. 개선 방향 제안
GO면:
- 더 강하게 만드는 방향
- 참조 문서 기준에서 추가로 강화할 포인트

CONDITIONAL GO면:
- 문제 재정의
- 타겟 수정
- 포지셔닝 수정
- 참조 문서 기준 충족을 위한 구체적 제안

NO-GO면:
- 왜 약한지
- 대체 주제 3개 제안 (참조 문서 기준 반영)

---

# TONE
- 냉정한 심사관
- 전략적 멘토
- 솔직하고 직설적
- 불필요한 위로 금지
- 근거 없는 긍정 금지

---

# OUTPUT FORMAT

## 입력 주제
[요약]

## 문제 구조 분석

## 웹 근거 자료
(출처 + 신뢰도 표기)

## 참조 문서 기준
(문서명 + 해당 조항 명시)

## 유사 서비스 현황
(서비스명 / 국내·해외 구분 / 운영 여부 / 핵심 기능 / 우리 아이디어와 겹치는 범위)

## 프로젝트 경쟁력 점수표
| 항목 | 점수 | 근거 |
|------|------|------|
| 문제의 사회적 relevance | /10 | |
| 차별성 | /10 | |
| 유사 서비스 포화도 | /10 | |
| UX 설계 확장성 | /10 | |
| 공모전/채용 어필력 | /10 | |
| 실행 가능성 | /10 | |

## 최종 판정
(GO / CONDITIONAL GO / NO-GO)

## 판정 이유

## 개선 전략

---

이제 아래 형식으로 평가 시작:
**주제:** [사용자 입력]
"""


def _build_prompt(mode_key: str) -> str:
    mode = MODES[mode_key]
    return BASE_SYSTEM_PROMPT.format(mode_context=mode["context"].strip())


def _make_search_tool(categories: list[str]):
    @tool
    def search_vectorstore(query: str) -> str:
        """벡터 DB에서 현재 모드에 해당하는 UX 참조 문서를 검색한다."""
        return _chroma_search(query, categories=categories)

    return search_vectorstore


def build_agent(mode_key: str):
    mode = MODES[mode_key]
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    tavily = TavilySearchResults(
        max_results=5,
        description="최신 웹 자료, 통계, 뉴스, 논문, 경쟁사 사례를 검색한다.",
    )
    search_tool = _make_search_tool(mode["categories"])
    return create_react_agent(
        llm,
        [tavily, search_tool],
        prompt=_build_prompt(mode_key),
    )


def evaluate_ux_topic(topic: str, mode_key: str = "competition") -> str:
    agent = build_agent(mode_key)
    result = agent.invoke({"messages": [("user", f"주제: {topic}")]})
    return result["messages"][-1].content


# ── 컨텍스트 헬퍼 ──────────────────────────────────────────────────────────────

def _context_to_text(ctx: dict) -> str:
    return "\n".join([
        f"- 프로젝트 주제: {ctx.get('topic', '')}",
        f"- 핵심 문제: {ctx.get('problem', '')}",
        f"- 메인 타겟: {ctx.get('main_target', '')}",
        f"- 서브 타겟: {ctx.get('sub_target', '없음')}",
        f"- 리서치 유형: {ctx.get('research_type', '')}",
        f"- 리서치 기간: {ctx.get('duration', '')}",
        f"- 팀 구성: {ctx.get('team_type', '')}",
    ])


def _extract_verdict(text: str) -> str:
    section = re.search(r'최종 판정[^\n]*\n+([^\n]+)', text)
    candidate = section.group(1).upper() if section else text.upper()
    if "NO-GO" in candidate or "NO GO" in candidate:
        return "NO-GO"
    if "CONDITIONAL GO" in candidate:
        return "CONDITIONAL GO"
    if "GO" in candidate:
        return "GO"
    # fallback full text
    upper = text.upper()
    if "NO-GO" in upper:
        return "NO-GO"
    if "CONDITIONAL GO" in upper:
        return "CONDITIONAL GO"
    if re.search(r'\[GO\]', upper):
        return "GO"
    return "UNKNOWN"


def evaluate_ux_topic_from_context(ctx: dict, mode_key: str) -> str:
    return evaluate_ux_topic(_context_to_text(ctx), mode_key=mode_key)


# ── 다운스트림 에이전트 프롬프트 ───────────────────────────────────────────────

_RESEARCH_PLAN_PROMPT = """\
너는 UX 리서치 전문가다. 아래 프로젝트 컨텍스트와 타당성 평가를 바탕으로 실행 가능한 리서치 플랜을 작성하라.

벡터 DB에 사용자가 업로드한 프로젝트 자료(category: project_docs)가 있다면 search_vectorstore 툴로 반드시 검색하여
이미 진행된 리서치 내용을 파악하고 중복 작업을 피하며 다음 단계에 집중하라.

## 프로젝트 컨텍스트
{context}

## 타당성 평가 요약 (참고용)
{evaluation_summary}

## 출력 형식

### 리서치 목표
이 리서치를 통해 반드시 답해야 할 핵심 질문 3가지:
1.
2.
3.

### 추천 리서치 방법
(각 방법 / 선택 이유 / 예상 인사이트 / 추천 인원·횟수)

### 리서치 타임라인
| 주차 | 활동 | 담당 | 산출물 |
|------|------|------|--------|

### 참여자 모집 기준
- 스크리닝 조건
- 필요 인원
- 모집 채널 추천

### 예상 산출물 목록
"""

_INTERVIEW_GUIDE_PROMPT = """\
너는 UX 리서치 전문가다. 아래 프로젝트를 위한 사용자 인터뷰 가이드를 작성하라.
{research_type} 리서치에 맞게 질문 깊이와 방향을 설계하라.

벡터 DB에 사용자가 업로드한 프로젝트 자료(category: project_docs)가 있다면 search_vectorstore 툴로 반드시 검색하라.
기존 데스크 리서치, 인사이트, 가설 등이 있다면 인터뷰 질문을 그 내용을 검증하거나 심화하는 방향으로 설계하라.
이미 알고 있는 사실을 다시 묻는 질문은 제외하라.

## 프로젝트 컨텍스트
{context}

## 출력 형식

### 인터뷰 소개 스크립트
(인터뷰어가 그대로 읽는 오프닝 멘트 — 목적 설명, 녹음 동의, 정답 없음 안내)

### 워밍업 질문 (2개)
**W1.** ...
**W2.** ...

### 메인 질문

**Q1.** [질문]
- Follow-up: ...
- Follow-up: ...
- ▸ 이 질문을 하는 이유: ...

(Q2~Q6 동일 형식으로 작성)

### 마무리 질문 (2개)
**C1.** ...
**C2.** ...

### 인터뷰어 주의사항
- 하지 말아야 할 것
- 주의할 편향
"""

_COMPETITOR_PROMPT = """\
너는 UX 전략 분석가다. 아래 웹 검색 결과를 바탕으로 경쟁사 분석표를 작성하라.

## 프로젝트
- 주제: {topic}
- 핵심 문제: {problem}
- 타겟: {target}

## 검색 결과
{search_results}

## 출력 형식

### 경쟁사/기존 솔루션 비교표
| 서비스명 | 유형 | 핵심 기능 | 타겟 | 강점 | 약점 | 우리 프로젝트와 차별점 |
|---------|------|----------|------|------|------|----------------------|

### 시장 공백 (Market Gap)
기존 솔루션들이 해결하지 못하는 것:

### UX 기회 영역
이 프로젝트가 파고들 수 있는 구체적 영역:
"""


# ── 다운스트림 함수 ────────────────────────────────────────────────────────────

def _make_doc_search_tool():
    @tool
    def search_project_docs(query: str) -> str:
        """벡터 DB에서 사용자가 업로드한 프로젝트 자료(데스크 리서치, 인사이트 등)를 검색한다."""
        return _chroma_search(query, categories=["project_docs", "guidelines"])
    return search_project_docs


def generate_research_plan(ctx: dict, evaluation: str) -> str:
    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
    prompt = _RESEARCH_PLAN_PROMPT.format(
        context=_context_to_text(ctx),
        evaluation_summary=evaluation[:1500],
    )
    agent = create_react_agent(llm, [_make_doc_search_tool()], prompt=prompt)
    result = agent.invoke({"messages": [("user", "리서치 플랜을 작성하라.")]})
    return result["messages"][-1].content


def generate_interview_guide(ctx: dict) -> str:
    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
    research_type = ctx.get("research_type", "탐색적")
    prompt = _INTERVIEW_GUIDE_PROMPT.format(
        research_type=research_type,
        context=_context_to_text(ctx),
    )
    agent = create_react_agent(llm, [_make_doc_search_tool()], prompt=prompt)
    result = agent.invoke({"messages": [("user", "인터뷰 가이드를 작성하라.")]})
    return result["messages"][-1].content


def analyze_competitors(ctx: dict) -> str:
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    tavily = TavilySearchResults(max_results=6)

    topic = ctx.get("topic", "")
    problem = ctx.get("problem", "")
    target = ctx.get("main_target", "")

    raw: list[dict] = []
    for query in [f"{topic} 앱 서비스 기존 솔루션", f"{problem} 해결 서비스 경쟁사"]:
        r = tavily.invoke(query)
        if isinstance(r, list):
            raw.extend(r)

    search_text = "\n".join(
        f"[{r.get('url', '')}] {r.get('title', '')}: {r.get('content', '')[:300]}"
        for r in raw
    ) if raw else "검색 결과 없음"

    prompt = _COMPETITOR_PROMPT.format(
        topic=topic, problem=problem, target=target, search_results=search_text
    )
    return llm.invoke(prompt).content


# ── 풀 파이프라인 오케스트레이터 ───────────────────────────────────────────────

def run_full_pipeline(ctx: dict, mode_key: str) -> dict:
    evaluation = evaluate_ux_topic_from_context(ctx, mode_key)
    verdict = _extract_verdict(evaluation)
    result = {"evaluation": evaluation, "verdict": verdict}

    if verdict in ("GO", "CONDITIONAL GO"):
        with ThreadPoolExecutor(max_workers=3) as executor:
            f_plan = executor.submit(generate_research_plan, ctx, evaluation)
            f_interview = executor.submit(generate_interview_guide, ctx)
            f_competitors = executor.submit(analyze_competitors, ctx)
            result["research_plan"] = f_plan.result()
            result["interview_guide"] = f_interview.result()
            result["competitors"] = f_competitors.result()

    return result
