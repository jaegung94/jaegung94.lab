[← DevOps · SRE · Platform](../README.md) · [운영 방법론](../METHODS.md) · [실습실](../../labs/README.md) · [Lab](../../README.md)

# FinOps와 클라우드 비용 관리

FinOps는 기술 지출을 서비스의 성과와 연결해 관리하는 운영 방식이다. 재무 담당자는 지출과 계약을 관리하고 제품 담당자는 수요와 가치를 설명한다. 엔지니어는 자원 사용이 바뀌는 이유와 변경할 때의 위험을 검토한다. 이들이 같은 기간과 비용 범위를 놓고 판단할 수 있어야 한다.

[FinOps Framework](https://www.finops.org/framework/)의 [Inform, Optimize, Operate](https://www.finops.org/framework/phases/)는 정보를 확보하고, 대안을 선택하고, 실행한 결과를 다시 평가하는 반복 과정이다. 아래에서는 각 단계에서 필요한 자료, 담당자의 결정과 검증 기준을 AWS 비용 관리에 적용한다.

## 1. 관리 범위와 책임을 정한다

비용 관리 단위는 결정을 내릴 수 있는 범위에 맞춘다. 제품 단위의 수익성, 운영 환경의 예산, 공용 네트워크의 효율, 계약 전체의 할인은 각각 대상이 다르다. 공용 계약을 팀별 청구서만으로 평가하면 다른 팀이 사용 중인 혜택을 놓칠 수 있다.

| 판단 | 필요한 자료 | 책임과 결과물 |
| --- | --- | --- |
| 비용 발생 지점 | 결제 계정, 사용 계정, 서비스, 리전, 사용 유형 | 재무·FinOps 담당이 원천 합계와 비용 분류표를 확정한다. |
| 수요와 비용의 관계 | 제품별 완료량, 이용자 구성과 사업 일정 | 제품 담당이 수요 전망과 유지할 서비스 품질을 정한다. |
| 자원 조정 가능성 | 사용량 분포, 기술 제약, 성능과 장애 대응 여유 | 서비스·플랫폼팀이 검증할 대상과 복구 조건을 제출한다. |
| 장기 구매 조건 | 기존 약정과 만료일, 이전 계획, 수요 하락 전망 | 구매 권한자가 계약 범위와 재검토 시점을 승인한다. |

## 2. 비용 데이터를 수집하고 대조한다

[수집 기준](https://www.finops.org/framework/capabilities/data-ingestion/)에는 원천, 갱신 주기, 누락을 판정할 시점과 조정 내역을 반영할 방법이 들어간다. 보고서마다 결제 기간, 사용 기간, 통화, 세금과 환불, 할인 포함 여부를 명시한다.

AWS에서는 [Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)로 변화가 큰 서비스와 사용 유형을 좁힌 뒤 [CUR 2.0 테이블](https://docs.aws.amazon.com/cur/latest/userguide/table-dictionary-cur2.html)의 상세 항목에서 수량과 비용의 관계를 확인할 수 있다. [기존 비용 및 사용 보고서(CUR)](https://docs.aws.amazon.com/cur/latest/userguide/what-is-cur.html)의 월중 보고서는 해당 월의 누적 자료다. 같은 월의 보고서를 모두 더하면 중복이 발생하므로 사용 중인 내보내기 형식과 버전 관리 설정을 확인한다.

### 비용 기준의 선택

- **청구 대조**에는 청구 기간에 반영된 사용료, 구매, 할인, 크레딧과 세금 항목을 사용한다. 서비스 사용 분석에서 제외한 항목은 차이 조정표에 남긴다.
- **기간별 운영 원가**에는 [약정 비용을 사용 기간에 배분한 금액](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-advanced.html)을 사용할 수 있다. 이미 배분한 선결제 금액을 같은 분석에 다시 포함하지 않는다.
- **기술 변경 평가**에는 변경으로 실제 줄일 수 있는 비용을 사용한다. 공용 장비의 배분액이 감소해도 계약상 지출과 운영 대수가 그대로라면 현금 지출에 미치는 효과를 별도로 계산한다.

자료를 적재한 후에는 원천과 집계 결과의 기간별 금액을 대조한다. 사용량은 통화처럼 일괄 합산할 수 없다. 시간, 저장 용량, 요청 수처럼 단위가 같은 사용 유형끼리 비교한다.

## 3. 서비스와 팀에 비용을 배분한다

[비용 배분](https://www.finops.org/framework/capabilities/allocation/)의 목적은 담당자가 바꿀 수 있는 사용량과 공용 기반을 유지하는 부담을 구분하는 데 있다. 계정, 자원 식별자와 소유자 매핑을 먼저 사용하고 환경이나 제품처럼 추가 구분이 필요한 부분에 태그를 적용한다.

AWS에서는 자원에 태그를 부여하고 결제 자료에서 [비용 배분 태그로 활성화](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html)하는 절차가 구분된다. [지원되는 태그와 보고서](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)를 확인하고, 소유 팀이 바뀌었을 때 과거 비용이 현재 팀으로 일괄 이동하지 않도록 적용 기간을 관리한다.

| 비용 성격 | 배분 방법 | 해석할 때의 한계 |
| --- | --- | --- |
| 전용 자원 | 소유 서비스에 직접 귀속 | 한 계정 안에서 공유하는 자원이 섞였는지 확인한다. |
| 공통 플랫폼 | 예약한 용량, 실제 사용량 또는 합의된 비율 | 예약량과 사용량 중 어떤 기준이 증설 원인을 잘 설명하는지 평가한다. |
| 공통 보안·감사 | 중앙 예산에 두거나 합의한 기준으로 분담 | 필수 보존과 통제를 축소하도록 유도하지 않는지 검토한다. |
| 아직 소유자를 찾지 못한 비용 | 미배분 항목으로 공개 | 확인 담당자와 처리 시한을 정한다. |

같은 비용 기준에서 직접 귀속액, 나눈 공용비, 중앙에 남긴 비용과 미배분액의 합을 원천 총액과 맞춘다. 배분 내역을 팀에 제공하는 쇼백(showback)에서 실제 예산에 부과하는 차지백(chargeback)으로 전환할 때는 이의 제기와 정산 절차까지 합의한다.

## 4. 서비스 단위 비용을 해석한다

[단위 경제성](https://www.finops.org/framework/capabilities/unit-economics/)을 분석할 때는 사용자에게 제공한 성과와 기술 자원 사용을 구분한다. 분모로 선택한 단위가 제품의 가치를 설명하는지, 반복 처리나 실패 때문에 부풀려지지 않는지 확인한다.

`서비스 단위 원가 = 같은 기간의 서비스 귀속 원가 ÷ 유효한 성과량`

분모와 분자에는 같은 서비스 범위와 시간대를 적용한다. 실패에 소비된 자원도 원가에 포함하고 재처리는 중복 성과로 세지 않는다. 성과량이 없으면 단위 원가는 계산할 수 없으므로 유지비를 별도로 보고한다.

원가가 변한 이유를 찾으려면 사용 유형별로 **성과 한 단위에 소비한 자원량**과 **자원 한 단위에 지불한 가격**을 나눠 본다. 처리 대상의 크기나 품질 요구가 달라졌다면 같은 등급끼리 비교한다. 고정비가 큰 서비스는 이용량이 줄어도 단위 원가가 상승할 수 있다.

## 5. 예산·예측·이상 지출 관리

[예산](https://www.finops.org/framework/capabilities/budgeting/)은 지출에 사용할 수 있도록 합의한 범위다. [예측](https://www.finops.org/framework/capabilities/forecasting/)은 현재의 사용 추이, 남은 의무 지출과 사업 계획을 바탕으로 계산한 전망이다. 제품 출시, 서비스 종료, 데이터 이전처럼 과거 추세에서 보이지 않는 변화는 담당자가 일정과 비용 항목을 직접 반영한다.

- 예측이 예산을 넘으면 수요 변화와 단위 원가 변화를 분리한다. 정상 성장에 필요한 증액인지, 구성 변경을 검토할 대상인지 결정한다.
- [이상 지출](https://www.finops.org/framework/capabilities/anomaly-management/)은 예산 안에서도 발생한다. 알림에 포함된 결제 범위, 사용 계정과 사용 유형을 최근 변경 기록과 연결한다. 자료 누락이나 뒤늦은 정산도 확인한다.
- [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)와 [Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)은 청구 처리의 영향을 받는다. 급격한 사용 증가를 제어하려면 자원 생성 권한, 작업 동시성, 서비스 할당량과 운영 경보를 함께 설계한다.

## 6. 사용량과 구매 조건을 순서대로 검토한다

[사용량 최적화](https://www.finops.org/framework/capabilities/workload-optimization/)는 계속 필요한 자원을 결정하는 과정이다. 장기간 사용되지 않는 자원은 소유자와 복구 의무를 확인한다. 규모를 줄이려면 평균 사용률 외에 업무 피크, 저장소 처리량과 장애 시 필요한 여유를 측정한다. 보관 계층을 바꿀 때는 조회 빈도, 복구 시간과 이전 비용을 포함한다.

[요금 최적화](https://www.finops.org/framework/capabilities/rate-optimization/)는 조정 후에도 남는 사용량을 대상으로 한다. AWS [Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html)는 시간당 지출 약정을 수반한다. 기존 약정의 만료와 서비스 이전 일정을 겹쳐 보고 수요가 낮아져도 유지될 사용량을 추정한다.

| 지표 | 의미 | 의사결정 |
| --- | --- | --- |
| [이용률](https://docs.aws.amazon.com/savingsplans/latest/userguide/ce-sp-usingPR.html) | 보유한 약정 중 실제 사용에 적용된 몫 | 미사용 구간, 적용 가능한 사용 유형, 계약 중복을 먼저 찾는다. |
| [적용률](https://docs.aws.amazon.com/savingsplans/latest/userguide/ce-sp-usingCR.html) | 할인 대상 사용량 중 약정 혜택을 받은 몫 | 미적용 사용량이 반복되는지, 일시적인 증가인지 확인한다. |

이용률이 높더라도 앞으로 사용량이 줄어들 예정이면 신규 구매의 근거가 약해진다. 구매 전에는 현재 조건 유지, 기간과 범위가 다른 약정, 구매 연기를 같은 수요 전망으로 비교한다.

## 7. 실행 결과를 다음 계획에 반영한다

변경 제안에는 비교할 기준 기간, 조정 대상, 기대 효과와 전환비, [품질 목표](../11-sre/README.md), 실행 책임자와 중단 조건을 남긴다. 적용 직후에는 서비스 상태와 자원 사용을 보고, 청구 자료가 도착하면 같은 기준으로 실제 지출을 다시 대조한다.

정산할 때 지출 감소, 미래 증설을 미룬 효과, 부서 간 배분 변동을 구분한다. 효과가 예상과 다르면 수량·단가·수요 전망 중 어느 가정을 바꿔야 하는지 기록한다. 반복 검증한 기준은 다음 예산과 설계 검토에 반영한다.

[실습 · AWS 태그, 예약 운영, 유휴 자원과 비용 알림](../../labs/aws-finops.md)

[다음 분야 · AI Infra · Agent Ops](../../03-ai-infra-agent-ops/README.md)
