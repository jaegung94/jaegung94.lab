#!/usr/bin/env bash
# CloudWatch Logs에서 특정 패턴이 포함된 로그 스트림을 찾아 삭제합니다.
#
# 주의:
# - CloudWatch Logs는 개별 로그 이벤트 삭제 API를 제공하지 않습니다.
# - 이 스크립트는 필터에 매칭되는 이벤트가 포함된 "로그 스트림 전체"를 삭제합니다.
# - 기본 동작은 dry-run이며, 실제 삭제는 --execute 옵션이 필요합니다.

set -euo pipefail

REGION="${AWS_DEFAULT_REGION:-ap-northeast-2}"
LOG_GROUP=""
FILTER_PATTERN=""
START_TIME=""
END_TIME=""
STREAM_PREFIX=""
EXECUTE="false"
YES="false"
MAX_STREAMS="100"

usage() {
  cat <<'EOF'
Usage:
  cloudwatch-delete-filtered-log-streams.sh \
    --log-group <LOG_GROUP_NAME> \
    --filter-pattern '<FILTER_PATTERN>' \
    [--start-time 'YYYY-MM-DD HH:MM:SS'] \
    [--end-time 'YYYY-MM-DD HH:MM:SS'] \
    [--stream-prefix <PREFIX>] \
    [--max-streams <N>] \
    [--execute] \
    [--yes]

Examples:
  # Dry-run: ERROR가 포함된 이벤트가 있는 로그 스트림 확인
  ./cloudwatch-delete-filtered-log-streams.sh \
    --log-group /aws/lambda/my-function \
    --filter-pattern '"ERROR"'

  # 최근 2시간 안에 특정 requestId가 포함된 로그 스트림 삭제
  ./cloudwatch-delete-filtered-log-streams.sh \
    --log-group /aws/eks/prod/application \
    --filter-pattern '"requestId=abc-123"' \
    --start-time '2026-07-07 10:00:00' \
    --end-time '2026-07-07 12:00:00' \
    --execute

Notes:
  - CloudWatch Logs 필터 패턴 문법을 그대로 사용합니다.
  - 개별 로그 이벤트만 삭제할 수는 없습니다. 매칭된 이벤트가 들어 있는 로그 스트림 전체가 삭제됩니다.
  - AWS_DEFAULT_REGION이 없으면 ap-northeast-2를 사용합니다.
EOF
}

to_epoch_ms() {
  local value="$1"

  if [[ -z "$value" ]]; then
    echo ""
    return 0
  fi

  if date -u -j -f "%Y-%m-%d %H:%M:%S" "$value" +%s >/dev/null 2>&1; then
    date -u -j -f "%Y-%m-%d %H:%M:%S" "$value" +%s | awk '{print $1 * 1000}'
  else
    date -u -d "$value" +%s | awk '{print $1 * 1000}'
  fi
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --log-group)
      LOG_GROUP="${2:?--log-group 값을 입력하세요}"
      shift 2
      ;;
    --filter-pattern)
      FILTER_PATTERN="${2:?--filter-pattern 값을 입력하세요}"
      shift 2
      ;;
    --start-time)
      START_TIME="${2:?--start-time 값을 입력하세요}"
      shift 2
      ;;
    --end-time)
      END_TIME="${2:?--end-time 값을 입력하세요}"
      shift 2
      ;;
    --stream-prefix)
      STREAM_PREFIX="${2:?--stream-prefix 값을 입력하세요}"
      shift 2
      ;;
    --max-streams)
      MAX_STREAMS="${2:?--max-streams 값을 입력하세요}"
      shift 2
      ;;
    --execute)
      EXECUTE="true"
      shift
      ;;
    --yes)
      YES="true"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ -z "$LOG_GROUP" || -z "$FILTER_PATTERN" ]]; then
  usage
  exit 1
fi

START_MS=$(to_epoch_ms "$START_TIME")
END_MS=$(to_epoch_ms "$END_TIME")

args=(
  logs filter-log-events
  --region "$REGION"
  --log-group-name "$LOG_GROUP"
  --filter-pattern "$FILTER_PATTERN"
  --query 'events[].logStreamName'
  --output text
)

if [[ -n "$START_MS" ]]; then
  args+=(--start-time "$START_MS")
fi

if [[ -n "$END_MS" ]]; then
  args+=(--end-time "$END_MS")
fi

if [[ -n "$STREAM_PREFIX" ]]; then
  args+=(--log-stream-name-prefix "$STREAM_PREFIX")
fi

echo "[검색 조건]"
echo "  region         : $REGION"
echo "  log group      : $LOG_GROUP"
echo "  filter pattern : $FILTER_PATTERN"
echo "  start time     : ${START_TIME:-전체}"
echo "  end time       : ${END_TIME:-전체}"
echo "  stream prefix  : ${STREAM_PREFIX:-없음}"
echo "  max streams    : $MAX_STREAMS"
echo ""

streams=()
while IFS= read -r stream; do
  streams+=("$stream")
done < <(aws "${args[@]}" | tr '\t' '\n' | sed '/^$/d' | sort -u | head -n "$MAX_STREAMS")

if [[ "${#streams[@]}" -eq 0 ]]; then
  echo "매칭된 로그 스트림이 없습니다."
  exit 0
fi

echo "[삭제 대상 로그 스트림]"
printf '  %s\n' "${streams[@]}"
echo ""
echo "대상 개수: ${#streams[@]}"

if [[ "$EXECUTE" != "true" ]]; then
  echo ""
  echo "Dry-run 모드입니다. 실제 삭제하려면 --execute 옵션을 추가하세요."
  exit 0
fi

if [[ "$YES" != "true" ]]; then
  echo ""
  echo "주의: 위 로그 스트림 전체가 삭제됩니다. 개별 이벤트만 삭제되는 것이 아닙니다."
  read -r -p "정말 삭제하려면 DELETE 를 입력하세요: " confirm
  if [[ "$confirm" != "DELETE" ]]; then
    echo "삭제를 취소했습니다."
    exit 1
  fi
fi

for stream in "${streams[@]}"; do
  echo "Deleting: $stream"
  aws logs delete-log-stream \
    --region "$REGION" \
    --log-group-name "$LOG_GROUP" \
    --log-stream-name "$stream"
done

echo "완료: ${#streams[@]}개 로그 스트림 삭제"
