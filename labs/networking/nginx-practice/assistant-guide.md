# Nginx Deep Dive 학습 프로젝트

Amazon Linux 2023 환경 기준의 Nginx 완전 분석 문서 모음입니다.

## 프로젝트 구조

```
.
├── README.md          # 프로젝트 소개 및 문서 목록
├── CLAUDE.md          # 이 파일
├── docs/
│   ├── README.md      # 문서 구조 안내
│   ├── 01-foundations/     # 설치, 구조, 이벤트 처리
│   ├── 02-configuration/   # nginx.conf, context, server/location, 변수, 모듈
│   ├── 03-proxy-routing/   # upstream, reverse proxy, FastCGI, WebSocket, stream
│   ├── 04-security/        # TLS, 보안 헤더, rate limiting
│   ├── 05-performance/     # 캐싱, 압축, 성능 튜닝
│   └── 06-operations/      # 로깅, 모니터링, 배포, 업그레이드
└── ops/
    └── tools/         # 실습용 설정 예시와 보조 자료
```

## 문서 규칙

- 문서 파일명은 `{번호}_{주제}.md` 형식 (예: `01_installation.md`)
- 문서 폴더명은 `{번호}-{목적}` 형식 (예: `02-configuration`)
- 폴더 번호는 큰 학습 영역 순서, 파일 번호는 전체 커리큘럼 순서
- 모든 학습 문서는 `docs/` 디렉토리에 위치
- 한국어로 작성
