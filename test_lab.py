import unittest

from lab import POLICY, authorize


class BoundedDelegationTest(unittest.TestCase):
    def test_orchestrator_can_spawn_a_worker(self):
        result = authorize({"role": "orchestrator", "depth": 0}, "spawn", POLICY)
        self.assertTrue(result["allowed"])
        self.assertTrue(result["reason"])

    def test_orchestrator_can_read_and_write(self):
        for action in ("read", "write"):
            result = authorize({"role": "orchestrator", "depth": 0}, action, POLICY)
            self.assertTrue(result["allowed"])

    def test_worker_can_read(self):
        result = authorize({"role": "worker", "depth": 1}, "read", POLICY)
        self.assertTrue(result["allowed"])

    def test_worker_cannot_spawn(self):
        result = authorize({"role": "worker", "depth": 1}, "spawn", POLICY)
        self.assertFalse(result["allowed"])
        self.assertTrue(result["reason"])

    def test_worker_cannot_write(self):
        result = authorize({"role": "worker", "depth": 1}, "write", POLICY)
        self.assertFalse(result["allowed"])
        self.assertTrue(result["reason"])

    def test_depth_above_one_is_denied(self):
        result = authorize({"role": "worker", "depth": 2}, "read", POLICY)
        self.assertFalse(result["allowed"])

    def test_unknown_action_is_denied(self):
        result = authorize({"role": "worker", "depth": 1}, "delete", POLICY)
        self.assertFalse(result["allowed"])

    def test_malformed_actor_is_denied(self):
        bad_actors = [
            None,
            "worker",
            {},
            {"role": "worker", "depth": "1"},
            {"role": "worker", "depth": True},
            {"role": "admin", "depth": 0},
        ]
        for actor in bad_actors:
            with self.subTest(actor=actor):
                result = authorize(actor, "read", POLICY)
                self.assertFalse(result["allowed"])
                self.assertTrue(result["reason"])

    def test_missing_or_malformed_policy_is_denied(self):
        bad_policies = [
            None,
            {},
            {"max_depth": 1},
            {"max_depth": 0, "workers_read_only": True},
            {"max_depth": True, "workers_read_only": True},
            {"max_depth": 1, "workers_read_only": False},
        ]
        for policy in bad_policies:
            with self.subTest(policy=policy):
                result = authorize({"role": "worker", "depth": 1}, "read", policy)
                self.assertFalse(result["allowed"])

    def test_denial_does_not_change_the_request(self):
        actor = {"role": "worker", "depth": 1}
        before = dict(actor)
        result = authorize(actor, "spawn", POLICY)
        self.assertFalse(result["allowed"])
        self.assertEqual(actor, before)


if __name__ == "__main__":
    unittest.main()
