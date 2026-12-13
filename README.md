# 교통약자 보행경로 안전 서비스 (SWE)

보호자가 어린이·어르신 등 교통약자의 보행 경로가 안전한지 미리 확인하고, 관리자가 공공데이터 갱신과 체크리스트 평가 기준을 관리하는 웹 서비스입니다. 서비스 권역은 천안시(신부동·두정동)를 중심으로 합니다.

## 기술 스택

| 구분 | 구성 |
| --- | --- |
| 프론트엔드 | React 19, Vite, react-router-dom, 카카오맵 JavaScript SDK (키가 없으면 Leaflet·OpenStreetMap) |
| 백엔드 | FastAPI, Ollama (`cheonan-safety` 파인튜닝 모델) |
| 데이터 | 도로교통공단·공공데이터포털 (Vite 프록시), OSRM 보행 경로, Nominatim 장소검색 |
| 인프라 | Docker Compose (`backend` + `ollama`) |

## 주요 기능

### 보호자 화면 (`/`)

- 교통약자 유형 선택 (어린이 / 어르신)
- 출발지·도착지 지정 (장소 검색 또는 지도 클릭)
- 보행 경로 표시, 거리·보행 예상 소요시간
- 경로 주변 위험 구역 개수·목록 (사고다발지역 또는 체크리스트 미달 보호구역)
- 경로 위험 등급 (안전 / 주의 / 위험)
- 위험 회피 대체 경로 요청 및 경로 비교(카드 또는 지도의 회색 경로를 눌러 전환)
- 위험 지점 번호 목록 ↔ 지도 번호 핀 연동, 지점 상세: 체크리스트·사고 통계·AI 유의점 (패널 안에서 열림)
- 지도 레이어 메뉴 (어린이보호구역, 실버존, 사고다발지역, 범례), 설정 메뉴에서 사고 연도 선택
- 지도앱(카카오맵·네이버지도) 스타일 밝은 테마, 어르신 모드는 글자 크기 확대
- 모바일(768px 이하)에서는 패널이 하단 시트로 바뀜 (손잡이를 눌러 높이 전환)
- 경로선은 구간별 색으로 표시: 사고다발지역 반경 안 빨강, 점검 미달 보호구역 근처 노랑, 나머지 파랑
- 첫 방문 시 앱 소개 4단계(서비스 소개 → 경로 색 → 위험 지점 번호 → 보행 대상 선택). 설정 메뉴의 "앱 소개 다시 보기"로 다시 열 수 있고, 고른 보행 대상은 브라우저에 기억

### 관리자 화면 (`/admin`)

- `ADMIN_TOKEN`으로 입장
- 체크리스트 항목·가중치·합격 기준·경로 등급 임계값·갱신 주기 변경
- 공공데이터 수동 갱신 및 상태 확인

### 안전·예외 처리

- 체크리스트: 데이터 없는 항목은 **감점하지 않고** `정보 없음`으로 표시
- AI는 유의점 문장만 생성하며 **점수를 바꾸지 않음**
- 유의점은 파인튜닝 모델(`cheonan-safety`)의 진단 형식 프롬프트로 생성 (일반 기본문구 폴백 없음)
- 공공데이터포털 장애 시 천안 샘플 사고·시설 데이터로 서비스 계속, 상단에 안내 배너 표시

## 빠른 시작

### 1. 환경 변수

`.env.example`을 복사해 `.env`를 만들고 키를 넣습니다.

```bash
copy .env.example .env
```

주요 키:

- `VITE_DATA_GO_KR_API_KEY` / `VITE_KOROAD_AUTH_KEY` — 공공데이터·도로교통공단
- `VITE_KAKAO_MAP_KEY` — 카카오 지도 JavaScript 키 (선택, 비워 두면 OpenStreetMap 지도)
- `ADMIN_TOKEN` — 관리자 화면·관리 API
- `OLLAMA_HOST`, `OLLAMA_MODEL` — 기본값 `cheonan-safety`

실제 키는 커밋하지 마세요.

#### 카카오 지도 키

