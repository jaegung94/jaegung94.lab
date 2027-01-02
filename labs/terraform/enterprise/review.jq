# Inspect the supplied fragment. An empty result is not an approval.
def reason:
  if (.actions | type) != "array" then
    error("change.actions 배열이 필요합니다")
  elif (.actions | index("delete")) != null then
    "삭제 또는 교체"
  elif .actions == ["update"] then
    .before.message_retention_seconds as $before
    | .after.message_retention_seconds as $after
    | if .after_unknown == true or .after_unknown.message_retention_seconds == true then
        "변경 후 보관 기간 미확정"
      elif ($before | type) != "number" or ($after | type) != "number" then
        "보관 기간 비교 불가"
      elif $after < $before then
        "보관 기간 단축 \($before)초 → \($after)초"
      else empty end
  elif .actions == ["no-op"] or .actions == ["create"] then
    empty
  else
    "추가 검토가 필요한 동작"
  end;

if (.resource_changes | type) != "array" then
  error("resource_changes 배열이 필요합니다")
else
  .resource_changes[]
  | select(.mode == "managed" and .type == "aws_sqs_queue")
  | .address as $address
  | .change | reason
  | "REVIEW " + $address + " | " + .
end
