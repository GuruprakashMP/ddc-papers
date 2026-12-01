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
        self.assertEqual(topic("Materials", "GNNs for MOFs"), "Metal–organic frameworks and porous materials")
        self.assertEqual(topic("", "No area"), "")

    def test_drug_discovery_targets(self):
        self.assertEqual(topic("Drug Discovery", "QSAR of EGFR inhibitors"), "Bioactivity and QSAR / Kinases")
        self.assertEqual(topic("Drug Discovery", "Deep learning for hERG blockers"), "ADMET and toxicity")

    def test_map_files(self):
        papers = [mk(i, f"Paper {i}", ["Catalysis", "Deep Learning"], "Electrocatalysis / CO2 conversion")
                  for i in range(6)]
        papers[0].authors = papers[1].authors = ["Ada Lovelace", "A B"]
        papers += [mk(9, "Small group", ["Catalysis", "Deep Learning"], "Electrocatalysis / Oxidation"),
                   mk(10, "A MOF paper", ["Materials", "Graph Neural Networks", "Deep Learning"],
                      "Metal–organic frameworks and porous materials")]
        papers += [mk(20 + i, f"Big {i}", ["Materials", "Deep Learning"] + (["Classical ML"] if i % 2 else []),
                      "Alloys and metals") for i in range(41)]
        with tempfile.TemporaryDirectory() as d:
            generator._write_map(papers, pathlib.Path(d), "now")
            m = json.loads((pathlib.Path(d) / "map.json").read_text())
            self.assertEqual(m["total"], 49)
            area = {a["n"]: a for a in m["areas"]}
            cat = json.loads((pathlib.Path(d) / area["Catalysis"]["f"]).read_text())
            electro = cat["k"][0]
            self.assertEqual(electro["n"], "Electrocatalysis")
            groups = {g["n"]: g for g in electro["k"]}
            self.assertEqual(sorted(groups), ["CO2 conversion", OTHER_REACTIONS])   # small groups merged
            co2 = groups["CO2 conversion"]
            self.assertEqual(co2["c"], 6)
            self.assertEqual([cat["p"][i][1] for i in co2["i"]][:1], ["10.1/5"])   # newest first
            self.assertEqual([a[0] for a in co2["a"]], ["A B", "Ada Lovelace"])   # 6 and 2 papers
            mat = json.loads((pathlib.Path(d) / area["Materials"]["f"]).read_text())
            big = next(g for g in mat["k"] if g["n"] == "Alloys and metals")
            self.assertNotIn("i", big)                                         # split by method
            self.assertEqual({k["n"]: k["c"] for k in big["k"]}, {"Deep Learning": 41, "Classical ML": 20})


if __name__ == "__main__":
    unittest.main()
