import re  # 생성된 설정에서 샤드 번호와 복제본 이름을 읽기 위해 정규식을 사용한다.
import tempfile  # 테스트가 끝나면 자동으로 정리되는 임시 폴더를 만들 때 쓴다.
import unittest  # 테스트를 실행하고 실제 결과와 기댓값을 비교하는 표준 모듈이다.
from pathlib import Path  # 설정 파일 경로를 다루는 Path를 불러온다.

from fleet import render, shard_for  # 실제 설정 생성 함수와 서버 배정 함수를 가져와 함께 검증한다.


class ShardAssignmentTest(unittest.TestCase):  # 샤드별 수집기 구성과 서버 배정 결과를 검사하는 테스트를 묶는다.
    def test_each_host_is_kept_by_one_ha_pair(self):  # 가상 서버마다 담당 샤드에 고가용성(HA) 수집기 한 쌍이 있는지 확인한다.
        with tempfile.TemporaryDirectory() as directory:  # 테스트용 설정을 임시 폴더에 만들고 검사가 끝나면 정리한다.
            root = Path(directory)  # 임시 폴더 이름을 파일 탐색에 쓸 수 있는 경로 객체로 바꾼다.
            render(root, "ap-northeast-2", "ws-00000000-0000-0000-0000-000000000000")  # 서울 리전과 예시 워크스페이스 ID로 수집기 설정을 생성한다.
            members = {}  # 샤드 번호를 키로 삼아 거기에 속한 복제본 이름을 모을 사전을 준비한다.
            for path in root.glob("*.yml"):  # 생성된 YAML 파일을 하나씩 살펴본다.
                config = path.read_text()  # 설정 파일 내용을 문자열로 읽는다.
                shard = int(re.search(r"regex: '(\d+)'\s+action: keep", config).group(1))  # 대상 유지 규칙에서 이 수집기가 맡는 샤드 번호를 찾아 정수로 바꾼다.
                self.assertIn("modulus: 4\n", config)  # 해시를 4로 나눠 서버를 네 샤드로 나누는 설정인지 확인한다.
                cluster = re.search(r"cluster: (.+)", config).group(1)  # AMP가 같은 HA 그룹을 식별할 때 쓰는 cluster 라벨의 값을 읽는다.
                replica = re.search(r"__replica__: ([ab])", config).group(1)  # 그 그룹 안에서 수집기를 구분하는 복제본 이름 a 또는 b를 읽는다.
                self.assertEqual(cluster, f"ec2-prod-ap-northeast-2-shard-{shard}")  # 같은 샤드의 두 복제본이 리전과 샤드 번호가 담긴 그룹 이름을 쓰는지 확인한다.
                members.setdefault(shard, []).append(replica)  # 해당 샤드의 목록에 이번 파일에서 읽은 복제본 이름을 추가한다.

            counts = [0] * 4  # 샤드 네 개에 배정된 서버 수를 각각 0에서 세기 시작한다.
            for number in range(2000):  # 인벤토리 예제와 같은 가상 서버 2,000대를 차례로 검사한다.
                shard = shard_for(f"i-{number:017x}")  # 번호로 가상 EC2 ID를 만들고 실제 배정 함수로 담당 샤드를 구한다.
                self.assertEqual(sorted(members[shard]), ["a", "b"])  # 담당 샤드에 복제본 a와 b가 하나씩 있는지 확인한다.
                counts[shard] += 1  # 이 서버를 맡은 샤드의 집계에 한 대를 더한다.
            self.assertEqual(counts, [476, 517, 504, 503])  # 샤드별 대수를 알려진 결과와 비교해 배정 방식의 변경을 감지한다.


if __name__ == "__main__":  # 이 테스트 파일을 직접 실행했는지 확인한다.
    unittest.main()  # 테스트 실행기를 시작해 통과 여부와 실패 원인을 출력한다.
