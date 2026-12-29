[jaegung94.lab](../../../README.md) / [Fundamentals](../README.md)

# Python

서비스 이름을 모은 [목록과 집합, 딕셔너리](docs/02-language/05_collections.md)를 비교합니다. [서비스 목록 예제](../../README.md#서비스-목록)에서 중복을 제거하고 이름별 개수를 셉니다.

[전체 문서](docs/README.md) · [Python 환경 설정](docs/01-installation/01_environment.md) · [실습 예제](ops/examples/) · [실습 자료](ops/README.md) · [AI 작업 지침](assistant-guide.md)

## 빠른 명령

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python ops/examples/01_hello.py
```

## 학습 방향

이 저장소는 단순 문법 암기보다 "작게 만들고 실행하고 테스트하는 방식"을 우선합니다.

- 문서는 핵심 개념과 판단 기준을 정리합니다.
- 예제는 직접 실행 가능한 코드로 둡니다.
- 반복해서 쓰는 패턴은 [ops/tools/](ops/tools/)에 도구 형태로 분리합니다.
- 나중에 Nginx 로그 분석, Terraform/Ansible 보조 스크립트 같은 DevOps 자동화로 확장합니다.

<a id="learning-path"></a>

## 학습 순서

```
1. Environment      -> docs/01-installation/
   └── Python, venv, pip 실행 환경

2. Language Basics  -> docs/02-language/
   ├── 변수, 타입, 조건문, 반복문, 함수
   └── 컬렉션, 스코프, 예외, 클래스

3. Standard Library -> docs/03-stdlib/
   ├── 모듈/패키지, 파일, JSON/YAML/CSV
   └── subprocess, logging

4. Tooling          -> docs/04-tooling/
   ├── pytest, typing, packaging
   └── ops/tools/pyproject.example.toml 기반 설정 예시

5. Practical Topics -> docs/05-automation/ + docs/06-web/
   ├── argparse CLI 자동화
   └── HTTP API, FastAPI 기초
```
