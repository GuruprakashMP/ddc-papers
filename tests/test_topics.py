"""Tests for the sub-topics of an area (topics.py) and the map data (site/generator.py)."""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from ddc.models import Paper  # noqa: E402
from ddc.site import generator  # noqa: E402
from ddc.topics import GENERAL_KIND, OTHER_REACTIONS, topic  # noqa: E402


def mk(i, title, cats, tp=""):
    return Paper(id=f"p{i}", title=title, authors=["A B"], journal="J", publisher="", published="2026-11-01",
                 year=2026, doi=f"10.1/{i}", url="", source="crossref", categories=cats, tags=[],
                 relevance_score=90, added="2026-11-02", topic=tp)


class TestTopics(unittest.TestCase):
    def test_title_decides_then_abstract(self):
        self.assertEqual(topic("Catalysis", "ML-guided electrocatalysts for CO2 reduction"),
                         "Electrocatalysis / CO2 conversion")
        self.assertEqual(topic("Catalysis", "Machine learning for catalysts",
                               "photocatalysis of dyes. Photocatalytic degradation of dyes."),
                         "Photocatalysis / Pollutant degradation")
        self.assertEqual(topic("Catalysis", "Machine learning for catalysts", "one photocatalyst"),
                         f"{GENERAL_KIND} / {OTHER_REACTIONS}")   # one mention is not enough
        self.assertEqual(topic("Catalysis", "PET depolymerization by enzymes"),
                         f"Biocatalysis and enzymes / {OTHER_REACTIONS}")
        self.assertEqual(topic("Materials", "GNNs for MOFs"), "")

    def test_map_files(self):
        papers = [mk(i, f"Paper {i}", ["Catalysis", "Deep Learning"], "Electrocatalysis / CO2 conversion")
                  for i in range(6)]
        papers += [mk(9, "Small group", ["Catalysis", "Deep Learning"], "Electrocatalysis / Oxidation"),
                   mk(10, "A MOF paper", ["Materials", "Graph Neural Networks", "Deep Learning"])]
        with tempfile.TemporaryDirectory() as d:
            generator._write_map(papers, pathlib.Path(d), "now")
            m = json.loads((pathlib.Path(d) / "map.json").read_text())
            self.assertEqual(m["total"], 8)
            cat = next(a for a in m["areas"] if a["n"] == "Catalysis")
            mat = next(a for a in m["areas"] if a["n"] == "Materials")
            self.assertEqual(mat["m"], [["Deep Learning", 1], ["Graph Neural Networks", 1]])
            tree = json.loads((pathlib.Path(d) / cat["f"]).read_text())["k"]
            self.assertEqual(tree[0][0], "Electrocatalysis")
            groups = {g[0]: len(g[1]) for g in tree[0][1]}
            self.assertEqual(groups, {"CO2 conversion": 6, OTHER_REACTIONS: 1})   # small groups merged
            self.assertEqual(tree[0][1][0][1][0][1], "https://doi.org/10.1/5")


if __name__ == "__main__":
    unittest.main()
