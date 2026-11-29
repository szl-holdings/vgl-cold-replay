"""Offline contract tests for public evidence completeness and identity."""
import hashlib
import json
import os
import unittest
from unittest.mock import patch

from vgl_cold_replay import battery_determinism as battery
from vgl_cold_replay import fixture_verify as fixture
from vgl_cold_replay import inventory_freeze as inventory


class EvidenceCompletenessTests(unittest.TestCase):
    def test_empty_fixture_manifest_cannot_pass(self):
        with patch.object(fixture, "fetch_json", return_value={"files": {}}), \
                patch.object(fixture, "fetch_or_none") as fetch:
            self.assertEqual(fixture.run()["verdict"], "NOT_RUN")
            fetch.assert_not_called()

    def test_package_identity_covers_file_membership_and_hashes(self):
        files = {"fixture.txt": hashlib.sha256(b"example").hexdigest()}
        digest = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
        manifest = {"files": files, "package_sha256": digest}
        with patch.object(fixture, "fetch_json", return_value=manifest), \
                patch.object(fixture, "PACKAGE_SHA256", digest), \
                patch.object(fixture, "fetch_or_none", return_value=b"example") as fetch:
            self.assertEqual(fixture.run()["verdict"], "PASS")
            files["another.txt"] = files["fixture.txt"]
            self.assertEqual(fixture.run()["verdict"], "FAIL")
            self.assertEqual(fetch.call_count, 1)

    def test_battery_requires_measurements_in_both_receipts(self):
        valid = {"battery_admissible": False, "criteria_v2": {
            key: {"rule": key, "pass": False, **dict.fromkeys(fields, 0)}
            for key, fields in battery.EXPECTED_MEASUREMENTS.items()
        }}
        with patch.object(battery, "fetch_json", side_effect=[{}, {}, valid, {}, valid, valid]):
            self.assertEqual(battery.run()["verdict"], "NOT_RUN")
            self.assertEqual(battery.run()["verdict"], "NOT_RUN")
            self.assertEqual(battery.run()["verdict"], "PASS")

    def test_absent_and_null_or_false_and_zero_are_distinct(self):
        for left, right in [({}, {"x": None}), ({"x": False}, {"x": 0})]:
            with self.subTest(left=left, right=right):
                self.assertEqual([d[0] for d in battery._diff(left, right)], ["x"])

    def test_inventory_uses_all_pages_and_only_public_names(self):
        next_url = "https://api.github.com/organizations/273360816/repos?page=2"
        gh_pages = [
            ([{"name": "first", "private": False}], next_url),
            ([{"name": "second", "private": False}], None),
        ]
        with patch.object(inventory, "_page", side_effect=gh_pages+[([], None)]*3) as page:
            receipt = inventory.run()
            self.assertEqual(receipt["verdict"], "MEASURED")
            self.assertEqual(receipt["github_org_szl-holdings_public"]["names"], ["first", "second"])
            self.assertEqual(page.call_args_list[1].args, (next_url,))

    def test_private_unmarked_and_duplicate_names_fail_closed(self):
        for entries in [[{"name":"x","private":True}], [{"name":"x"}],
                        [{"name":"x","private":False}]*2]:
            with self.subTest(entries=entries), patch.object(inventory, "_page",
                    side_effect=[(entries,None)]+[([],None)]*3):
                result = inventory.run()
                self.assertEqual(result["verdict"], "PARTIAL")
                self.assertNotIn("names", result["github_org_szl-holdings_public"])

    def test_unavailable_later_page_discards_partial_count(self):
        with patch.object(inventory, "_page", side_effect=[
                ([{"name":"first","private":False}], "https://api.github.com/page2"),
                OSError("do not echo"), ([],None), ([],None), ([],None)]):
            result = inventory.run()
            self.assertEqual(result["verdict"], "PARTIAL")
            self.assertNotIn("public_repos_seen", result["github_org_szl-holdings_public"])
            self.assertNotIn("do not echo", json.dumps(result))

    def test_all_sources_unavailable_is_not_run(self):
        with patch.object(inventory, "_page", side_effect=OSError("offline")):
            self.assertEqual(inventory.run()["verdict"], "NOT_RUN")

    def test_pagination_rejects_cross_origin_and_cycles(self):
        start = "https://api.github.com/first"
        for following in [start, "https://example.org/other"]:
            with self.subTest(following=following), patch.object(inventory, "_page",
                    return_value=([], following)) as page:
                result = inventory._listing(start, "name", "names", "count")
                self.assertEqual(result["verdict"], "NOT_RUN")
                page.assert_called_once()

    def test_legacy_environment_token_is_ignored(self):
        from io import BytesIO
        response = BytesIO(b"[]")
        response.headers = {}
        with patch.dict(os.environ, {"VGL_GITHUB_TOKEN":"synthetic"}), \
                patch.object(inventory, "urlopen", return_value=response) as opened:
            self.assertEqual(inventory._page("https://api.github.com/first"), ([], None))
            request = opened.call_args.args[0]
            self.assertFalse(request.has_header("Authorization"))
