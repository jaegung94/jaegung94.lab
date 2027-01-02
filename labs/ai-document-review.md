[실습실](README.md) · [DevOps · SRE · Platform 목차](../02-devops-sre-platform/README.md)

# AI로 기술 문서를 개편할 때 기존 사례가 반복된 이유

목차는 클라우드 아키텍처의 설계와 운영을 다루는데, 본문에 들어가면 검색 서비스의 장애 이야기가 글의 대부분을 차지했다. 제목은 바뀌었는데 읽는 경험은 왜 그대로였을까? 이 기록은 `jaegung94.lab`의 **커밋 `51bb6dc` 당시 원고**를 대상으로 한다. 아래의 집계와 행 번호는 이후 재작성한 본문에 대한 평가가 아니다.

## 요청을 해석하고 편집하는 과정에서 생긴 문제

당시 AI에 전달한 지시에는 운영 원리를 쉽게 설명하고, 예시는 가상임을 밝히며, 유용한 기술 설명과 사례를 보존하라는 내용이 포함됐다. 어떤 사례가 유용한지 판단하고 기존 도입과 본문을 함께 남긴 것은 AI가 내린 편집 결정이었다. 이후 개편에서는 각 기술의 표준과 설계 선택, 운영과 검증을 중심으로 범위를 넓히고 사례는 이해를 돕는 데 쓰기로 했다.

실제 편집에서는 새 설명을 앞에 넣고 기존 도입과 본문을 하위 절로 묶었다. 이 방식은 링크와 기술 설명을 남기기 쉬웠지만 예전 글의 전개까지 유지했다. 특히 01에서는 계정과 재해 복구를 간략히 다룬 뒤 용량 계산, 의존성, 부하 분산과 재시도를 한 검색 서비스 사례 안에 넣었다. 필요한 항목을 찾으려면 독자가 사례 전체를 읽어야 했다.

**보존 대상을 구체적으로 나누는 일**이 빠졌다. 경로와 제목은 그대로 유지할 수 있다. 기술 주장은 적용 조건과 출처를 확인해 다시 설명할 수 있다. 특정 장면과 문장을 남길지는 별도로 결정해야 한다. 기존 도입을 여러 글에서 반복하라는 지시는 없었다.

## Git에서 확인한 경위

