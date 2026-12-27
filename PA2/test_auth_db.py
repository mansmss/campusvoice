"""Needs an empty throwaway database: TEST_DATABASE_URL=postgresql:///campusvoice_test"""
import os
import unittest

URL = os.environ.get("TEST_DATABASE_URL")


@unittest.skipUnless(URL, "TEST_DATABASE_URL is not set")
class AuthDatabaseTest(unittest.TestCase):
    def setUp(self):
        from poc.pgstore import Store
        self.store = Store(URL)
        with self.store.connect() as db:
            db.execute("DROP TABLE IF EXISTS status_events, comments, votes, reports, sessions, users")
        self.store.init()

    def account(self, name):
        token = self.store.register({"username": name, "password": "password123"})
        return self.store.user(token), token

    def test_register_login_logout(self):
        user, token = self.account("alice")
        self.assertEqual(user["role"], "student")
        with self.assertRaises(PermissionError):
            self.store.login({"username": "alice", "password": "wrong-password"})
        with self.store.connect() as db:
            stored = db.execute("SELECT password_hash FROM users WHERE username='alice'").fetchone()
        self.assertNotIn("password123", stored["password_hash"])
        self.store.logout(token)
        self.assertIsNone(self.store.user(token))

    def test_duplicate_and_seed_login_rejected(self):
        from poc.demo import Conflict
        self.account("alice")
        with self.assertRaises(Conflict):
            self.account("ALICE")
        with self.assertRaises(PermissionError):
            self.store.login({"username": "demo_data", "password": "password123"})

    def test_roles_votes_and_persistence(self):
        from poc.pgstore import Store
        alice, _ = self.account("alice")
        boss, token = self.account("boss")
        advance = {"op": "advance", "id": 1, "actor": "Administrator"}
        with self.assertRaises(PermissionError):
            self.store.act(alice, advance)
        for _ in range(2):
            report = self.store.act(alice, {"op": "vote", "id": 1, "enabled": True})
        self.assertEqual(report["votes"], 1)
        self.store.set_role("boss", "administrator")
        boss = self.store.user(token)
        self.store.act(boss, advance)
        again = Store(URL)
        report = next(r for r in again.act(boss, {"op": "feed"}) if r["id"] == 1)
        self.assertEqual((report["state"], len(report["history"])), ("Under Review", 1))


if __name__ == "__main__":
    unittest.main()
