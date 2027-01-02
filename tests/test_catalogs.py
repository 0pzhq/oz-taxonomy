"""Release-level invariants and negative probes for catalog manufacturing."""
import copy
import csv
import gzip
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from manufacture_catalogs import manufacture, strict_json, selectable, deterministic_gzip
from validate_catalogs import inspect_cards, inspect_geography, inspect_publication, resource, parse
from catalog_exclusions import excluded_ids


class CatalogReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.config = strict_json((ROOT / "catalogs/release.json").read_bytes())
        external = os.environ.get("OZ_CATALOG_TEST_RELEASE")
        cls.release = Path(external) if external else Path(cls.temp.name) / "release"
        if not external:
            manufacture(ROOT, cls.release, cls.config)
        candidate = os.environ.get("OZ_CATALOG_TEST_CANDIDATE")
        cls.candidate = Path(candidate) if candidate else Path(cls.temp.name) / "candidate"
        if not candidate:
            manufacture(ROOT, cls.candidate, cls.config, include_candidates=True)
        cls.registry = parse((cls.release / "public/catalogs/catalogs.json").read_bytes())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def isolated(self):
        root = Path(tempfile.mkdtemp(dir=self.temp.name))
        shutil.copytree(self.release / "public", root / "public")
        shutil.copyfile(self.release / "PUBLICATION.json", root / "PUBLICATION.json")
        return root

    def test_navigation_visuals(self):
        import base64
        decisions = parse((ROOT / "catalogs/navigation-visuals.json").read_bytes())
        self.assertEqual(len(decisions), 425)
        with (ROOT / "catalogs/programs/TAXONOMY-2026/additions.en.tsv").open(encoding="utf8") as stream:
            added = {row["id"] for row in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)}
        detail = parse((ROOT / "catalogs/cards/detail-v1/index.json").read_bytes())
        symbols = {key: symbol for key, symbol, _, _ in detail["entries"] if key in added}
        new = parse((ROOT / "catalogs/programs/TAXONOMY-2027-R1/additions.json").read_bytes())
        self.assertEqual(len(new), 4803)
        people = parse((ROOT / "catalogs/programs/TAXONOMY-2027-R3/additions.json").read_bytes())
        self.assertEqual(len(people), 270)
        self.assertEqual(sum(r["adult"] == "1" for r in people), 30)
        new = new + people
        self.assertEqual(len(detail["aliases"]), len(new))
        self.assertEqual({key: symbol for key, symbol, _ in detail["aliases"]},
                         {r["id"]: r["symbol"] for r in new})
        slots = {row[0] for row in detail["entries"]}
        self.assertTrue(all(slot in slots for _, _, slot in detail["aliases"]))
        self.assertTrue(added.isdisjoint(r["id"] for r in new))
        added.update(r["id"] for r in new)
        symbols.update({key: symbol for key, symbol, _ in detail["aliases"]})
        self.assertEqual(symbols.keys(), added)
        self.assertTrue(all(symbols.values()))
        images = {key: "data:image/webp;base64," + base64.b64encode(
            (ROOT / choice["avatar"][1:]).read_bytes()).decode("ascii")
            for key, choice in decisions.items() if "avatar" in choice}
        self.assertEqual(len(set(images.values())), 17)
        public = self.release / "public"
        for entry in self.registry["catalogs"]:
            if entry["scope"] != "global":
                continue
            manifest = parse(resource(public, entry["manifest"]["path"]).read_bytes())
            reference = None
            for desc in manifest["locales"].values():
                path = desc["representations"]["gzip"]["path"]
                payload = parse(gzip.decompress(resource(public, path).read_bytes()))
                areas = payload["l1"]
                self.assertEqual({area["id"] for area in areas}, set(images))
                groups = [g for a in areas for g in a["groups"]]
                branches = [b for g in groups for b in g["branches"]]
                current = []
                for node in areas + groups + branches:
                    key = node["id"]
                    self.assertEqual(node["symbol"], decisions[key]["symbol"])
                    self.assertEqual(node.get("avatar"), images.get(key))
                    current.append(key)
                self.assertEqual(len(current), len(set(current)))
                if reference is None:
                    reference = current
                self.assertEqual(reference, current)
                self.assertFalse(any("avatar" in row for row in payload["items"]))
                expected = {row["id"]: symbols[row["id"]] for row in payload["items"] if row["id"] in added}
                actual = {row["id"]: row["symbol"] for row in payload["items"] if "symbol" in row}
                self.assertEqual(actual, expected)

    def test_independent_full_acceptance(self):
        report = inspect_publication(self.release, ROOT)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["publicationKind"], "production")
        self.assertEqual(report["localizedPayloads"], 36)
        self.assertEqual(report["l0CardPairs"], 17)
        self.assertEqual(report["artworkPairs"], 425)
        self.assertEqual(report["publishedCardIds"], 423)
        self.assertEqual(report["geographicAvatars"], 212)
        self.assertEqual(report["geographicRecords"], 1286)
        self.assertEqual(report["expandableBranches"], 525)
        self.assertEqual(report["partition"], {"master": 11477, "mainstream": 10685,
                                              "anything": 792, "disjoint": True, "complete": True})
        self.assertNotIn("KOREA", report["catalogs"])
        self.assertFalse((self.release / "public/catalogs/countries/kr").exists())

    def test_shared_cards_reject_swapped_photographs(self):
        public = self.isolated() / "public"
        cards = inspect_cards(public, ROOT)
        self.assertEqual(cards, inspect_cards(self.candidate / "public", ROOT))
        for version in (1, 2):
            with self.subTest(version=version):
                index = parse((public / f"catalogs/cards/v{version}/index.json").read_bytes())
                first, second = list(index["cards"].values())[:2]
                image = public / first["background"][1:]
                original = image.read_bytes()
                image.write_bytes((public / second["background"][1:]).read_bytes())
                with self.assertRaisesRegex(ValueError, "Card artwork differs"):
                    inspect_cards(public, ROOT)
                image.write_bytes(original)

    def test_shared_cards_preserve_exclusions(self):
        public = self.isolated() / "public"
        path = "catalogs/cards/v2/index.json"
        original = (ROOT / path).read_bytes()
        source = parse(original)["cards"]
        published = parse((public / path).read_bytes())["cards"]
        self.assertEqual(len(source), 408)
        self.assertEqual(len(published), 406)
        self.assertEqual(published.keys(), source.keys() - excluded_ids(ROOT))
        self.assertEqual(len(list((public / "assets/oz-cards/v2").glob("*.webp"))), 816)
        (public / path).write_bytes(original)
        with self.assertRaisesRegex(ValueError, "Card index differs"):
            inspect_cards(public, ROOT)

    def test_geographic_reuse_preserves_context(self):
        path = "catalogs/cards/geo-v1/index.json"
        raw = (self.release / "public" / path).read_bytes()
        self.assertEqual(raw, (self.candidate / "public" / path).read_bytes())
        topics = parse(raw)["topics"]
        japan = {"50010201004000000": "b186", "90040302003000000": "b115", "50040103002003000": "b344",
                 "50051003001002000": "b038", "90010504001002003": "b118"}
        for key, parent in japan.items():
            self.assertEqual(topics["oz:od:" + key], {"avatar": "/assets/oz-cards/geo-v1/g085.webp",
                                                      "background": f"/assets/oz-cards/v2/{parent}.webp"})
        self.assertEqual(topics["oz:od:90040302000000000"]["avatar"],  # East Asia and Eastern Asia
                         topics["oz:od:20050404003009000"]["avatar"])
        self.assertNotEqual(topics["oz:od:90040101005000000"]["avatar"],  # The two Congos
                            topics["oz:od:90040101006000000"]["avatar"])
        self.assertIn("oz:od:90040501010000000", topics)  # Georgia, country
        self.assertNotIn("oz:od:90040205012000000", topics)  # Georgia, US state
        self.assertNotIn("oz:od:90040203000000000", topics)  # Generic Islands group

    def test_geographic_background_swap_rejected(self):
        public = self.isolated() / "public"
        path = public / "catalogs/cards/geo-v1/index.json"
        data = parse(path.read_bytes())
        data["topics"]["oz:od:90040302003000000"]["background"] = "/assets/oz-cards/v2/b344.webp"
        path.write_text(json.dumps(data))
        index = parse((ROOT / "master-index.json").read_bytes())
        source = index["locales"]["en"]["url"].split("/main/")[1]
        with self.assertRaisesRegex(ValueError, "Geographic card association"):
            inspect_geography(public, ROOT, parse((ROOT / source).read_bytes()), inspect_cards(public, ROOT))

    def test_candidate_needs_explicit_review_validation(self):
        with self.assertRaisesRegex(ValueError, "Review-candidate publication requires"):
            inspect_publication(self.candidate, ROOT)
        report = inspect_publication(self.candidate, ROOT, allow_candidates=True)
        self.assertEqual(report["publicationKind"], "review-candidate")
        regional = [parse(p.read_bytes()) for p in (ROOT / "catalogs/sources").glob("*.json")]
        self.assertEqual(len(regional), 12)
        self.assertEqual(report["localizedPayloads"], 36 + sum(len(s["languages"]) for s in regional))
        for source in regional:
            self.assertEqual(report["catalogs"][source["name"]["en"]]["selectableCount"], len(source["items"]))

    def test_production_and_candidate_directories_cannot_be_mixed(self):
        with self.assertRaisesRegex(ValueError, "separate output directories"):
            manufacture(ROOT, self.candidate, self.config)
        with self.assertRaisesRegex(ValueError, "separate output directories"):
            manufacture(ROOT, self.release, self.config, include_candidates=True)

    def test_candidate_cannot_be_relabelled_as_production(self):
        target = Path(tempfile.mkdtemp(dir=self.temp.name))
        shutil.copytree(self.candidate / "public", target / "public")
        publication = parse((self.candidate / "PUBLICATION.json").read_bytes())
        publication["publicationKind"] = "production"
        (target / "PUBLICATION.json").write_text(json.dumps(publication))
        with self.assertRaisesRegex(ValueError, "Regional candidate has not completed"):
            inspect_publication(target, ROOT)

    def test_reproducible_publication_and_full_json(self):
        second = Path(self.temp.name) / "second"
        manufacture(ROOT, second, self.config)
        for subdir in ("public", "full"):
            expected = {f.relative_to(self.release / subdir): f.read_bytes()
                        for f in (self.release / subdir).rglob("*") if f.is_file()}
            actual = {f.relative_to(second / subdir): f.read_bytes()
                      for f in (second / subdir).rglob("*") if f.is_file()}
            self.assertEqual(actual, expected)
        self.assertEqual((second / "PUBLICATION.json").read_bytes(), (self.release / "PUBLICATION.json").read_bytes())

    def test_corrupt_payload_rejected(self):
        target = self.isolated()
        path = next((target / "public/catalogs/global/mainstream/objects").glob("en.*.gz"))
        raw = path.read_bytes()
        path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
        with self.assertRaisesRegex(ValueError, "Transfer integrity"):
            inspect_publication(target, ROOT)

    def test_changed_manifest_rejected(self):
        target = self.isolated()
        pointer = self.registry["catalogs"][0]["manifest"]["path"]
        path = resource(target / "public", pointer)
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "Manifest integrity"):
            inspect_publication(target, ROOT)

    def test_registry_descriptions_match_source_even_with_valid_payloads(self):
        for kind, locale in (("mainstream", "ja"), ("anything", "ko")):
            with self.subTest(kind=kind, locale=locale):
                target = self.isolated()
                registry = copy.deepcopy(self.registry)
                entry = next(row for row in registry["catalogs"] if row["type"] == kind)
                if kind == "mainstream":
                    entry["localized"].pop(locale)
                else:
                    entry["localized"][locale]["description"] = entry["localized"]["en"]["description"]
                (target / "public/catalogs/catalogs.json").write_text(json.dumps(registry))
                with self.assertRaisesRegex(ValueError, "Global registry translations"):
                    inspect_publication(target, ROOT)

    def test_duplicate_catalog_rejected(self):
        target = self.isolated()
        registry = copy.deepcopy(self.registry)
        registry["catalogs"].append(copy.deepcopy(registry["catalogs"][0]))
        (target / "public/catalogs/catalogs.json").write_text(json.dumps(registry))
        with self.assertRaisesRegex(ValueError, "Duplicate catalog"):
            inspect_publication(target, ROOT)

    def test_foreign_and_traversal_paths_rejected(self):
        for value in ("https://other.example/catalogs/a.json", "/catalogs/../secrets", "/app/catalog/a.json",
                      "/catalogs/%2e%2e/secrets", "/catalogs/a?secret=1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                resource(self.release / "public", value)

    def test_duplicate_json_key_rejected(self):
        for reader in (parse, strict_json):
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                reader(b'{"schemaVersion":1,"schemaVersion":2}')

    def test_nonselectable_ancestors_and_retirement(self):
        self.assertFalse(selectable({"disposition": "STRUCTURE"}))
        self.assertFalse(selectable({"disposition": "CONTEXT"}))
        self.assertFalse(selectable({"disposition": "BROWSE", "retiredEditorial": True}))
        self.assertTrue(selectable({"disposition": "REFERENCE"}))
        self.assertTrue(selectable({"disposition": "SPECIALIST_REFERENCE"}))
        entry = next(e for e in self.registry["catalogs"] if e["type"] == "anything")
        manifest = parse(resource(self.release / "public", entry["manifest"]["path"]).read_bytes())
        path = manifest["locales"]["en"]["representations"]["gzip"]["path"]
        payload = parse(gzip.decompress(resource(self.release / "public", path).read_bytes()))
        self.assertEqual(len(payload["items"]), 912)
        self.assertEqual(len(payload["selectableTopicIds"]), 792)
        self.assertNotIn("oz:root", payload["selectableTopicIds"])

    def test_gzip_has_no_time_or_filename(self):
        first, second = deterministic_gzip(b"catalog"), deterministic_gzip(b"catalog")
        self.assertEqual(first, second)
        self.assertEqual(first[3], 0)
        self.assertEqual(first[4:8], b"\0\0\0\0")

    def test_restricted_channels_have_only_mainstream(self):
        for channel in ("chrome-store", "google-play", "extension", "agent"):
            for action in ("advertise", "acquire", "activate"):
                allowed = [e["type"] for e in self.registry["catalogs"] if channel in e["eligibility"][action]]
                self.assertEqual(allowed, ["mainstream"])

    def test_korea_governed_reuse_and_native_review_truth(self):
        source = parse((ROOT / "catalogs/sources/korea.v1.json").read_bytes())
        ledger = parse((ROOT / "catalogs/governance/canonical-additions.json").read_bytes())
        baseline = parse((ROOT / "catalogs/programs/OZ-CATALOG-003/baseline/korea.v1.json").read_bytes())
        current = {r["id"]: r for r in source["items"]}
        self.assertEqual(len(baseline["items"]), 24)
        for row in baseline["items"]:
            self.assertIn(row["id"], current)
            for field in ("canonicalStatus", "type", "canonicalDefinition", "roleHints", "eligibility"):
                self.assertEqual(row[field], current[row["id"]][field])
            for locale, text in row["localized"].items():
                self.assertEqual(text["name"], current[row["id"]]["localized"][locale]["name"])
                self.assertEqual(text["description"], current[row["id"]]["localized"][locale]["description"])
                for field in ("aliases", "searchKeywords"):
                    self.assertLessEqual(set(text.get(field, [])),
                                         set(current[row["id"]]["localized"][locale].get(field, [])),
                                         f"Korea baseline {field} lost for {row['id']} ({locale})")
        self.assertLessEqual({i["id"] for i in source["items"] if i["canonicalStatus"] == "NEW_REGIONAL_CANONICAL"},
                             {i["id"] for i in ledger["concepts"]})
        self.assertEqual(source["review"]["nativeHumanReview"], "NOT_PERFORMED")
        self.assertEqual(source["languages"], ["en", "ko"])
        self.assertFalse(any(s["copiedSourceText"] or s["copiedMedia"] for s in source["sources"]))

    def test_independent_country_versions_and_preserved_global_release(self):
        registry = parse((self.candidate / "public/catalogs/catalogs.json").read_bytes())
        sources = {parse(p.read_bytes())["catalogId"]: parse(p.read_bytes())
                   for p in (ROOT / "catalogs/sources").glob("*.json")}
        releases = set()
        for entry in registry["catalogs"]:
            manifest = parse(resource(self.candidate / "public", entry["manifest"]["path"]).read_bytes())
            if entry["type"] == "regional":
                source = sources[entry["id"]]
                self.assertEqual(entry["release"], source["release"])
                self.assertEqual(manifest["source"]["taxonomyRevision"], source["masterBaseline"]["commit"])
                self.assertEqual(manifest["publishedAt"], source["publishedAt"])
                self.assertEqual(set(entry["localized"]), set(source["languages"]))
                releases.add(entry["release"])
            else:
                self.assertEqual(entry["release"], self.config["globalRelease"])
                self.assertEqual(manifest["source"]["taxonomyRevision"], self.config["globalSourceRevision"])
                self.assertEqual(entry, next(e for e in self.registry["catalogs"] if e["id"] == entry["id"]))
                self.assertEqual(manifest["publishedAt"], self.config["globalPublishedAt"])
        self.assertEqual(len(releases), 12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
