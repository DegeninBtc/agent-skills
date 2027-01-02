import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import omniviral_cli as radar

POST = "https://www.reddit.com/r/example/comments/abc/"
REDDIT = "/free/reddit/search"
ZERO = {"value": 0, "currency": "USD"}


def mock_monid(*args):
    if args == ("whoami",):
        return {"active": True}
    action, flag, provider, e, path, *_ = args
    if (provider, path) not in radar.ZERO_COST_ALLOWLIST:
        raise AssertionError("Unexpected endpoint")
    if action == "inspect":
        return {"provider": provider, "endpoint": path, "price": {"type": "PER_CALL", "amount": ZERO}}
    if path == REDDIT:
        result = {"posts": [{"title": "Question", "url": POST, "subreddit": "example"}]}
    elif path.endswith("/search"):
        result = {"videos": [{"url": f"https://www.{path.split('/')[2]}.com/video/test", "title": "Test"}]}
    else:
        result = {"segments": [{"text": "Opening"}]}
    return {"status": "COMPLETED", "runId": "sample", "cost": ZERO, "providerResponse": {"data": result, "httpStatus": 200}}


class Radar(unittest.TestCase):
    def test_only_free(self):
        self.assertEqual(17, len(radar.ZERO_COST_ALLOWLIST))
        for provider, path in [("anyapi", "/twitter.search"), ("sft", "/free/x/search"),
                               ("sft", "/free/reddit/search?pro=1"), ("other", REDDIT)]:
            with self.assertRaises(PermissionError):
                radar.assert_zero_cost_endpoint(provider, path)
        with patch.object(radar, "_run_monid_cli") as stub, self.assertRaises(PermissionError):
            radar.call_free_endpoint("/free/x/search", {}, [])
        stub.assert_not_called()

    def test_closed_on_price(self):
        for changes in [{"amount": 0.000001}, {"type": "TIERED"}, {"flatFee": 0.01},
                        {"amount": None}, {"amount": True}, {"variants": [1]}, {"amount": "NaN"}]:
            quote = mock_monid("inspect", "-p", "sft", "-e", REDDIT)
            quote["price"].update(changes)
            with patch.object(radar, "_run_monid_cli", return_value=quote) as stub, self.assertRaises(radar.StopSweep):
                radar.call_free_endpoint(REDDIT, {}, [])
            self.assertEqual(stub.call_count, 1)
            self.assertEqual(stub.call_args.args[0], "inspect")

    def test_reject_unknown_receipt(self):
        for cost in (None, {"value": 0.1}, False):
            run = mock_monid("run", "-p", "sft", "-e", REDDIT)
            run["cost"] = cost
            with patch.object(radar, "_run_monid_cli", side_effect=[mock_monid("inspect", "-p", "sft", "-e", REDDIT), run]), self.assertRaises(radar.StopSweep):
                radar.call_free_endpoint(REDDIT, {}, [])

    def test_no_false_positives(self):
        with patch.object(radar, "_run_monid_cli", side_effect=radar.StopSweep("AUTH_FAILED")) as stub, self.assertRaises(radar.StopSweep):
            radar.run_live_sweep("x", "viral")
        stub.assert_called_once_with("whoami")
        with patch.object(radar, "call_free_endpoint", return_value={}), patch.object(radar, "_run_monid_cli", return_value={}), self.assertRaises(radar.StopSweep):
            radar.run_live_sweep("x", "viral")

    def test_mock_modes(self):
        for mode in radar.MODES:
            with patch.object(radar, "_run_monid_cli", side_effect=mock_monid) as stub:
                data = radar.run_live_sweep("x", mode)
            count = data["billing_audit"]["total_calls"]
            self.assertEqual(1 + 2 * count, len(stub.call_args_list))
            self.assertEqual(1, len(data["pain_points"]))
            self.assertEqual(0 if mode == "hunt" else 2, len(data["viral_hooks"]))
            self.assertNotIn("drafts", data)
            for video in data["viral_hooks"]:
                self.assertEqual("Opening", video["opening_transcript"])

    def test_sample_is_offline(self):
        obj = radar.read_bundle(radar.ROOT / "examples/claude-code.json")
        html = radar.render_editorial_html(obj)
        self.assertIn("仓库离线样例", html)
        self.assertEqual(obj["billing_audit"]["total_calls"], 0)
        self.assertNotIn("余额", html)
        self.assertNotIn("drafts", obj)

    def test_safety(self):
        for url in ("javascript:alert(1)", "https://www.reddit.com.attacker.test/", "https://a@reddit.com", "http://reddit.com"):
            self.assertFalse(radar.real_url(url, "Reddit"))
        doc = radar.render_editorial_html({"topic": "<img onerror=x>", "pain_points": [{"url": "javascript:test"}]})
        self.assertNotIn("javascript:test", doc)
        self.assertNotIn("<img onerror", doc)

    def test_public_cannot_claim_monid(self):
        obj = {"topic": "x", "mode": "viral", "source_kind": "monid", "billing_audit": {"total_calls": 5},
               "pain_points": [{"url": POST, "title": "source"}], "drafts": {"x_post": "wrong"}}
        with TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            path.write_text(json.dumps(obj))
            data = radar.read_bundle(path, "public")
            self.assertEqual(data["billing_audit"]["total_calls"], 0)
            self.assertNotIn("drafts", data)
            obj["story"] = {"draft": "test", "sources": ["https://reddit.com/other"]}
            path.write_text(json.dumps(obj))
            with self.assertRaises(ValueError):
                radar.read_bundle(path, "public")
