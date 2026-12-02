# OpenChem Scout — market thesis and validation plan

Date: 2 December 2026
Status: desk research + first interactive prototype; not yet customer-validated.

## Executive decision

Build OpenChem Scout as an evidence-first chemical substitution research workspace. Do not position it as an AI chemist, a safety certifier, a formulation engine, or a database that can declare a chemical safe. Its first job is to reduce the time needed to assemble a traceable shortlist and identify missing evidence for a specific functional use.

The defensible wedge is not "another chemical database". Public chemical databases already exist. The wedge to test is a workflow that connects:
1. functional need / use context;
2. candidate substances and identity resolution;
3. endpoint-level evidence and source provenance;
4. missing-data and uncertainty flags;
5. performance, exposure, regulatory and cost questions that still need human validation;
6. a reusable, auditable substitution dossier.

## Why this problem exists

The EPA Safer Chemical Ingredients List (SCIL) has 984 entries in the page snapshot reviewed on 2 December 2026, grouped by functional-use class. EPA explains that these are ingredients evaluated through its Safer Choice program, but warns that inclusion does not authorize every use under TSCA, FIFRA or other regimes. Product-level review can consider purity, physical form, synergistic effects and performance. Some entries have hazard caveats, and the list is not exhaustive.

EPA's CompTox Chemicals Dashboard exposes chemistry, toxicity, exposure and physicochemical information for more than one million substances. It is powerful source infrastructure, but a raw database is not the same as a guided substitution workflow.

ECHA's substitution guidance explicitly says chemical replacement is not a simple one-for-one swap. It recommends assessing hazard and risk, performance, economic viability and wider impacts. OECD's Substitution and Alternatives Assessment Toolbox aggregates methods, datasets, case studies and guidance.

This is evidence of a real, technically complex workflow. It is not evidence yet that customers will pay for this particular product.

## Competitive landscape and implications

- EPA Safer Choice / SCIL: authoritative public preferred-ingredient resource organised by function. Strong baseline dataset; not a commercial workflow for every industry or jurisdiction.
- EPA CompTox: broad public chemistry, toxicity and exposure information. Strong data infrastructure; users still need to interpret and assemble evidence.
- ECHA substitution guidance and OECD SAAToolbox: methods, guidance and resource collections. They establish that robust substitution requires more than a name lookup.
- GreenScreen Registry: searchable professionally completed assessments; registry records are completed by licensed profilers or equivalent. Access to full assessments may involve terms or fees.
- ChemFORWARD: subscription chemical hazard screening platform and curated hazard assessments; a direct competitor in assessment data and workflow.
- ChemSec Marketplace and SUBSPORTplus: alternatives marketplace / case-study resources; useful for finding candidates and examples.
- UL Prospector and SpecialChem: supplier/material search platforms; Washington State Ecology notes they are not assessed against minimum material-health criteria.

Conclusion: do not compete by claiming to have the biggest database or the most accurate toxicology score. Compete on a narrow, transparent, explainable decision workflow, interoperability across public sources, source-level traceability, and disciplined treatment of unknowns. This is only a hypothesis until tested with real users.

## Initial customer wedge to test

Start with formulators and technical product teams at small and mid-sized manufacturers that need a preliminary desk-screen before paying for full professional assessment. Initial workflow: cleaning / degreasing formulations, because EPA SCIL includes functional classes such as solvents and surfactants, and ChemFORWARD already highlights cleaner/degreaser formulation intelligence. This wedge is a hypothesis; validate it against at least 10 remote interviews or asynchronous written responses before committing.

Potential later verticals: coatings, adhesives, textiles, electronics process chemicals, personal-care ingredients. Do not expand until one workflow is validated.

## Product MVP shipped to repository

Route: /chemistry

The first version:
- filters a small, manually curated sample of EPA SCIL records by functional-use class;
- searches names and CAS numbers;
- allows multiple records to be selected;
- exports a plain-text preliminary screening brief;
- displays methodology and limitations;
- links to EPA SCIL, CompTox, ECHA and OECD resources.

