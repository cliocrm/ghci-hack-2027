"""Model choices and the local UI API. Offline only."""
import json
import os
import tempfile
import unittest
import urllib.error
import urllib.request

from cliosight import models, web
from cliosight.llm import DEFAULTS


class ModelChoices(unittest.TestCase):
    def setUp(self):
        self.env = {key: os.environ.get(key) for key in (
            "ADVERSARY_PROVIDER", "ADVERSARY_MODEL", "CRITIC_PROVIDER", "CRITIC_MODEL",
            "VERIFIER_PROVIDER", "VERIFIER_MODEL", "DISPUTE_PROVIDER", "DISPUTE_MODEL", "GEMINI_API_KEY"
        )}

    def tearDown(self):
        for key, value in self.env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def test_project_defaults_are_listed(self):
        listed = {
            "adversary": {(c["provider"], c["model"]) for c in models.ADVERSARY_CHOICES},
            "verifier": {(c["provider"], c["model"]) for c in models.VERIFIER_CHOICES},
        }
        listed["critic"] = {(c["provider"], c["model"]) for c in models.CRITIC_CHOICES}
        self.assertIn(DEFAULTS["adversary"], listed["adversary"])
        self.assertIn(DEFAULTS["critic"], listed["critic"])
        self.assertIn(DEFAULTS["verifier"], listed["verifier"])
        self.assertIn(("mock", "mock"), listed["adversary"])
        self.assertIn(("mock", "mock"), listed["verifier"])
        vendors = {role: DEFAULTS[role][0] for role in ("adversary", "critic", "verifier", "dispute")}
        self.assertEqual(len(set(vendors.values())), 4)

    def test_apply_sets_env_and_rejects_unknown_provider(self):
        applied = models.apply_config({
            "adversary": {"provider": "gemini", "model": "gemini-3.8-flash"},
            "verifier": {"provider": "anthropic", "model": "claude-haiku-5-5"},
        })
        self.assertEqual(applied["adversary"]["model"], "gemini-3.8-flash")
        self.assertEqual(os.environ["VERIFIER_MODEL"], "claude-haiku-5-5")
        with self.assertRaises(models.ConfigError):
            models.apply_selection("adversary", "cohere", "command-r")
        with self.assertRaises(models.ConfigError):
            models.apply_selection("verifier", "anthropic", "not a model")
        os.environ["DISPUTE_PROVIDER"] = "anthropic"
        self.assertEqual(models.apply_selection("dispute", "off", "off")["provider"], "off")
        self.assertNotIn("DISPUTE_PROVIDER", os.environ)

    def test_saved_config_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ui_config.json")
            models.save_config({
                "adversary": {"provider": "mock", "model": "mock"},
                "verifier": {"provider": "mock", "model": "mock"},
            }, path)
            os.environ["ADVERSARY_MODEL"] = "gemini-2.5-pro"
            models.load_saved_config(path)
            self.assertEqual(os.environ["ADVERSARY_PROVIDER"], "mock")
            self.assertEqual(os.environ["ADVERSARY_MODEL"], "mock")

    def test_public_config_hides_key_values(self):
        os.environ["GEMINI_API_KEY"] = "secret-value"
        payload = json.dumps(models.public_config())
        self.assertNotIn("secret-value", payload)
        self.assertTrue(models.public_config()["keys"]["GEMINI_API_KEY"])


class UiApi(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = {key: os.environ.get(key) for key in (
            "ADVERSARY_PROVIDER", "ADVERSARY_MODEL", "CRITIC_PROVIDER", "CRITIC_MODEL",
            "VERIFIER_PROVIDER", "VERIFIER_MODEL", "DISPUTE_PROVIDER", "DISPUTE_MODEL"
        )}
        web.APP = web.App()
        web.APP.config_path = os.path.join(self.tmp.name, "ui_config.json")
        web.APP.items = os.path.join(self.tmp.name, "items.json")
        web.APP.results = os.path.join(self.tmp.name, "results.json")
        web.APP.report = os.path.join(self.tmp.name, "report.md")
        web.APP.rules = os.path.join(self.tmp.name, "rules")
        os.makedirs(web.APP.rules)
        self.httpd = web.serve("127.0.0.1", 0, block=False, load_config=False)
        self.base = "http://127.0.0.1:%s" % self.httpd.server_address[1]

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.tmp.cleanup()
        web.APP = web.App()
        for key, value in self.env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def _json(self, method, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        request = urllib.request.Request(self.base + path, data=data, method=method)
        if data is not None:
            request.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read().decode())

    def test_page_offers_both_roles(self):
        with urllib.request.urlopen(self.base + "/") as response:
            html = response.read().decode()
        self.assertIn("Adversary", html)
        self.assertIn("Critic", html)
        self.assertIn("Verifier", html)
        self.assertIn("Dispute audit", html)
        self.assertIn("no target queue", html)
        self.assertIn("Use offline mocks", html)

    def test_config_and_unknown_job(self):
        status, body = self._json("POST", "/api/config", {
            "adversary": {"provider": "gemini", "model": "gemini-2.5-pro"},
            "critic": {"provider": "gemini", "model": "gemini-2.5-pro"},
            "verifier": {"provider": "mock", "model": "mock"},
            "dispute": {"provider": "off", "model": "off"},
        })
        self.assertEqual(status, 200)
        self.assertEqual(body["saved"]["verifier"]["provider"], "mock")
        self.assertEqual(body["saved"]["critic"]["model"], "gemini-2.5-pro")
        self.assertEqual(body["saved"]["dispute"]["provider"], "off")
        self.assertEqual(os.environ["ADVERSARY_MODEL"], "gemini-2.5-pro")
        self.assertNotIn("DISPUTE_PROVIDER", os.environ)
        meta_status, meta = self._json("GET", "/api/meta")
        self.assertEqual(meta_status, 200)
        self.assertEqual(meta["adversary"]["model"], "gemini-2.5-pro")
        request = urllib.request.Request(
            self.base + "/api/job",
            data=json.dumps({"action": "nope"}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request)
        self.assertEqual(caught.exception.code, 400)
