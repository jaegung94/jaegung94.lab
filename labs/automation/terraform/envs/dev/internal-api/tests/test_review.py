import unittest

from review import verify


def plan(operation):
    drain = operation == "drain"
    full = {"api-a1": "i-1", "api-a2": "i-2", "api-c1": "i-3"}
    reduced = {"api-a2": "i-2", "api-c1": "i-3"}
    target = {"target_id": "i-1", "port": 8080, "target_group_arn": "tg"}
    return {
        "complete": True,
        "applyable": True,
        "resource_changes": [{
            "mode": "managed",
            "type": "aws_lb_target_group_attachment",
            "index": "api-a1",
            "change": {
                "actions": ["delete" if drain else "create"],
                "before": target if drain else None,
                "after": None if drain else target,
            },
        }],
        "output_changes": {
            "members": {"before": full if drain else reduced, "after": reduced if drain else full},
            "target_group_arn": {"before": "tg", "after": "tg"},
        },
    }


class ReviewTest(unittest.TestCase):
    def test_drain_and_restore(self):
        for op in ("drain", "restore"):
            self.assertEqual(verify(plan(op), op, "api-a1"), "i-1")

    def test_wrong_operation_or_server(self):
        for op, key in (("drain", "api-a2"), ("restore", "api-a1")):
            with self.assertRaises(ValueError):
                verify(plan("drain"), op, key)

    def test_unrelated_change(self):
        data = plan("drain")
        data["resource_changes"].append({"mode": "managed", "type": "aws_security_group",
                                         "change": {"actions": ["update"]}})
        with self.assertRaises(ValueError):
            verify(data, "drain", "api-a1")

    def test_wrong_group_or_port(self):
        for key, value in (("target_group_arn", "other"), ("port", 8081), ("target_id", "i-2")):
            data = plan("restore")
            data["resource_changes"][0]["change"]["after"][key] = value
            with self.assertRaises(ValueError):
                verify(data, "restore", "api-a1")
