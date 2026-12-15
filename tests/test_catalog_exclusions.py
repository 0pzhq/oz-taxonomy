import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from catalog_exclusions import apply_exclusions, excluded_ids

class CatalogExclusionTests(unittest.TestCase):
    def test_excluded_ancestry_and_references_are_removed(self):
        data = {"items": [
            {"id": "root", "sourceParent": None},
            {"id": "excluded", "sourceParent": "root"},
            {"id": "descendant", "sourceParent": "excluded"},
            {"id": "keep", "sourceParent": "root", "relatedSourceIds": ["excluded", "descendant"]},
        ], "selectableTopicIds": ["descendant", "excluded", "keep"], "l1": [
            {"groups": [{"items": [1, 2, 3], "leaves": [2, 3], "branches": [
                {"id": "excluded", "topic": 1, "items": [2]},
                {"id": "kept-branch", "topic": 3, "items": [3]},
            ]}]}
        ]}
        result = apply_exclusions(data, {"excluded"})
        self.assertEqual([r["id"] for r in result["items"]], ["root", "keep"])
        self.assertEqual(result["items"][1]["relatedSourceIds"], [])
        self.assertEqual(result["selectableTopicIds"], ["keep"])
        self.assertEqual(result["l1"][0]["groups"][0]["branches"], [
            {"id": "kept-branch", "topic": 1, "items": [1]}
        ])
        self.assertEqual(len(data["items"]), 4)
    def test_ledger(self):
        self.assertEqual(len(excluded_ids(Path(__file__).resolve().parents[1])), 18)

if __name__ == "__main__":
    unittest.main()