Important limitations:
- It is a seed sample, not a full SCIL ingestion.
- It does not compute hazard scores or rank candidates.
- It does not infer chemical equivalence or compatibility.
- It does not check regulatory authorization, exposure, purity, performance or price.
- Candidate inclusion in SCIL must not be interpreted as authorization for every use or proof that the candidate is safe in a specific product.
- Chemical names, CAS numbers and current listing statuses should be reconciled against authoritative downloadable records before a commercial launch.
- The export is a desk-screen, not a safety assessment or regulatory opinion.

## Defensibility path

The moat, if one emerges, would be accumulated structured workflow data and trusted evidence provenance, not a generic AI wrapper:
- canonical chemical identity graph (CAS, DTXSID, InChIKey, synonyms, mixtures/components);
- endpoint-level source provenance, date, study type, reliability and conflicting findings;
- function/use-specific substitution case records and performance constraints;
- explicit unknown / missing-data representation rather than false certainty;
- expert-reviewed case studies and validated decision pathways;
- customer-specific audit trails and reusable dossiers;
- integrations into formulation, procurement, EHS and product compliance workflows.

Do not scrape restricted or licensed datasets. Respect source terms and attribution. Obtain legal review before commercial redistribution of any bulk dataset.

## Monetisation hypothesis

Do not charge for a generic chemical search. Test:
- free public-source screening for one use case;
- paid exportable evidence dossiers / team workspaces;
- later enterprise API, supplier qualification and portfolio monitoring;
- professional-review marketplace only with qualified independent experts and clear separation between software screening and professional assessment.

No pricing is validated. Do not build billing before willingness to pay is demonstrated.

## Validation gates (30 days, zero-budget)

1. Product usability: 5 technically literate users complete the same task without assistance; measure time, errors, missing evidence identified and trust.
2. Problem validation: obtain 10 written responses from formulators, product safety/EHS staff, or chemical procurement professionals. Ask them to describe their last substitution task, tools used, bottleneck, cost/time and whether the dossier format would fit their process.
3. Paid-intent validation: ask at least 3 target users to commit to a paid pilot or provide a written procurement path. Compliments and email signups do not count.
4. Data validation: reconcile every seeded record against current EPA SCIL data; add explicit endpoint data only when source and method are documented.
5. Expert validation: one qualified toxicologist or chemical risk assessor reviews the methodology before any product claims about hazard comparison.

Kill or pivot if users say existing workflows already solve the problem, if they cannot use the output for a decision, or if no one will pay for the time saved.

## First remote research questions

- Describe the last chemical substitution you had to investigate.
- What was the exact function and application?
- Which databases, spreadsheets, consultants or internal systems did you use?
- What took the most time?
- Which evidence was hardest to obtain?
- How did you handle unknown or conflicting hazard data?
- What did the assessment cost in staff time or external fees?
- Would a traceable preliminary dossier reduce work, and what would still need a human expert?
- Who owns the budget and what would make this procurement-worthy?

## Public sources reviewed

- EPA Safer Chemical Ingredients List: https://www.epa.gov/saferchoice/safer-ingredients
- EPA CompTox Dashboard: https://comptox.epa.gov/dashboard/
- EPA CompTox overview: https://www.epa.gov/comptox-tools/comptox-chemicals-dashboard
- ECHA assess, compare and select alternatives: https://echa.europa.eu/en/assess-compare-and-select-alternatives
- ECHA how to substitute: https://echa.europa.eu/how-to-substitute
- OECD Substitution and Alternatives Assessment Toolbox: https://www.oecd.org/en/data/tools/substitution-and-alternatives-assessment-toolbox-for-chemicals-and-nanomaterials.html
- GreenScreen Registry: https://www.greenscreenchemicals.org/about/registry
- ChemFORWARD overview: https://chemistryforsustainability.org/tools-metrics/chemforward-chemical-hazard-data-trust
- Washington State Ecology safer chemicals for manufacturers: https://www.ecology.wa.gov/regulations-permits/guidance-technical-assistance/safer-alternatives/safer-chemicals-for-manufacturers

## Current scorecard

- Research thesis: drafted.
- Interactive prototype committed: yes.
- Full public dataset ingestion: no.
- Automated identity resolution / hazard comparison: no.
- Build and deployment verification: not yet run.
- External user interviews: 0.
- Paid pilots / revenue: 0.
- In-person meetings: none required.
