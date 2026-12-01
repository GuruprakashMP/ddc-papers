"""Topics of a chemistry area, for the map page, from a paper's title and abstract.

A paper's topic is the first topic of its area that its title names, in the order listed
below; when the title names none, the topic its abstract names most often, at least twice
(ties go to the earlier topic); otherwise the area's general topic. Catalysis has two levels,
"<kind> / <reaction>", each found that way ("General and catalyst discovery", "Other
reactions" when none is named). Keyword rules can misplace a paper into a neighbouring topic;
the map page says so.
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


GENERAL = "General and other"

# The other areas: topics in the order the title is checked (the more specific first).
AREA_TOPICS = {
    "Synthesis & Reactions": [
        ("Retrosynthesis and synthesis planning", [(r"retro-?synth|synthesis planning|synthetic (?:route|planning|pathway)|"
                                                    r"route (?:design|planning|prediction)|synthesi[sz]ability|synthetic accessibility", _I)]),
        ("Automated and flow synthesis", [(r"automated synthesis|flow chemistry|continuous[- ]flow|robotic|self-driving|"
                                           r"autonomous (?:lab|synthesis|platform|robot|chemist)|high-throughput experiment", _I),
                                          (r"\bHTE\b", _A)]),
        ("Reaction conditions and optimization", [(r"reaction conditions?|conditions? (?:recommendation|prediction|optimi)|"
                                                   r"reaction optimi|optimi[sz]ation of (?:the )?reaction|solvent (?:selection|choice)|"
                                                   r"reagent (?:selection|recommendation)", _I)]),
        ("Selectivity and stereochemistry", [(r"selectivity|regioselect|enantioselect|stereoselect|site-selective|"
                                              r"stereochem|chirality", _I)]),
        ("Yield and outcome prediction", [(r"\byields?\b|reaction outcome|product prediction|forward (?:reaction )?prediction|"
                                           r"reaction prediction|predicting (?:chemical )?reactions?|reactivity prediction", _I)]),
        ("Mechanisms, kinetics and transition states", [(r"mechanis|transition state|kinetic|activation (?:energ|barrier)|"
                                                         r"reaction barrier|reaction network|reaction path|potential energy surface", _I)]),
        ("Reaction data and representation", [(r"reaction (?:fingerprint|representation|classification|database|dataset|data|"
                                               r"template|smiles|encoding|embedding)|atom[- ]mapping|uspto|reaxys", _I)]),
    ],
    "Drug Discovery": [
        ("ADMET and toxicity", [(r"admet|\badme\b|toxicit|pharmacokinetic|solubility|permeab|herg|metabolism|metabolic stability|"
                                 r"clearance|bioavailab|blood[–-]brain|plasma protein|cardiotox|hepatotox|mutagen|carcinogen|"
                                 r"drug-induced|cyp\d|cytochrome p450|side effect|adverse", _I)]),
        ("Binding affinity and docking", [(r"binding affinit|docking|protein[–-]ligand|scoring function|binding pose|"
                                           r"binding free energ|free energy perturbation|binding site|pocket|co-folding|"
                                           r"structure-based", _I)]),
        ("Molecule generation and design", [(r"generative|de novo|molecul(?:e|ar) generation|generat(?:e|ing) (?:novel )?molecules|"
                                             r"lead optimi|scaffold hopping|molecular optimi|inverse design|"
                                             r"(?:diffusion|flow) model|reinforcement learning", _I)]),
        ("Drug–target interaction and repurposing", [(r"drug[–-]target|target prediction|target identification|"
                                                      r"repurpos|repositioning|polypharmacolog|drug[–-]drug|drug combination|"
                                                      r"synerg|off-target|target fishing", _I),
                                                     (r"\bDTIs?\b|\bDDIs?\b", _A)]),
        ("Virtual screening and hit discovery", [(r"virtual screening|hit (?:identification|discovery|finding)|"
                                                  r"ultra-?large|library screening|dna-encoded|screening of|"
                                                  r"high-throughput screening", _I)]),
        ("Peptides, macrocycles and degraders", [(r"peptide|macrocycl|protac|degrader|molecular glue|cyclic peptide", _I)]),
        ("Antibacterials, antivirals and natural products", [(r"antibacterial|antibiotic|antimicrobial|antiviral|"
                                                              r"antimalarial|antifungal|tubercul|sars-cov|covid|hiv|"
                                                              r"natural product|anti-infective|antiparasit", _I)]),
        ("Bioactivity and QSAR", [(r"qsar|bioactivit|activity prediction|\bic50|pic50|inhibitor|structure[–-]activity|"
                                   r"activity cliff|kinase|potency|agonist|antagonist|anticancer|cytotoxic", _I)]),
        ("Representations, benchmarks and datasets", [(r"representation|fingerprint|benchmark|dataset|data set|pre-?train|"
                                                       r"foundation model|embedding|descriptor|chemical space|"
                                                       r"language model|graph neural", _I)]),
    ],
    "Molecular Properties & Design": [
        ("Odour, taste and sensory properties", [(r"odou?r|olfact|smell|taste|flavou?r|fragrance|sweet|bitter", _I)]),
        ("Optical properties and dyes", [(r"absorption (?:spectr|wavelength|maxim)|emission|fluoresc|photolumin|\bdyes?\b|"
                                          r"chromophore|optical propert|uv[–-]vis|tadf|oled|photophysic|excited state", _I)]),
        ("Electronic and quantum properties", [(r"\bhomo\b|\blumo\b|homo[–-]lumo|band ?gap|orbital|electronic propert|dipole|polarizab|"
                                                r"ionization|electron affinit|redox potential|quantum[- ]chemical propert|"
                                                r"atomization|qm9|reorganization energ", _I)]),
        ("Solubility, pKa and thermophysical properties", [(r"solubilit|logp|lipophilic|partition coefficient|boiling point|"
                                                            r"melting point|vapou?r pressure|viscosit|density|thermodynamic propert|"
                                                            r"heat capacit|pka|enthalp|critical (?:temperature|propert)|"
                                                            r"flash point|surface tension", _I)]),
        ("Energetic materials and fuels", [(r"energetic material|explosive|detonation|fuel propert|cetane|octane|"
                                            r"ignition|combustion|propellant", _I)]),
        ("Ionic liquids and solvents", [(r"ionic liquid|deep eutectic|solvent", _I)]),
        ("Inverse design and generation", [(r"inverse design|generative|de novo|molecular design|molecule generation|"
                                            r"molecular optimi|design of (?:new |novel )?molecules", _I)]),
        ("Representations and chemical space", [(r"chemical space|molecular representation|fingerprint|descriptor|"
                                                 r"embedding|similarity|smiles|selfies|graph representation|"
                                                 r"pre-?train|foundation model|benchmark", _I)]),
    ],
    "Materials": [
        ("Metal–organic frameworks and porous materials", [(r"metal[–-]organic framework|covalent organic framework|zeolite|"
                                                            r"porous|gas (?:storage|separation|adsorption)|adsorption", _I),
                                                           (r"\b(?:MOFs?|COFs?)\b", _A)]),
        ("Perovskites, semiconductors and photovoltaics", [(r"perovskite|semiconductor|photovoltaic|solar cell|"
                                                            r"thermoelectric|band ?gap|halide", _I)]),
        ("Alloys and metals", [(r"alloy|high-entropy|metallic glass|steel|superalloy|intermetallic|metallic|metallurg|\bmetals\b", _I)]),
        ("2D materials and nanomaterials", [(r"\b2d\b|two-dimensional|graphene|mxene|nanomaterial|nanoparticle|"
                                             r"quantum dot|nanocluster|nanostructure|monolayer", _I)]),
        ("Magnetic, superconducting and electronic materials", [(r"magnet|superconduct|ferroelectric|topological|dielectric|"
                                                                 r"piezoelectric|spin", _I)]),
        ("Glasses, ceramics and oxides", [(r"\bglass|ceramic|\boxides?\b|amorphous", _I)]),
        ("Mechanical and thermal properties", [(r"mechanical|elastic|hardness|thermal conductiv|strength|fracture|"
                                                r"phonon|thermal expansion", _I)]),
        ("Crystal structure and stability", [(r"crystal structure|structure prediction|formation energ|phase diagram|"
                                              r"polymorph|convex hull|thermodynamic stability|phase stability|"
                                              r"stable (?:materials|compounds)|crystal", _I)]),
        ("Synthesis, characterization and autonomous labs", [(r"synthes|microscop|diffraction|characteri[sz]|"
                                                              r"self-driving|autonomous|robotic|high-throughput experiment", _I),
                                                             (r"\b(?:XRD|TEM|SEM|XPS)\b", _A)]),
        ("Databases, text mining and language models", [(r"database|text[- ]mining|literature|data extraction|"
                                                         r"language model|knowledge graph|natural language", _I),
                                                        (r"\bLLMs?\b", _A)]),
    ],
    "Energy & Electrochemistry": [
        ("Battery degradation and lifetime", [(r"degradation|capacity fade|state of health|lifetime|cycle life|aging|ageing|"
                                               r"remaining useful life|state of charge", _I)]),
        ("Electrolytes and interphases", [(r"electrolyte|solid electrolyte interphase|ionic conductiv|interphase|"
                                           r"ion transport|solvation", _I), (r"\bSEI\b", _A)]),
        ("Battery electrodes and materials", [(r"cathode|anode|electrode|lithium|sodium[- ]ion|li[- ]ion|potassium[- ]ion|"
                                               r"zinc[- ]ion|battery material|intercalation|batter", _I)]),
        ("Fuel cells and electrolyzers", [(r"fuel cell|electrolyz|electrolys|hydrogen production|proton exchange", _I),
                                          (r"\b(?:PEMFC|SOFC|PEM)\b", _A)]),
        ("Supercapacitors", [(r"supercapacit|capacitance|pseudocapacit", _I)]),
        ("Solar cells and photovoltaics", [(r"solar cell|photovoltaic|organic solar|perovskite", _I)]),
        ("Corrosion and electrochemical methods", [(r"corrosion|voltammetr|impedance|electrodeposition|electroplating|"
                                                    r"electrochemical (?:sensor|method|measurement)", _I)]),
    ],
    "Polymers & Soft Matter": [
        ("Membranes and separations", [(r"membrane|separation|permeab|gas transport", _I)]),
        ("Self-assembly, colloids and gels", [(r"self-assembl|colloid|micell|block copolymer|liquid crystal|\bgels?\b|"
                                               r"hydrogel|soft matter|vesicle|nanoparticle assembly", _I)]),
        ("Formulations, coatings and surfactants", [(r"formulation|coating|adhesive|surfactant|emulsion|paint|ink\b", _I)]),
        ("Recycling, biodegradation and biopolymers", [(r"recycl|biodegrad|plastic|cellulose|lignin|bio-based|biopolymer|"
                                                        r"depolymeri|upcycl", _I)]),
        ("Polymerization and synthesis", [(r"(?<!de)polymeriz|copolymeri[sz]ation|monomer|polymer synthesis", _I)]),
        ("Polymer design and informatics", [(r"polymer (?:design|informatics|genome|discovery)|inverse design|bigsmiles|"
                                             r"generative|sequence design|polymer representation|polymer database", _I)]),
        ("Polymer properties", [(r"glass transition|thermal propert|mechanical propert|dielectric|conductiv|"
                                 r"tensile|modulus|\btg\b|propert", _I)]),
        ("Simulation and coarse-graining", [(r"coarse-grain|molecular dynamics|force field|simulation", _I)]),
    ],
    "Computational Chemistry": [
        ("Quantum computing", [(r"quantum comput|quantum circuit|variational quantum|qubit|quantum algorithm|"
                                r"quantum annealing", _I), (r"\bVQE\b", _A)]),
        ("Machine-learned potentials and force fields", [(r"interatomic potential|force[- ]?field|potential energy surface|"
                                                          r"neural network potential|machine[- ]learn\w* potential|"
                                                          r"deep potential|\bnequip|\bschnet|equivariant", _I),
                                                         (r"\b(?:MLIPs?|MLFFs?|NNPs?|MACE|ANI-\w+|PES)\b", _A)]),
        ("Excited states and spectra", [(r"excited[- ]state|nonadiabatic|non-adiabatic|photochem|tddft|"
                                         r"spectr|vibrational|absorption", _I)]),
        ("Reaction paths and transition states", [(r"transition state|reaction path|reaction network|reaction barrier|"
                                                   r"activation energ|reaction mechanism|minimum energy path", _I)]),
        ("Electronic structure and DFT", [(r"density functional|exchange[–-]correlation|wave ?function|hartree|"
                                           r"coupled[- ]cluster|electronic structure|schr[öo]dinger|quantum monte carlo|"
                                           r"hamiltonian|electron density|orbital|semi-?empirical|tight[- ]binding", _I),
                                          (r"\b(?:DFT|DFTB|CCSD)", _A)]),
        ("Molecular dynamics and sampling", [(r"molecular dynamics|enhanced sampling|free energ|collective variable|"
                                              r"metadynamics|conformation|sampling|coarse-grain|boltzmann", _I)]),
        ("Solvation and thermochemistry", [(r"solvation|pka|hydration|thermochem|enthalp|partition coefficient", _I)]),
    ],
    "Spectroscopy & Analysis": [
        ("NMR spectroscopy", [(r"\bnmr|nuclear magnetic|chemical shift|relaxometr", _I)]),
        ("Mass spectrometry", [(r"mass spectr|ms/ms|lc[–-]ms|gc[–-]ms|maldi|metabolom|lipidom|proteom|fragmentation spectr", _I)]),
        ("Infrared, Raman and NIR spectroscopy", [(r"infrared|ftir|raman|sers|near-infrared|vibrational spectr|terahertz|"
                                                   r"mid-ir|\bnir\b", _I), (r"\bIR\b", _A)]),
        ("X-ray and electron methods", [(r"x-ray|diffraction|xanes|exafs|electron microscop|\bxas\b|\bxps\b|"
                                         r"\bxrd\b|\bxrf\b|\btem\b|\bsem\b", _I)]),
        ("Chromatography and separations", [(r"chromatograph|hplc|retention (?:time|index)|electrophores|\bgc\b", _I)]),
        ("Sensors and electronic noses", [(r"sensor|electronic nose|e-nose|electronic tongue|biosensor|gas sens", _I)]),
        ("UV-vis, fluorescence, LIBS and imaging", [(r"uv[–-]?vis|ultraviolet|fluoresc|hyperspectral|imaging|colorimetric|"
                                                     r"laser-induced breakdown|\blibs\b|photoacoustic|luminesc", _I)]),
        ("Food, herbal and quality analysis", [(r"food|geographic(?:al)? origin|origin (?:identification|traceability|discrimination)|adulterat|authentic|geographical|\btea\b|honey|wine|"
                                                r"herbal|traditional chinese|quality control|olive oil|coffee|meat", _I)]),
    ],
    "Environmental Chemistry": [
        ("CO2 capture and greenhouse gases", [(r"co2 capture|carbon capture|greenhouse|sequestration|direct air capture|"
                                               r"carbon dioxide (?:capture|adsorption)|methane emission", _I),
                                              (r"\bCO2\b", _A)]),
        ("Atmospheric chemistry and aerosols", [(r"atmospher|aerosol|air quality|ozone|particulate|pm2\.5|"
                                                 r"secondary organic|volatile organic|air pollut", _I), (r"\bVOCs?\b", _A)]),
        ("Water treatment and adsorption", [(r"water treatment|wastewater|adsorption|adsorbent|removal of|heavy metal|"
                                             r"desalination|drinking water|disinfection", _I)]),
        ("Pollutants and toxicity", [(r"pollutant|contaminant|pfas|perfluoro|pesticide|microplastic|toxicit|"
                                      r"emerging contaminant|persistent organic|endocrine|ecotox", _I)]),
        ("Soil, sediments and environmental fate", [(r"soil|sediment|environmental fate|biodegradation|groundwater|"
                                                     r"transformation product|photodegradation", _I)]),
        ("Green chemistry and sustainability", [(r"green chemistry|sustainab|life cycle|\blca\b|solvent selection|"
                                                 r"recycl|circular|renewable|waste valori", _I)]),
    ],
    "Chemical Engineering": [
        ("Process monitoring, control and optimization", [(r"process (?:optimi|control|monitoring|design|systems)|soft sensor|"
                                                           r"fault|model predictive|digital twin|process data|plant", _I)]),
        ("Reactors, combustion and pyrolysis", [(r"reactor|reaction engineering|kinetic model|scale-up|pyrolysis|"
                                                 r"gasification|combustion|fluidi[sz]ed", _I)]),
        ("Separations and crystallization", [(r"separation|distillation|membrane|extraction|crystalli[sz]ation|absorption|"
                                              r"adsorption", _I)]),
        ("Flow chemistry and automation", [(r"continuous[- ]flow|flow chemistry|microfluidic|microreactor|automat|"
                                            r"self-driving|autonomous", _I)]),
        ("Thermodynamics and property models", [(r"thermodynamic|phase equilibri|equation of state|vapou?r[–-]liquid|"
                                                 r"solubilit|viscosit|property prediction", _I)]),
    ],
    "AI Methods & Tools": [
        ("Language models and agents", [(r"language model|chatgpt|natural language|\bagents?\b|agentic|prompt", _I),
                                        (r"\b(?:LLMs?|GPT)", _A)]),
        ("Text mining and data extraction", [(r"text[- ]mining|literature|data extraction|named entity|information extraction|"
                                              r"patent|knowledge graph", _I)]),
        ("Self-driving labs and automation", [(r"self-driving|autonomous (?:lab|experiment|platform|synthesis|discovery)|"
                                               r"robot|lab(?:oratory)? automation|automated (?:lab|experiment|synthesis|platform)|"
                                               r"closed-loop", _I)]),
        ("Datasets and benchmarks", [(r"dataset|data set|benchmark|database|data quality|data sharing|fair data|"
                                      r"curation", _I)]),
        ("Representations and foundation models", [(r"representation|foundation model|pre-?train|embedding|fingerprint|"
                                                    r"graph neural|transformer|equivariant", _I)]),
        ("Uncertainty, interpretability and learning methods", [(r"uncertaint|interpretab|explainab|active learning|"
                                                                 r"bayesian|transfer learning|few-shot|multi-task|"
                                                                 r"generali[sz]ation|out-of-distribution", _I)]),
        ("Software and infrastructure", [(r"software|package|toolkit|toolbox|platform|workflow|open-source|python|"
                                          r"web server|library\b", _I)]),
        ("Reviews, perspectives and education", [(r"review|perspective|education|teaching|tutorial|outlook|"
                                                  r"opportunities and challenges", _I)]),
    ],
}

# Second levels of large topics: "<topic> / <sub-topic>", found the same way.
OTHER_SUB = "Other targets"
SUB_TOPICS = {
    ("Drug Discovery", "Bioactivity and QSAR"): [
        ("Kinases", [(r"kinase", _I), (r"\b(?:EGFR|VEGFR\d?|CDK\d*|JAK\d?|BTK|ALK|BRAF|PI3K\w*|mTOR|PIM\d?)\b", _A)]),
        ("GPCRs and receptors", [(r"gpcr|g[- ]protein[- ]coupled|dopamin|serotonin|5-ht|adrenergic|opioid|cannabinoid|"
                                  r"histamine|adenosine receptor|muscarinic|receptor (?:ligand|agonist|antagonist|binding)", _I)]),
        ("Enzymes and proteases", [(r"protease|cholinesterase|\bbace|\bhdac|\bparp|dpp-?4|carbonic anhydrase|tyrosinase|"
                                    r"glucosidase|cyclooxygenase|\bcox-?2|phosphodiesterase|aromatase|topoisomerase|"
                                    r"enzyme inhibit|monoamine oxidase|lipoxygenase|reductase|synthase|transferase|"
                                    r"deacetylase|demethylase|methyltransferase", _I)]),
        ("Nuclear receptors and hormones", [(r"nuclear receptor|estrogen|oestrogen|androgen|ppar|glucocorticoid|thyroid|"
                                             r"progesterone|retinoid|farnesoid|endocrine", _I)]),
        ("Ion channels and transporters", [(r"ion channel|sodium channel|calcium channel|potassium channel|transporter|"
                                            r"p-glycoprotein|nav1|\btrp", _I)]),
        ("Cancer", [(r"cancer|tumou?r|anticancer|antiproliferat|cytotoxic|leuka?emia|carcinoma|oncolog|"
                     r"apoptosis|cell lines?", _I)]),
        ("Neurological, metabolic and inflammatory diseases", [(r"alzheimer|parkinson|neuro|depress|epilep|schizophren|"
                                                                r"diabet|obesity|cardiovascular|hypertens|inflammat|"
                                                                r"analgesic|pain\b", _I)]),
    ],
}

_KINDS = _compile(CATALYSIS_KINDS)
_REACTIONS = _compile(CATALYSIS_REACTIONS)
_AREAS = {area: _compile(groups) for area, groups in AREA_TOPICS.items()}
_SUBS = {key: _compile(groups) for key, groups in SUB_TOPICS.items()}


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
    """The paper's topic in its area ('<kind> / <reaction>' for Catalysis), '' without an area."""
    title, abstract = title or "", abstract or ""
    if area != "Catalysis":
        groups = _AREAS.get(area)
        if not groups:
            return ""
        name = _pick(groups, title, abstract, GENERAL)
        sub = _SUBS.get((area, name))
        return f"{name} / {_pick(sub, title, abstract, OTHER_SUB)}" if sub else name
    kind = _pick(_KINDS, title, abstract, GENERAL_KIND)
    reaction = _pick(_REACTIONS, title, abstract, OTHER_REACTIONS)
    return f"{kind} / {reaction}"
