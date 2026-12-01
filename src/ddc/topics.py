"""Sub-topics of a chemistry area, for the map page: "<kind> / <reaction>" from the title and
abstract.

Only Catalysis has sub-topics so far (a trial of the map). A paper's kind of catalysis is the
first kind its title names, in the order below; when the title names none, the kind its
abstract names most often, at least twice (ties go to the earlier kind). The reaction is found
the same way.
A paper that names no kind is "General and catalyst discovery"; no reaction, "Other reactions".
"""

from __future__ import annotations

import re
from typing import List, Tuple

_I = re.I
_A = 0          # case-sensitive (acronyms: "HER" is not "her")

MIN_MENTIONS = 2
GENERAL_KIND = "General and catalyst discovery"
OTHER_REACTIONS = "Other reactions"

CATALYSIS_KINDS: List[Tuple[str, List[Tuple[str, int]]]] = [
    ("Electrocatalysis", [
        (r"electro-?catal|electrochemical (?:co2|carbon dioxide|nitrogen|nitrate|oxygen|hydrogen|"
         r"reduction|oxidation|synthesis|conversion|ammonia)|electro-?reduc|electro-?oxidation|"
         r"water (?:electrolysis|splitting)|hydrogen evolution|oxygen evolution|oxygen reduction|"
         r"fuel cell|electrolyz|overpotential", _I),
        (r"\b(?:HER|OER|ORR|CO2RR|NRR|NO3RR)\b", _A)]),
    ("Photocatalysis", [
        (r"photo-?catal|photoredox|photo-?electro|solar[- ](?:fuel|driven|hydrogen)|"
         r"visible[- ]light|light[- ]driven|photo-?induced", _I)]),
    ("Biocatalysis and enzymes", [
        (r"enzym|biocatal|directed evolution|protein engineering|lipase|cytochrome|"
         r"metalloenzyme|ketoreductase|transaminase|nitrogenase|hydrogenase", _I),
        (r"\bP450\b", _A)]),
    ("Homogeneous and organometallic catalysis", [
        (r"homogeneous catal|organometallic|transition[- ]metal complex|metal complex|"
         r"ligand (?:design|effect|screen|space|librar|descriptor|parameter)|phosphine|"
         r"asymmetric|enantioselect|enantiomeric|cross-coupling|suzuki|buchwald|negishi|"
         r"c[–-]h (?:activation|functionali)|hydroformylation|metathesis|organocatal|"
         r"(?:palladium|nickel|copper|rhodium|iridium|ruthenium|cobalt|iron|gold)-catalyz|"
         r"\b(?:pd|ni|cu|rh|ir|ru|co|fe)-catalyz|chiral catalyst", _I)]),
    ("Heterogeneous catalysis", [
        (r"heterogeneous|single[- ]atom|nanoparticle|nanocluster|alloy|metal oxide|"
         r"oxide catalyst|supported (?:metal|catalyst)|zeolite|metal[- ]organic framework|"
         r"adsorption energ|binding energ|d-band|microkinetic|surface reaction|catalyst surface|"
         r"facet|bimetallic|high-entropy|fischer[- ]tropsch|reforming|thermo-?catal|"
         r"transition[- ]metal surface|metal surface", _I),
        (r"\b(?:MOFs?|SACs?)\b", _A)]),
]

CATALYSIS_REACTIONS: List[Tuple[str, List[Tuple[str, int]]]] = [
    ("CO2 conversion", [(r"carbon dioxide|co2rr|co₂", _I), (r"\bCO2\b|\bCO 2\b", _A)]),
    ("Hydrogen evolution and water splitting", [
        (r"hydrogen evolution|water splitting|water electrolysis|h2 (?:evolution|production)|"
         r"hydrogen production", _I), (r"\bHER\b", _A)]),
    ("Oxygen evolution and reduction", [
        (r"oxygen evolution|oxygen reduction", _I), (r"\b(?:OER|ORR)\b", _A)]),
    ("Nitrogen and ammonia", [
        (r"ammonia|nitrogen (?:reduction|fixation)|nitrate|n2 (?:reduction|fixation)", _I),
        (r"\b(?:NH3|NRR|NO3RR)\b", _A)]),
    ("Methane and light alkanes", [
        (r"methane|ethane|propane|alkane|reforming|oxidative dehydrogenation|"
         r"(?:propane|ethane|alkane) dehydrogenation|dehydrogenation of (?:propane|ethane)", _I),
        (r"\bCH4\b|\bODH\w*\b", _A)]),
    ("Biomass, syngas and fuels", [
        (r"biomass|lignin|cellulose|glycerol|biodiesel|bio-oil|fischer[- ]tropsch|syngas|"
         r"methanol|ethanol|hydrodeoxygenation", _I)]),
    ("Pollutant degradation", [
        (r"degradation of|pollutant|antibiotic|\bdyes?\b|wastewater|tetracycline|"
         r"organic contaminant|advanced oxidation", _I)]),
    ("C–C and C–N coupling", [
        (r"cross-coupling|coupling reaction|suzuki|buchwald|amination|arylation|"
         r"c[–-]n coupling|c[–-]c (?:bond|coupling)", _I)]),
    ("Asymmetric catalysis", [(r"asymmetric|enantioselect|enantiomeric|chiral", _I)]),
    ("Hydrogenation", [(r"hydrogenation", _I)]),
    ("Oxidation", [(r"oxidation|epoxidation|oxidative", _I)]),
    ("Polymerization", [(r"(?<!de)polymeriz", _I)]),
]


def _compile(groups):
    return [(name, [re.compile(p, f) for p, f in rules]) for name, rules in groups]


_KINDS = _compile(CATALYSIS_KINDS)
_REACTIONS = _compile(CATALYSIS_REACTIONS)


def _pick(groups, title: str, abstract: str, default: str) -> str:
    for name, res in groups:            # the title decides first, in the order of the list
        if any(r.search(title) for r in res):
            return name
    best, best_n = default, MIN_MENTIONS - 1
    for name, res in groups:            # then the abstract: the group it names most often,
        n = sum(len(r.findall(abstract)) for r in res)   # at least MIN_MENTIONS times
        if n > best_n:
            best, best_n = name, n
    return best


def topic(area: str, title: str, abstract: str = "") -> str:
    """'<kind> / <reaction>' for a Catalysis paper, '' for other areas (not mapped yet)."""
    if area != "Catalysis":
        return ""
    title, abstract = title or "", abstract or ""
    kind = _pick(_KINDS, title, abstract, GENERAL_KIND)
    reaction = _pick(_REACTIONS, title, abstract, OTHER_REACTIONS)
    return f"{kind} / {reaction}"
