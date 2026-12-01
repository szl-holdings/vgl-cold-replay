# LEADERS-STUDY: vgl-cold-replay (tranche 7c, 2026-12-01)

Status: PROPOSE-ONLY research card. Study proposal only: not an approved plan, not an implementation; nothing here authorizes any change to this repository. Merge or close is an owner decision. Scope: public-surface study (GitHub + published standards). Detection rule: every technique carries a source + an applicability test; unverifiable claims are marked unverified and not adopted.

## Repository under study (measured 2026-12-01)

vgl-cold-replay: cold-replay kit for the SZL Holdings x Vidal-Gadea Lab protocol; fully Python, standard library only, anonymous access only; everything the 2026-11-17 evidence sprint verified can be re-verified by anyone, including the Vidal-Gadea Lab as the independent outside party. Folders: evidence/, receipts/, tests/. Fresh docs listing 2026-12-01: no study of any name; zero open PRs at qualification.

## Domain leaders (reproducibility / verification vectors / evidence hygiene)

L1. FAIR principles (Wilkinson et al. 2016). Source: https://doi.org/10.1038/sdata.2016.18 . Absorb candidate: FAIR crosswalk of the replay kit's artifacts (crosswalk not certification). Test: each principle maps or is honestly UNAVAILABLE.
L2. in-toto / DSSE verification-vector doctrine. Source: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md . Absorb candidate: frozen byte vectors for replay verification steps. Test: byte-identical re-verification; any mutation fails.
L3. OTel trace-ID conventions for evidence layering. Source: https://arxiv.org/abs/2604.26152 . Absorb candidate: layered evidence schema note (calibration -> generation eval -> infra trace), backward-compatible. Test: existing readers unaffected; stdlib-only constraint never broken.
L4. HF Model Card Guidebook. Source: https://huggingface.co/docs/hub/model-card-guidebook . Absorb candidate: guidebook skeleton for the kit's evidence documentation. Test: MEASURED-only claims; no self-verification claimed as independent.

## UNAPPROVED absorb candidates (none approved by this card)

A1. Replay-step negative vectors (mutated evidence, missing receipt, partial replay). A2. FAIR crosswalk table. A3. Independent-party verification checklist (independence preserved; no in-repo substitution of the outside party). A4. Evidence-freshness labels (dated snapshots, never live state).

## Honest gaps

No adversarial audit exists. Admin resistance UNVERIFIED. Performance of replay UNBENCHMARKED. Energy/carbon: UNAVAILABLE (not measured). This study is UNSIGNED, not an authorization artifact, not Khipu, not a merge approval. Same-day observations can drift; re-verify before any use.

## Doctrine preserves

Standard-library-only and anonymous-access-only stay absolute. Published verdicts are source data, never new SZL adjudication. Independent replay stays independent: this kit never certifies itself. MEASURED-only claims. Research pilot only; no obligation, no deadline.
