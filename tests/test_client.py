import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fidem"))

from tools.client import FidemError, check_key, clean_domain, lookup, summary  # noqa: E402


class CleanDomain(unittest.TestCase):
    def test_accepts_domains_and_urls(self):
        self.assertEqual(clean_domain("Shop.COM"), "shop.com")
        self.assertEqual(clean_domain("https://www.shop.com/product/1?x=1#y"), "shop.com")
        self.assertEqual(clean_domain("shop.co.uk:443"), "shop.co.uk")
        self.assertEqual(clean_domain("tienda-demo.fidemcheck.com."), "tienda-demo.fidemcheck.com")

    def test_refuses_what_is_not_a_public_domain(self):
        for bad in ("", "localhost", "127.0.0.1", "http://10.0.0.1/", "user:pw@shop.com", "printer.local",
                    "db.internal", "shop", "-bad-.com", "a" * 64 + ".com", "x" * 3000):
            with self.assertRaises(FidemError, msg=bad):
                clean_domain(bad)


class Lookup(unittest.TestCase):
    def test_waits_for_a_partial_answer(self):
        answers = [(200, {"lookup_status": "in_progress", "retry_after_seconds": 5}),
                   (200, {"lookup_status": "complete", "decision": "not_verified", "domain": "shop.com"})]
        slept = []
        got = lookup("shop.com", get=lambda d, k: answers.pop(0), sleep=slept.append)
        self.assertEqual(got["decision"], "not_verified")
        self.assertEqual(slept, [5.0])

    def test_returns_partial_when_out_of_time(self):
        got = lookup("shop.com", max_wait=1, get=lambda d, k: (200, {"lookup_status": "in_progress", "retry_after_seconds": 30}),
                     sleep=lambda s: self.fail("should not wait"))
        self.assertEqual(got["lookup_status"], "in_progress")

    def test_sends_key_only_when_set(self):
        seen = []
        lookup("shop.com", {"api_key": " k1 "}, get=lambda d, k: seen.append(k) or (200, {"decision": "x"}))
        lookup("shop.com", {}, get=lambda d, k: seen.append(k) or (200, {"decision": "x"}))
        self.assertEqual(seen, ["k1", ""])

    def test_errors_never_carry_the_key(self):
        with self.assertRaises(FidemError) as e:
            lookup("shop.com", {"api_key": "secret123"}, get=lambda d, k: (400, {"error": "bad", "detail": "key secret123 bad"}))
        self.assertNotIn("secret123", str(e.exception))
        with self.assertRaises(FidemError):
            lookup("shop.com", {"api_key": "x"}, get=lambda d, k: (401, {}))
        with self.assertRaises(FidemError):
            lookup("shop.com", get=lambda d, k: (429, {}))
        with self.assertRaises(FidemError):
            lookup("shop.com", get=lambda d, k: (502, None))

    def test_check_key(self):
        check_key({}, get=lambda d, k: self.fail("no key, no call"))
        calls = []
        check_key({"api_key": "k"}, get=lambda d, k: calls.append(d) or (200, {"decision": "fictitious_demo"}))
        self.assertEqual(calls, ["tienda-demo.fidemcheck.com"])


class Summary(unittest.TestCase):
    def test_lines(self):
        self.assertIn("verified and signed", summary({"domain": "a.com", "decision": "verified", "identity_verified": True}))
        self.assertIn("not verified", summary({"domain": "a.com", "decision": "verified", "identity_verified": False}))
        self.assertIn("Never pay", summary({"domain": "a.com", "decision": "fictitious_demo"}))
        self.assertIn("not a sign of fraud", summary({"domain": "a.com", "decision": "not_verified"}))
        self.assertIn("phishing", summary({"domain": "a.com", "decision": "not_verified", "phishing_lists": {"code": "listed"}}))


if __name__ == "__main__":
    unittest.main()
