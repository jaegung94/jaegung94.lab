"""No external processes, network, credentials or Terraform required."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import deploy
from policy import (BASE, Stop, check_approval, check_ticket, inspect_plan, subnet_map)
from rehearse import HERE, fixture, read_input, reviews


class PolicyTests(unittest.TestCase):
    def test_non_private_fork_and_old_main_cannot_start(self):
        repo = "example/sandbox"
        with tempfile.TemporaryDirectory() as tmp, patch.dict(deploy.ENV, {
            "GITHUB_REPOSITORY": repo, "LAB_REPOSITORY": repo, "GITHUB_ACTIONS": "true",
            "GITHUB_RUN_ATTEMPT": "1", "GITHUB_EVENT_NAME": "push", "GITHUB_SHA": "new",
            "GITHUB_REF": "refs/heads/main", "GITHUB_EVENT_PATH": str(Path(tmp) / "event"),
            "LAB_REVIEWER_IDS": "20"
        }, clear=True), patch.object(deploy, "command") as cmd, patch.object(deploy, "api") as api:
            event = Path(deploy.ENV["GITHUB_EVENT_PATH"])
            for private, fork in [(False, False), (True, True)]:
                event.write_text(json.dumps({"repository": dict(private=private, fork=fork)}))
                with self.assertRaises(Stop):
                    deploy.check_source()
            cmd.assert_not_called()
            event.write_text(json.dumps({"repository": dict(private=True, fork=False)}))
            cmd.return_value.stdout = b"new"
            api.return_value = {"object": {"sha": "old"}}
            with self.assertRaises(Stop):
                deploy.check_source()
            api.return_value = {"object": {"sha": "new"}}
            deploy.check_source()
            deploy.ENV["GITHUB_RUN_ATTEMPT"] = "2"
            with self.assertRaises(Stop):
                deploy.check_source()

    def test_actual_intent_and_bad_proposal(self):
        network = read_input("current")["network"]
        subnet_map(network, json.loads((HERE / "zones.json").read_text()))
        with self.assertRaises(Stop):
            subnet_map(network, read_input("proposal")["zones"])

    def test_allowed_transitions(self):
        for stage, expected in [("create", BASE), ("expand", {"amber"}), ("steady", set())]:
            _, added = inspect_plan(*fixture(stage), stage != "steady")
            self.assertEqual(added, expected)

    def test_block_unrelated_or_incomplete(self):
        for extra in ({"complete": False}, {"errored": True}, {"resource_drift": [{}]},
                      {"action_invocations": [{}]}, {"deferred_changes": [{}]}):
            plan, network, zones = fixture()
            with self.subTest(extra=extra), self.assertRaises(Stop):
                inspect_plan(dict(plan, **extra), network, zones, True)

    def test_destructive_and_partial_changes(self):
        for actions in (["delete"], ["create", "delete"], ["delete", "create"], ["no-op"]):
            plan, network, zones = fixture()
            plan["resource_changes"][-2]["change"]["actions"] = actions
            with self.subTest(actions=actions), self.assertRaises(Stop):
                inspect_plan(plan, network, zones, True)

    def test_forbidden_attributes(self):
        for i, key, value in [(0, "map_public_ip_on_launch", True), (2, "route_table_id", "other"),
                              (-1, "policy", "{}"), (-1, "service_name", "other"),
                              (-1, "route_table_ids", ["rtb-other"])]:
            plan, network, zones = fixture()
            plan["resource_changes"][i]["change"]["after"][key] = value
            with self.subTest(key=key), self.assertRaises(Stop):
                inspect_plan(plan, network, zones, True)

    def test_invalid_approvals(self):
        for records in ([], reviews(10), reviews(30), reviews() * 2,
                        [dict(reviews()[0], state="rejected")], [dict(reviews()[0], environments=[])]):
            with self.subTest(records=records), self.assertRaises(Stop):
                check_approval(records, ["10", "20"], "10")

    def test_ticket_is_bound_and_expires(self):
        ticket = {"sha256": "digest", "issued": 1, "target": "target"}
        check_ticket(ticket, "target", "digest", 1800)
        for args in [("wrong", "digest", 1), ("target", "wrong", 1),
                     ("target", "digest", 0), ("target", "digest", 1801)]:
            with self.subTest(args=args), self.assertRaises(Stop):
                check_ticket(ticket, *args)

    def test_unexpected_aws_role(self):
        with patch.object(deploy, "aws", return_value={"Account": "123456789012", "Arn": "wrong"}), \
                patch.dict(deploy.ENV, GITHUB_RUN_ID="1"), self.assertRaises(Stop):
            deploy.check_target("apply", {}, "state", "plans", "123456789012")

    def test_live_topology_and_missing_route(self):
        plan, network, zones = fixture("expand")
        kept, _ = inspect_plan(plan, network, zones, True)
        local = {"GatewayId": "local", "DestinationCidrBlock": network["cidr"], "State": "active"}
        tables = [{"Routes": [local], "Associations": [{"Main": True}]}]
        subnets = []
        for k, (sid, tid) in kept.items():
            subnets.append(dict(SubnetId=sid, CidrBlock=f"10.42.{zones[k]['slot']}.0/24",
                                MapPublicIpOnLaunch=False, AvailabilityZone=zones[k]["az"], State="available"))
            association = dict(Main=False, SubnetId=sid, AssociationState={"State": "associated"})
            route = dict(GatewayId="vpce-test", State="active", DestinationPrefixListId="pl-test")
            tables.append(dict(RouteTableId=tid, Routes=[local, route], Associations=[association]))
        endpoint = dict(VpcEndpointId="vpce-test", State="available", VpcEndpointType="Gateway",
                        ServiceName="com.amazonaws.ap-northeast-2.s3", RouteTableIds=["rtb-blue", "rtb-green"],
                        PolicyDocument=plan["resource_changes"][-1]["change"]["before"]["policy"])
        responses = {"describe-subnets": {"Subnets": subnets},
                     "describe-route-tables": {"RouteTables": tables},
                     "describe-vpc-endpoints": {"VpcEndpoints": [endpoint]}}
        with patch.object(deploy, "aws", side_effect=lambda _, op, *args: responses[op]):
            deploy.check_live(plan, network, zones, kept)
            tables[-1]["Routes"].pop()
            with self.assertRaises(Stop):
                deploy.check_live(plan, network, zones, kept)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan, self.network, self.zones = fixture("create")
        (self.root / "zones.json").write_text(json.dumps(self.zones))
        self.start(patch.object(deploy, "HERE", self.root))
        self.calls = []
        self.start(patch.dict(deploy.ENV, {
            "LAB_ACCOUNT_ID": "123456789012", "LAB_STATE_BUCKET": "state", "LAB_PLAN_BUCKET": "plans",
            "LAB_NETWORK": json.dumps(self.network), "LAB_REVIEWER_IDS": "20",
            "GITHUB_REPOSITORY": "example/sandbox", "GITHUB_RUN_ID": "1", "GITHUB_ACTOR_ID": "10",
            "GITHUB_SHA": "a" * 40, "GITHUB_OUTPUT": str(self.root / "output"),
        }, clear=True))
        self.start(patch("subprocess.run", side_effect=AssertionError("external process forbidden")))
        self.start(patch.object(deploy, "summary"))
        self.start(patch.object(deploy, "check_source"))
        self.start(patch.object(deploy, "check_target"))
        self.start(patch.object(deploy, "api", return_value=reviews()))
        self.start(patch.object(deploy, "prepare", return_value=self.root))
        self.start(patch.object(deploy, "ticket_target", return_value="target"))
        self.start(patch.object(deploy, "aws", side_effect=self.fake_storage))
        self.start(patch.object(deploy, "command", side_effect=self.fake_cli))
        self.make = self.start(patch.object(deploy, "make_plan"))
        self.make.side_effect = self.fake_plan
        self.run_plan()

    def start(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def fake_plan(self, root, name, network, zones):
        (root / name).write_bytes(name.encode())
        if name == "verify.tfplan":
            return {}, set()
        return self.plan, BASE

    def fake_storage(self, service, op, *args):
        self.assertEqual(service, "s3api")
        if op == "put-object":
            self.assertIn("--if-none-match", args)
            self.saved = Path(args[-1]).read_bytes()
            return {"VersionId": "one"}
        self.assertEqual(op, "get-object")
        self.assertEqual(args[-3:-1], ("--version-id", "one"))
        Path(args[-1]).write_bytes(self.saved)
        return {}

    def fake_cli(self, *args, cwd, **kwargs):
        if args[:2] == ("terraform", "show"):
            return SimpleNamespace(stdout=json.dumps(self.plan))
        self.assertEqual(args[:2], ("terraform", "apply"))
        self.calls.append(args[-1])
        return SimpleNamespace(stdout=b"", returncode=0)

    def run_plan(self):
        deploy.run("plan")
        output = dict(line.split("=", 1) for line in (self.root / "output").read_text().splitlines())
        self.assertEqual(output["ready"], "true")
        deploy.ENV["LAB_TICKET"] = output["ticket"]

    def test_only_approved_plan_runs_once(self):
        deploy.run("apply")
        self.assertEqual(self.calls, ["approved.tfplan"])
        self.assertEqual(self.make.call_args.args[1], "verify.tfplan")

    def test_swapped_object_never_applies(self):
        self.saved = b"other"
        with self.assertRaises(Stop):
            deploy.run("apply")
        self.assertFalse(self.calls)

    def test_missing_review_stops_before_aws_access(self):
        with patch.object(deploy, "api", return_value=[]), self.assertRaises(Stop):
            deploy.run("apply")
        self.assertFalse(self.calls)
        self.assertEqual(deploy.aws.call_count, 1)  # Plan upload only.

    def test_expires_during_recheck(self):
        issued = json.loads(deploy.ENV["LAB_TICKET"])["issued"]
        with patch("deploy.time.time", side_effect=[issued + 1, issued + 1800]), self.assertRaises(Stop):
            deploy.run("apply")
        self.assertFalse(self.calls)

    def test_changed_plan_never_applies(self):
        self.make.side_effect = None
        self.make.return_value = (dict(self.plan, output_changes={"extra": {}}), BASE)
        with self.assertRaises(Stop):
            deploy.run("apply")
        self.assertFalse(self.calls)

    def test_failure_never_retries_or_destroys(self):
        def fail(*args, cwd, **kwargs):
            result = self.fake_cli(*args, cwd=cwd)
            if args[1] == "apply":
                addr = self.plan["resource_changes"][-1]["address"]
                result.returncode = 1
                result.stdout = json.dumps({"type": "apply_errored", "@message": "raw-detail",
                                            "hook": {"resource": {"addr": addr}}})
            return result
        with patch.object(deploy, "command", side_effect=fail), self.assertRaises(Stop):
            deploy.run("apply")
        self.assertEqual(self.calls, ["approved.tfplan"])
        self.assertEqual(self.make.call_args.args[1], "compare.tfplan")
        self.assertIn("실패 응답", str(deploy.summary.call_args))
        self.assertNotIn("raw-detail", str(deploy.summary.call_args_list))

    def test_converged_run_has_no_ticket(self):
        self.make.side_effect = None
        self.make.return_value = ({}, set())
        with patch.object(deploy, "write_output") as output:
            deploy.run("plan")
            output.assert_not_called()


if __name__ == "__main__":
    unittest.main()