| 시점 | 확인한 변화 |
| --- | --- |
| [8984662](https://github.com/jaegung94/jaegung94.lab/blob/89846620d402605966db84175f6c25226b7d9912/02-devops-platform/01-cloud-architecture/README.md#L3-L15) | 이전 경로 `02-devops-platform`에 가용 영역과 처리 용량 계산이 등장한다. 당시에도 수치는 가정으로 표시했다. |
| [ab7e956](https://github.com/jaegung94/jaegung94.lab/commit/ab7e956901011a2368a12e8146962076f52aa368) | 증설과 요청 제한, 연결 자원, 장애 진단을 보강했다. |
| [853828f](https://github.com/jaegung94/jaegung94.lab/blob/853828fae86f9ea244bdb51d53eabf7fb3418564/02-devops-platform/01-cloud-architecture/README.md#L5-L19) | 01의 5행에 ‘비가 오는 금요일 저녁’으로 시작하는 도입이 생겼다. 본문에는 가상 사례라는 설명이 있다. |
| [e1ee4c0](https://github.com/jaegung94/jaegung94.lab/commit/e1ee4c0012ac312d1df9859a08ed6cbc07d3e64c) | 01·04·05는 `02-devops-sre-platform`으로 이동했다. 이 세 파일에서 달라진 줄은 상단 탐색 문구다. |
| [51bb6dc](https://github.com/jaegung94/jaegung94.lab/blob/51bb6dca5c1df0f4a4534dac2f4260f03ab90ddc/02-devops-sre-platform/01-cloud-architecture/README.md#L29-L35) | ‘운영 사례 · 한 영역을 잃은 검색 서비스’라는 소제목이 29행에 추가됐다. 31행의 도입은 `853828f`의 문장과 같다. |

부모 커밋 `4d0326f`의 기술 문서 14편과 비교했다. 12편에는 이전 첫 문단이 새 본문 어딘가에 그대로 있었고, 11편에는 ‘운영 사례 ·’로 시작하는 소제목이 있었다. 두 집계는 서로 겹친다.

| 표본 | 이전 본문에서 그대로 남은 줄 | 편집할 때 놓친 점 |
| --- | ---: | --- |
| [01 클라우드 아키텍처](https://github.com/jaegung94/jaegung94.lab/blob/51bb6dca5c1df0f4a4534dac2f4260f03ab90ddc/02-devops-sre-platform/01-cloud-architecture/README.md#L29-L74) | 40줄 중 39줄 | 장애 시 처리 용량을 계산하는 원리와 가상의 시간표가 한 덩어리로 남았다. |
| [04 구성 관리](https://github.com/jaegung94/jaegung94.lab/blob/51bb6dca5c1df0f4a4534dac2f4260f03ab90ddc/02-devops-sre-platform/04-configuration-management/README.md#L23-L39) | 43줄 중 43줄 | 설정 배포 이야기 안에 파일 변경, 핸들러 실행, 서비스 반영 확인을 묶었다. |
| [05 컨테이너](https://github.com/jaegung94/jaegung94.lab/blob/51bb6dca5c1df0f4a4534dac2f4260f03ab90ddc/02-devops-sre-platform/05-containers/README.md#L24-L48) | 42줄 중 41줄 | 같은 파일 복사 원리를 서로 다른 용량과 컨테이너 수로 거듭 설명했다. |

## 기술적 근거와 가상의 조건 구분하기

- **클라우드 설계** — [AWS의 정적 안정성 지침](https://aws.amazon.com/builders-library/static-stability-using-availability-zones/)은 장애 직후 새 자원 확보에 의존하지 않도록 용량을 준비하는 이유를 설명한다. 날씨와 업종, 검색 요청량과 준비 시각은 글에서 설정한 조건이다.
- **구성 관리** — [ansible-core 2.19 핸들러 문서](https://docs.ansible.com/projects/ansible-core/2.19/playbook_guide/playbooks_handlers.html)에서 변경 알림과 핸들러 실행 시점을 확인할 수 있다. 운영 검증에서는 설정 파일의 차이, 재적용 작업의 완료, 실행 중인 서비스의 응답을 각각 확인한다. 어느 시점에 배포를 중단할지는 팀이 정한다.
- **컨테이너 저장소** — [Docker의 OverlayFS 설명](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/)은 `overlay2`에서 하위 레이어의 파일을 처음 쓸 때 파일 전체가 복사될 수 있는 이유를 설명한다. 특정 파일 크기와 디스크 증가량은 해당 환경의 측정 자료가 있어야 입증할 수 있다.

도입 장면과 예시 숫자는 원고에서 만든 가정으로 분류했다. Git으로 확인할 수 있는 것은 조회한 이력에서 문구가 등장하거나 바뀐 시점이다. 최초 작성자가 정확히 어떤 프롬프트나 참고 문장에서 장면을 떠올렸는지, 당시 어떤 자료를 직접 열었는지는 커밋만으로 알 수 없다. 지금 대조한 공식 문서가 당시 작성 경위를 입증해 주는 것도 아니다.

## 다음 작업에 사용할 프롬프트

대괄호 안을 실제 작업에 맞춰 바꾼다. 조사와 집필을 분리하려면 첫 단계에서 얻은 범위와 근거만 작성 단계에 전달한다. 아래 문구는 후속 작업을 위해 작성한 예시다.

### 조사

```text
[저장소]의 [기준 커밋]에서 [문서와 문제 문구]의 변경 경위를 읽기 전용으로 조사해 주세요.
이전 파일명까지 추적해 문장과 소제목이 처음 나타난 커밋을 각각 찾고,
관련 문서에서도 같은 편집 방식이 반복되는지 비교해 주세요.
사용자가 보존하라고 한 항목, 실제로 유지한 항목, 원문이 뒷받침하는 사실,
편집자가 설정한 조건과 확인할 수 없는 경위를 구분해 근거와 함께 보고해 주세요.
```

### 새로 쓰기

```text
[승인한 제목과 목차의 범위]에 맞춰 [대상 파일]의 본문을 새로 작성해 주세요.
유지할 것은 [경로·제목·다른 문서가 참조하는 앵커·관련 실습 링크]입니다.
기존 본문의 문장, 서사, 수치와 전개 순서는 초안의 재료로 쓰지 마세요.
먼저 이 기술을 운영하는 사람이 내려야 할 결정을 뽑고 그에 맞게 소제목을 정하세요.
제품 동작은 버전·적용 조건과 공식 원문을 붙이고, 설계 대안은 각각의 이점과 비용을 설명하세요.
팀이 정할 정책과 검증할 관측값을 구분하고, 결과에 따라 다음 조치가 어떻게 달라지는지 쓰세요.
확인되지 않은 경험담이나 성능 수치를 만들지 마세요. [수정 제외 범위]는 보존하세요.
```

### 독립 검토

```text
[승인된 범위]와 [완성한 원고]를 대조해 주세요. 파일은 고치지 마세요.
소제목만 보고 각 설계 결정을 찾을 수 있는지, 예시를 빼도 원리와 절차가 남는지 확인하세요.
근거가 약한 주장은 문서 위치·출처의 적용 범위·보완할 내용을 짝지어 보고하세요.
기존 원고와의 중복은 비교 규칙과 함께 표시하고, 문장 일치 여부와 기술적 타당성을 따로 평가하세요.
변경 경로, 내부 링크와 앵커, 렌더링, 실행한 검사와 확인하지 못한 항목도 보고하세요.
```

## 검증 방법

### 문장과 소제목의 이력 확인

저장소 루트에서 Git 2.53.0으로 확인했다. [git log](https://git-scm.com/docs/git-log)의 `--follow`는 파일 하나의 이름 변경을 따라간다. [문자열 검색 옵션](https://git-scm.com/docs/git-diff) `-S`는 문자열의 출현 횟수가 달라진 변경을 찾는다. [git blame](https://git-scm.com/docs/git-blame)은 지정한 버전의 해당 줄을 마지막으로 바꾼 커밋을 보여 준다.

```sh
doc=02-devops-sre-platform/01-cloud-architecture/README.md
git log --follow --format='%h' 51bb6dc -- "$doc"
git log -S'비가 오는 금요일 저녁' --format='%h' 51bb6dc --
git log -S'운영 사례 · 한 영역을 잃은 검색 서비스' --format='%h' 51bb6dc --
git blame -L 29,31 51bb6dc -- "$doc"
```

이 저장소에서 두 문자열 검색 결과는 각각 `853828f`와 `51bb6dc`였다. 마지막 명령의 29행과 31행도 서로 다른 커밋을 가리킨다. 짧은 해시의 길이는 저장소에 따라 달라질 수 있다. 같은 파일 안에서 문장이 이동하면 출현 횟수가 그대로일 수 있으므로 해당 커밋의 전후 차이도 함께 읽는다.

<details>
<summary>14편의 첫 문단과 표본 세 편의 일치 줄 수 재현하기</summary>

두 커밋을 모두 가진 로컬 저장소와 Python 3에서 실행한다. 이 두 판본은 제목 뒤 첫 문단이 한 줄이고 마지막 줄은 다음 글로 가는 링크다. 제목 이전과 마지막 줄, 빈 줄을 제외한다. 표본의 줄 수는 소제목까지 제외하고 표의 행은 포함한다. 같은 줄이 여러 번 있으면 두 판본에 공통으로 있는 횟수까지만 센다.

```sh
python3 -B - <<'PY'
import re
import subprocess
from collections import Counter

def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8").splitlines()

def body(rev, path):
    lines = git("show", rev + ":" + path)
    title = next(i for i, line in enumerate(lines) if line.startswith("# "))
    return [line for line in lines[title + 1:-1] if line.strip()]

paths = [p for p in git("ls-tree", "-r", "--name-only", "51bb6dc")
         if re.fullmatch(r"02-devops-sre-platform/[0-9]{2}-[^/]+/README.md", p)]
kept = cases = 0
for path in sorted(paths):
    old = body("4d0326f", path)
    new = body("51bb6dc", path)
    kept += old[0] in new
    cases += any(x.startswith("## 운영 사례 · ") for x in new)
    if path.split("/")[1][:2] in {"01", "04", "05"}:
        before, after = [Counter(x for x in rows if not x.startswith("#"))
                         for rows in (old, new)]
        print(path.split("/")[1], sum((before & after).values()), sum(before.values()))
print(len(paths), kept, cases)
PY
```

출력의 앞 세 줄은 폴더명, 일치 줄 수, 이전 본문 줄 수다. 마지막 줄은 전체 문서 수, 첫 문단 유지 수, 사례 소제목이 있는 문서 수다.

```text
01-cloud-architecture 39 40
04-configuration-management 43 43
05-containers 41 42
14 12 11
```

</details>

### 발행 전 검토

1. **범위** — 수정 전후의 `git status --short --untracked-files=all`을 비교한다. 추적 파일은 `git diff --check`로 공백 오류를 확인하고 새 파일은 따로 검사한다. 다른 작업이 있었다면 해당 파일의 변경 전 지문까지 대조한다.
2. **내용** — 예시를 가리고 개념, 선택 근거, 검증 실패 시 행동이 남는지 읽는다. 같은 원리를 여러 곳에서 다른 숫자로 반복하면 하나로 통합한다. 줄 일치 수는 검토할 곳을 찾는 단서다. 줄바꿈만 바꿔도 수치가 달라지며 낮은 수치가 좋은 글을 보장하지 않는다.
3. **출처** — 주장 옆의 원문에서 대상 버전과 전제 조건을 확인한다. 제품의 기본 동작과 운영 권고, 조직의 승인 기준을 구분한다. 주소가 열리는지와 본문을 뒷받침하는지는 따로 판정한다.
4. **연결** — [Pandoc의 GFM 입력 형식](https://pandoc.org/MANUAL.html)으로 렌더링해 표, 코드 블록과 접힌 영역을 확인한다. 내부 링크를 각 파일 기준으로 풀어 대상과 앵커를 대조하고 루트부터 새 글까지 도달하는지 확인한다. 로컬 렌더링에는 GitHub 화면과 차이가 있을 수 있다.

[실습실로 돌아가기](README.md)