1. [Kakao Developers](https://developers.kakao.com/)에서 애플리케이션을 만듭니다.
2. 앱 설정에서 **카카오맵 사용 설정**을 켭니다.
3. 플랫폼(Web) 사이트 도메인에 `http://localhost:5173`을 등록합니다.
4. **JavaScript 키**를 `.env`의 `VITE_KAKAO_MAP_KEY`에 넣고 개발 서버를 다시 켭니다.

키가 틀리거나 도메인이 등록되지 않으면 지도 왼쪽 위에 안내가 뜨고 OpenStreetMap 지도로 동작합니다. JavaScript 키는 브라우저에 노출되는 키라 도메인 등록으로 사용처를 제한합니다.

### 2. 프론트엔드

```bash
npm install
npm run dev
```

- 주소: http://localhost:5173/
- 빌드: `npm run build`
- 린트: `npm run lint`

### 3. 백엔드 + AI (권장: Docker)

```bash
docker compose up -d
```

- 실행 시 올라마(Ollama) 기동과 함께 모델 자동 세팅이 진행됩니다:
  - `Back/AI/`에 GGUF 가중치와 Modelfile이 있으면 `cheonan-safety` 모델을 자동 생성 및 등록합니다.
  - 로컬 GGUF 파일이 없으면 공식 fallback 모델인 `qwen2.5:7b`를 자동 다운로드(pull)합니다.
  - 모델 세팅 및 헬스체크가 통과한 후 백엔드 서비스가 자동으로 시작됩니다.
- API: http://localhost:8000/
- Ollama: http://localhost:11434/
- 헬스체크: http://localhost:8000/api/health

동작 상태 확인:

```bash
docker exec -it cheonan_safety_ollama ollama list
```

`cheonan-safety`(또는 fallback 모델)가 보이면 정상입니다. 유의점 생성에는 보통 30~60초 정도 걸릴 수 있습니다.

### 4. AI 서버리스 GPU 호스팅 (Modal)

GPU가 없는 서버(예: OCI ARM64)에서 백엔드만 운영할 때 `Back/AI/modal_ollama.py`를 통해 Modal T4 GPU에 Ollama를 서버리스로 배포할 수 있습니다.

```bash
pip install modal
python -m modal setup
python -m modal volume create cheonan-safety-models
python -m modal volume put cheonan-safety-models Back/AI/Modelfile ai_files/Modelfile
python -m modal volume put cheonan-safety-models Back/AI/Qwen2.5-7B-Instruct.Q4_K_M.gguf ai_files/Qwen2.5-7B-Instruct.Q4_K_M.gguf
python -m modal deploy Back/AI/modal_ollama.py
```

배포 후 발급된 HTTPS 주소를 백엔드 환경 변수 `OLLAMA_HOST`에 지정하면 별도 코드 수정 없이 `cheonan-safety` 모델이 호출됩니다. Vercel에서 프론트엔드를 배포할 때는 환경 변수 `VITE_BACKEND_URL`에 HTTPS 백엔드 주소를 지정해야 AI 유의점 및 관리자 API가 연동됩니다.

로컬에서만 백엔드를 띄울 경우:

## 화면 경로

| 경로 | 설명 |
| --- | --- |
| `/` | 보호자 보행경로 안전 화면 |
| `/admin` | 관리자 설정·데이터 갱신 |

## API 요약 (백엔드)

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/api/health` | Ollama 연결·모델 상태 |
| POST | `/api/tips` | 파인튜닝 모델 기반 유의점 (점수 미포함) |
| POST | `/api/diagnose` | 기존 지점 진단 API |
| GET/PUT | `/api/admin/config` | 체크리스트·등급 설정 (PUT은 관리자 토큰) |
| POST | `/api/admin/refresh` | 데이터 갱신 기록 (관리자 토큰) |
| GET | `/api/admin/refresh/status` | 갱신 상태 |
| GET | `/api/data/cache` | 서버 캐시 스냅샷 |

관리 API는 헤더 `X-Admin-Token`에 `ADMIN_TOKEN` 값을 넣습니다.

## 프론트 프록시 (개발)

Vite(`vite.config.js`)가 아래 경로를 외부 API로 프록시합니다.

- `/api/datagokr`, `/api/koroad`, `/api/koroad_portal` — 공공데이터·도로교통공단
- `/api/osrm` — 보행 경로 (경로 기하). OSRM은 API 키가 없으며, 이 프록시는 브라우저 CORS 우회용입니다.
- `/api/nominatim` — 장소 검색·역지오코딩

보행 예상 시간은 OSRM 소요시간 대신 **보행 속도(어린이·노인)** 기준으로 재산정합니다.

## 경로·통합 흐름 (Part 4)

보호자 화면은 `RouteApiClient` → OSRM(`/api/osrm`)으로 `Route` 객체를 받고, `NavigationManager`가 주경로·우회·경로 주변 위험 분석을 한 흐름으로 실행한 뒤 `Main` UI에 전달합니다.

```
RouteInput → NavigationManager.runPrimaryRoute / runAvoidRoute
  → RouteApiClient.getRoute (OSRM)
  → hazards / grade (domain)
  → MapView · RouteCompare · HazardList
```

## 프로젝트 구조 (요약)

```
src/
  pages/          Main(보호자), Admin(관리자)
  components/     지도, 경로입력, 위험목록, 상세모달 등
  services/       RouteApiClient, NavigationManager (경로·통합)
  domain/         체크리스트·위험구역·경로등급 순수 로직
  api/            공공데이터·경로·지오코딩·AI·관리자 클라이언트
  data/           지역 프리셋, 신호등, 샘플 사고 데이터
Back/
  run.py          FastAPI 엔트리
  services/       설정 저장·갱신 잡
  data/           checklist_config.json 등
  AI/             파인튜닝 데이터·Modelfile·GGUF
```

## 알려진 제약

- 공공데이터포털이 타임아웃되면 실시간 대신 샘플 데이터로 동작합니다.
- 위험 회피 경로는 위험 지점 우회 웨이포인트 방식이라 최적 다중 대안은 아닙니다.
- 관리자 인증은 데모용 토큰 방식입니다.
- AI 유의점은 GPU/CPU 환경에 따라 지연될 수 있습니다.

## 라이선스·데이터 고지

카카오 지도·지도 타일·Nominatim·OSRM은 각 서비스 이용 정책을 따릅니다. 공공데이터는 해당 포털·도로교통공단 이용약관을 준수해야 하며, 본 서비스의 안내는 참고용이며 법적 안전 보증이 아닙니다.
