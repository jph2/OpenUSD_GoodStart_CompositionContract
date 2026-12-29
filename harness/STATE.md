# Resume state

## 2026-12-29 — Checker 0.2.0, OpenPBR in the examples, CC-10c tightened (0.4.1)

The [contract checker](TOOLING_REQUIREMENTS.md) now covers CC-10a (CCK-60), CC-10b
(CCK-61), CC-10c (CCK-62) and CC-20a (CCK-63). The sensor and physics checks run only when
the package profile asks for them. Its 32 tests passed at that point.

`tools/adopt_openpbr_materials.py` added the OpenPBR route to the 16 own materials of both
examples, with the values from `profiles/openpbr-preview-mapping.json`. The fallback values
did not change. Reports are in [contract_check_2026-12-29](evidence/contract_check_2026-12-29/).
Example 02 passes with 2 advice. Example 01 fails with 1 reject, the open naming question
about `ContentsLyr`, and 13 advice; it was the same before this work.

Limits: nobody has viewed the new materials in Kit. `build_example.py` and
`build_essentials.py` still write only the fallback, so a rebuild loses the OpenPBR route.
The starter ZIP dates from 2026-10-11 and was not rebuilt. `tools/test_asset_definition.py`
gave 177 failed and 47 passed because the `jsonschema` package is not installed here. The
personal skill installation is still the older one. Nothing was committed.

The skill was tested on two harder tasks, two runs each with and without it. All eight
runs got full marks, and the skill runs used about 6 % more tokens
([results and limits](evidence/skill_comparison_2026-12-29/RESULTS.md)). With the first
comparison, no run so far shows a benefit of the skill over the Contract alone. The skill
got one correction: the checker passes a scene where a local opinion masks a variant. A
masking check would close that gap; it is not started.

Later Jan asked to tighten CC-10c item 3, after comparing it with slide S30 of the 7.0
Materials deck. It did not say how a solver contribution is stored or whether two may be
active; the four dock runs stored it in three ways. It now asks for one variant set per
solver, `Disabled` by default, with one payload and at most one active, as in
[NVIDIA's guide](https://nvidia.github.io/simready-foundation/latest/guides/multiphysics_solvers.html).
This is a requirement change inside the uncommitted 0.4.1. Contract, README, SKILL.md, the
decision record, SOURCES and TOOLING_REQUIREMENTS were updated. No example has physics, so
none needed a change. The slide was not edited.

CCK-62 then got the matching checks, still in checker 0.2.0: the solver variant sets, their
default, one active solver, and each selection tried in the session layer. The payload of a
solver set is no longer judged as an asset; without this, NVIDIA's own layout would fail for
a missing source ID. 41 checker tests passed. Both examples give the same findings as
before. The four dock runs were made before the rule and all fail it now, as expected. No
SimReady sample asset was checked, and its validator was not run.

## 2026-12-29 — Skills review continued in the Project Incubator

Jan agreed to continue with the Project Incubator skills. All 13 were rewritten in
`Project_Incubator_SubHarness` (sibling repository, uncommitted there), with matching text
in its `PROFILES.md` and skills index. Its 36 tests and its checker passed. No agent run
with the new skills yet. The project copies in MEMEX_OpenUSD, Camera_Custom_UI_Canvas_MVP
and ProceduralAssetGeneration_DCC_OpenUSD are unchanged. Compared read-only with the
incubator history: Camera and Procedural have no harness changes of their own (six files at
108d0f3, the rest current at 709ce7a) and can be replaced. MEMEX has its own `document`
skill, one addition in `discovery`, a skills index row and own tools and tests; these need a
merge, not a copy. This Contract and its skill were not changed. Jan then limited the work
to this repository: the skills of other repositories are not part of this review. The
incubator changes stay uncommitted there until Jan decides whether to keep them.

## 2026-12-28 — Composition skill rewritten (0.4.1, no rule change)

Jan asked for skills that give the goal, quality, missing expertise and stop conditions
instead of a procedure, and to rewrite this one first. SKILL.md went from about 5,100 to
about 1,500 words. The restated CC rules, the six-step cleanup procedure, the resource
role table and the CW-02/CW-06 notes were removed. The rules remain in the Contract, the
CW notes in the ROADMAP. The resource role table has no other home; its main point (equal
bytes do not make one resource) is now a lesson. The lessons come from the old skill and
from the entries below.

AGENTS.md now says what belongs in the skill. README, the ROADMAP CW-04a status and the
decision record were adapted. The old text is kept in
[skill_before_rewrite_2026-12-28](evidence/skill_before_rewrite_2026-12-28/SKILL_before.md)
for comparison. The version stays 0.4.1. The reference and manifest were refreshed in this
repository and `--check` reported 0 stale files. The personal installation still has the
older skill; run `python tools/sync_composition_skill.py --install` after the merge.

Compared on Jan's request, one agent per task and setup: old skill 30/30, new skill 29/30,
no skill 29/30 ([results and limits](evidence/skill_before_rewrite_2026-12-28/comparison/RESULTS.md)).
The new skill lost its point on the type of a sensor field. The skill now names the types
and links NVIDIA's example, and a repeat of that task passed 12/12. The runs do not show a
clear benefit of either skill over the Contract alone; the tasks were small. No Kit run.
Nothing was committed.

## 2026-12-28 — Material default and preview fallback (CC-10a, 0.4.1)

Jan asked for a material rule: OpenPBR with MaterialX is the default, a UsdPreviewSurface
fallback is always authored and matches the OpenPBR material as closely as it can, and
MDL also uses OpenPBR. This is the new CC-10a in section 7 of the Contract, now 0.4.1.
The rule covers the default route (`outputs:mtlx:surface`), the fallback on the same
Material (`outputs:surface`), shared interface inputs, a recorded value mapping, the MDL
terminal, one binding, the boundaries for imported and template materials, and the
evidence needed. The [sources](SOURCES.md) name the TutorialBuilder research and scripts
that were read; their upstream claims were not re-checked.

Changed: Contract (status, revision scope, two diagram titles, CC-10a), README (version
labels, one bullet under the authoring conventions), the PROJECT_STRUCTURE version label,
the decision record, SOURCES and SKILL.md (version, description, section map, one
invariant). UI metadata is unchanged. `python tools/sync_composition_skill.py` refreshed
the reference and manifest in this repository; `--check` then reported 0 stale files at
0.4.1. The personal installation was left as it is, as for the other work on this branch.
After the merge, run `python tools/sync_composition_skill.py --install`.

Not changed: the examples, generators, profiles, the asset definition and
`contract_check.py`. The examples do not conform to CC-10a: their materials use
UsdPreviewSurface, OmniPBR or both, and none has an OpenPBR node. The profile, the schema
and the checker still name Contract 0.4.0 and were not reviewed against 0.4.1. No test,
USD read-back or Kit run was made; `git diff --check` passed. Nothing was committed.

Later the same day Jan supplied a sensors and physics handoff from TutorialBuilder and
asked for rules drafted from it. Still in 0.4.1, which is not committed: CC-10b (sensor
class on the look material), CC-10c (physics material: neutral base, one contribution
per solver, fitness through CC-04) and CC-20a (sensor prims in SensorLyr, render
products in RenderLyr). Each applies only when the profile includes sensors or physics.
The capability table at CC-20, item 7 of CC-10a, the revision scope, README, SKILL.md
(description, section map, two invariants), the decision record and SOURCES were
updated, and the reference was regenerated with 0 stale files. The handoff is the only
evidence; its upstream pages were not re-checked. No example has a sensor class, a
physics material or a sensor prim. No checker rule exists for these rules.

Open: Jan confirms the reading of "OpenPBR within the MDL" (an explicit MDL terminal uses
the OpenPBR model; OmniPBR needs a stated reason). The OpenPBR material in MDL was not
checked in an installed Kit. Next steps, each on request: migrate the example materials,
add a checker rule for the two terminals, add materials to the asset definition, and
compare both routes in RTX and in a preview-only viewer.

## 2026-12-27 - Pipeline repository rename

The optional CC-29 producer now lives in the sibling
`OpenUSD_GoodStart_Pipeline_nodes_Priv` checkout. The producer links,
handover and contract reference use the new name. This editorial rename preserves
the upstream contract and skill at version 0.4.0.
The skill sync tool updated the generated reference and source manifest
in the repository and personal installation. Its install check found zero
stale files in either copy. USD runtime tests were outside this path change.

## 2026-12-24 — Contract checker 0.1.1: unreadable files are findings

`tools/contract_check.py` 0.1.0 crashed when a file in the package referred to a file
that was missing or not USD. 0.1.1 reports each such file under CCK-01, with the file
that refers to it, and checks the rest of the package. The
[tooling requirements](TOOLING_REQUIREMENTS.md#contract-checker-020) describe the details.

The rules, the Contract (0.4.0) and the report format `cc-check-report/0.1` are
unchanged, so only the last digit of the version went up. The reports for both example
packages differ from 0.1.0 only in the version and hash of the checker. The evidence of
2026-12-22 keeps version 0.1.0. An asset that is referenced by a variant itself, and not
by a prim in it, is now also found and checked.

Checks run with usd-core 26.08: 243 tests pass, 19 of them in the new
`tools/test_contract_check.py`; 17 of these fail with 0.1.0. No Kit run. SKILL.md names the
new behaviour and the manifest in this repository was refreshed. The personal
installation was left as it is.

## 2026-12-24 — Asset definition draft 0.2 after a review

A review found definitions and USD files that passed although they were wrong. Draft
0.2 repairs this. The [guide](../profiles/README.md#asset-definition) explains the
fields, the tolerance and the gaps that are known today. The
[tooling requirements](TOOLING_REQUIREMENTS.md#asset-definition-check) list the checks.

New: optional `size` and `origin` in metres, compared with the bounding box; the file
name; missing files first and by name; written units and up-axis; stricter numbers,
names and goals; different advice for a missing and a different value; exit code 2 for
every run that failed. `x-rules` and `x-drives` are gone, because no code read them.
A definition with format 0.1 is refused with the next step.

A second review accepted the draft after small repairs. Files on a server give advice
and no longer count as missing. The source accepts `-`, `NA` and IDs such as
`/plant/4711`. A similar profile name gives a question instead of a refusal. A missing
preview environment is advice. Size is measured at the default time without proxies, and
a point that is not a number is a finding. A key that is written twice now gives exit
code 2. The format stays 0.2, because no field changed.

The three examples (shelf bracket, storage box, desk lamp) are invented. They name the
layered assembly profile as a scene in which they can be placed, and they exclude
simulation, as that profile does. The profile itself is unchanged at revision 0.2.0.

Checks run with usd-core 26.08: 224 tests pass. In a scratch copy each repair was undone
on its own (74 cases), and at least one test failed every time. The 25 scene and
asset files of both example packages gave no false report of a missing file.
`contract_check.py` gives the same reports for both examples as before. No Kit run.

Contract version stays 0.4.0: no requirement changed. The definition section of
SKILL.md was updated; UI metadata is unchanged. `python tools/sync_composition_skill.py`
refreshed the manifest in this repository. The personal installation was left as it is,
because this change is not reviewed. After the merge, run
`python tools/sync_composition_skill.py --install`.

Open: the owner questions in the [decision record](../DISCUSSION.md#decision-record);
materials, variants and connection points in the definition; a writer and a search that
use the definition.

## 2026-12-24 — Profile follows Contract 0.4.0, asset definition draft 0.1

This work was done locally on a separate branch and waits for the review of the
repository owner before it is merged.

The [layered assembly profile](../profiles/goodstart-layered-assembly.yaml) is now
revision 0.2.0 under Contract 0.4.0. The reason for the old version, the review of
each rule and the list of differences are in the
[decision record](../DISCUSSION.md#decision-record). Format 0.1 and its keys are
unchanged; only values and one check were added. Copies of revision 0.1.0 in other
repositories keep their version until their owners update them.

The first draft of the [asset definition](../profiles/README.md#asset-definition) added
a schema, trial examples, `tools/asset_definition.py` and its tests. The entry above
replaces its details.

Checks run with usd-core 26.08: `contract_check.py` gives byte-identical reports for
both examples before and after (01: 1 reject and 13 advice, 02: pass with 2 advice).

## 2026-12-22 — First headless contract checker (tools/contract_check.py 0.1.0)

Task from the TutorialBuilder 6.1 session: the deck names "your own rules: the
team contract as checks" as a fourth validator family after usdchecker,
usd-validate and simready-validate; the contract said automated enforcement is
not implemented. New `tools/contract_check.py` 0.1.0, read-only, usd-core 26.08,
14 rules CCK-01..51 over CC-04/05/20/26/27/31/32. Rule table, severity
model, exit codes and the decision record are in `TOOLING_REQUIREMENTS.md`
"Contract checker 0.1.0".

Decision: standalone usd-core module, not custom `usd-validate` rules (DT-08 core,
profile and layer-graph input, 0/1/2 exit codes, no unverified dependency). Rule
functions keep usd-validate's reporting shape so a `BaseRule` adapter can follow;
it is not written. usd-validate facts (1.24.0, successor of
omniverse-asset-validator, BaseRule/@register_rule/_AddFailedCheck) were read on
its PyPI and docs pages; it was not installed or run.

"Scene root not `/World`" was requested, but CC-31 and the CC-01 template
exception allow `/World` (and Jan's memory note says not to change the contract
unasked). It is therefore CCK-11, a profile convention with policy
off/advise/require, default advise, never a contract finding.

Results (evidence in `harness/evidence/contract_check_2026-12-22/`):
Essentials PASS, exit 0, 0 reject, 0 fix, 2 advice (/World). LayeredScene
FAIL, exit 1, 1 reject (CCK-50: `ContentsLyr` in DisplayPairLofted is no
catalogue role), 0 fix, 13 advice (12 x /World, `Environment.usda` sublayer
without role name). Repeat runs byte-identical. Negative checks on mutated
scratch copies (not kept) hit every rule except CCK-51 rejects and the CCK-10
single-root fix; the stage limit and a missing profile exit 2. No Kit run; no
example or profile was changed.

Version stays 0.4.0: no requirement changed. The Status sentence "Automated
enforcement is not implemented" now names the checker's limited coverage
(editorial). README gained one sentence; SKILL.md gained one inspection
paragraph (how to run it, severities, coverage limits, /World convention); UI
metadata unchanged. `python tools/sync_composition_skill.py --install` updated
2 repo files (reference, source.json) and 3 installed files at
`C:\Users\jhalu\.codex\skills\openusd-composition-contract`; `--check --install`
then reported 0 stale files in both at 0.4.0. Nothing committed.

Open: Jan decides on `ContentsLyr` (catalogue role, profile `extra_roles` or
rename) and on the scene-root convention for the examples; `usd-validate`
adapter; CC-33 ports, occurrence-label contradictions, `cc:role` metadata
consistency (examples mix `Opinion`/`OpinionLyr`, DATA sublayers tagged
`DataLyr`), unselected variant contexts, transform/opinion ownership rules
(CC-02/17-21); applying `fix` findings stays with a future DT-05/06 repair tool.

## 2026-12-22 — Capability groups mapped to roles (informative, 0.4.0)

Jan asked for a bridge to TutorialBuilder unit 6.1, which teaches five
capability layers on one asset ("one capability, one layer, one owner").
Added the informative subsection *Capability groups (informative)* at CC-20,
after the role catalogue and before §18: a table mapping Visual & appearance,
Physics & perception, System & process, Lifecycle & identity and Live control &
OT to roles and owning scopes, a note on the roles outside the groups, and a
terminology paragraph (SimReady "capabilities", Learn OpenUSD "workstreams",
ASWF WG layer division). One sentence in the revision-scope paragraph points
to it. Three sources recorded in `harness/SOURCES.md`; their quoted wording was
re-checked on the live pages on 2026-12-22.

Corrections against the contract while mapping: the outward source ID lives on
the asset root in the CC-27 storage, not in PropertiesLyr; binding declarations
sit beside the package (CC-28), not in ConnectionsLyr or DataLyr; FMUs split by
scope under CC-30 (type model at the asset, parameter sets and I/O maps in
DATA, wiring at assembly/scene); solver results go to SimLyr; perception still
needs declared owners for calibration and sensor-facing materials (§21).

Version stays 0.4.0: an informative mapping with no new requirement, an
editorial addition under AGENTS.md versioning (precedent: 0.2.4/0.2.5
clarifications, 2026-12-15 ontology entry). Skill: one section-map row and one
invariant ("map a capability group to its roles; never invent a capability
layer type or a new role"); UI metadata unchanged. `python
tools/sync_composition_skill.py --install` updated 2 repo files (reference,
source.json) and 3 installed files at `C:\Users\jhalu\.codex\skills\
openusd-composition-contract`; `--check --install` then reported 0 stale files
in both at 0.4.0. No USD, Kit or other test ran. TutorialBuilder was not edited.
Open: unit 6.1 may cite this subsection; a project profile could record its own
group cut if it differs.

## 2026-12-22 — Examples brought in line with CC-31/32/27

Jan asked to adapt the example scenes. New bounded tool
`tools/adopt_ontology_fields.py` (dry run by default; `--apply` archives every
changed file and both profiles plus the 01 build manifest under
`harness/evidence/before_ontology_fields/` with `sha256.json` and
`read_back_after.json`). Applied once; a second dry run reports nothing to
change.

Authored with Sdf/Usd: `assembly` on every scene top-level prim and `group` on
2,103 occurrence, adjustment and DisplayPair part parents in their defining
GeoLyr (most in `GeoLyr_Instanced.usda`); `component` on the four Essentials
leaves, which had no kind; `SemanticsLabelsAPI:class` with one term and
project-local `assetInfo` source IDs (`cc-example-01/...`,
`cc-essentials-02/...`, authority `project-local`, kind `type`, scope = profile
ID) on the 10 published asset roots, including both Lofted wrappers and both
DisplayPair interfaces. Both `_contracts/profile.json` gained an `ontology`
block; the 01 build manifest gained `subsequent_ontology_adoption`. CRLF files
kept CRLF; an extra final blank line from the Sdf export of the two Essentials
GeoLyrs was trimmed, and the tool now keeps the original single final newline. Contract text updated: CC-31 now names single-leaf wrappers
(`component`) and the PointInstancer prototype exception; CC-32 lets labels
stay in the interface layer while PropertiesLyr holds nothing else; §21 and
CC-27 record the adopted state.

Checks run: USD read-back of 18 scene and asset roots (every placed model
reached by model traversal; MotionGraphics prototypes excluded by rule), labels
and source IDs on all 10 asset roots, 30 example stages opened without
composition errors. Not run: Kit observation, the historical expected.json
checks. Ports (CC-33) still absent. The generators do not author these fields;
after a regeneration rerun the tool (move the existing archive first).

## 2026-12-22 — Asset ontology rules (0.4.0)

Jan compared the contract with the ontology reading of TutorialBuilder unit 6.1
(what a thing is, what class it is, which record, who owns, how parts relate)
and adopted the resulting gaps as rules directly, without a review round, since
he is the only author with write access. The proposals briefly recorded in
`DISCUSSION.md` were removed again; one decision-record line remains.

Contract 0.4.0: new §26 *Asset ontology* with a question-to-rule table, CC-31
(our roles mapped to `component`/`assembly`/`group`/`subcomponent`, contiguous
model hierarchy, kind above payloads), CC-32 (asset-owned classification via
`SemanticsLabelsAPI:<taxonomy>`, teaching taxonomy `class`, profile-declared
taxonomies) and CC-33 (ports, connections, `inherits`/`class` ownership and
broadcast overrides, relationships). CC-27 gains the provisional identifier
storage (`assetInfo` `sourceId` plus authority/kind/scope/revision keys or the
profile; `cc:occurrenceId`; `cc:physicalInstanceId`). CC-04, the GeoLyr row of
the CC-01 table, the §9 planned acceptance list, the asset-interface checklist
and CC-13 (owner, role and layer) were extended; §21 records that the examples
do not yet conform (no `group`/scene kinds, no labels, no source IDs, no ports).

Updated README (version, requirement row), PROJECT_STRUCTURE version label and
SKILL.md (description, section map, ontology invariant, identifier storage).
`python -B tools/sync_composition_skill.py --install` refreshed the generated
reference and the personal installation at
`C:\Users\jhalu\.codex\skills\openusd-composition-contract` (that copy had
been stale by four files before this change); `--check --install` then reported
0 stale files in both places at 0.4.0. `git diff --check` passed. No USD or Kit
test ran. Next: bring `examples/01_LayeredScene` (and the Essentials package)
into line with CC-31/32/27 through `tools/build_example.py` and a read-back;
ports (CC-33) wait for a pinned domain profile or a labelled placeholder.

## 2026-12-15 - Composition ontology and ownership

The [README](../README.md#the-composition-ontology) explains how CC-13,
CC-20/21 and CC-27/28 relate an occurrence, a shared asset, an identity,
a property, its semantic owner and its technical role. The two cubes in
LayeredScene illustrate the distinction. The optional binding describes the
wider proposal. The 50 cm move is an exercise, with no scene change or
runtime result. The contract still owns the rules at 0.3.1 and the draft
profile remains at 0.1.0.

This is a reading of the proposal. The local authority lookup for “ontology”
found no literal match in the accepted AOUSD Core, Pixar manual or full
Pixar snapshots. The README cites W3C background separately. No OWL export,
SHACL validation, general USD enforcement or Kit acceptance is claimed.

The maintained skill now distinguishes a relationship, edit authority and
verification. Its existing UI description still covers the work. The sync
tool refreshed the manifest and local installation. Its follow-up check
reported zero stale files in either copy at 0.3.1. The ontology diagram
matches the local AI Quickstart example, and the USD_GoodStart comparison
retains its Section 21 link. No new contract requirements were introduced.

## 2026-12-14 - First declarative assembly profile

The [profile guide](../profiles/README.md) and YAML revision 0.1.0 describe
one static assembly under Contract 0.3.1. The prose, scope of existing
examples and contract version are unchanged. The comparison paper in
USD_GoodStart Section 21 carries a snapshot alongside four illustrative
research files. This repository owns the profile. The paper owns the
comparisons. Review changes here before refreshing the snapshot.

The five YAML files parsed with duplicate-key rejection. The local paper
snapshot matched the profile byte for byte. All 154 earlier paper headings
were preserved. Independent documentation review found no open issues with
the selected rules, ownership, comparison labels or scope. The skill and
managed installation matched at 0.3.1 after synchronization.

The next decision is which fields remain common across project profiles.
No loader, USD scene execution, Kit behavior or qualification is claimed.

## 2026-11-27 — CC-28 binding outputs and promotion (0.3.1)

Jan approved adding the v17 research's write patterns to CC-28. Binding
declarations and execution records live beside the USD package. Binding outputs
use existing roles at the owning scope. P0 requires a transient writer and a
separate explicit snapshot operation. P1 requires validated sparse durable
overlays with layer provenance. P2 requires review isolation, promotion of the
exact approved revision and recovery of the previous output and its composition.
P3 routes load-profile requirements to CC-05a. P-101 is the acceptance example
for source identity, representation roles and the wrong-selector replay.

Updated the README, active version labels, source evidence, maintained skill
guidance and skill UI metadata. Ran `python tools/sync_composition_skill.py
--install` to refresh the generated package and personal installation at
`C:/Users/jan/.codex/skills/openusd-composition-contract`. The subsequent
`--check --install` reported zero stale files in both locations at version 0.3.1.
`git diff --check` passed. The recorded P-101 candidate passed verification in
the research repository and remains pending approval. No replay, USD or Kit
tests ran for this documentation revision. Implementation and profile acceptance
remain open.

## 2026-11-26 — Contract v0.3.0 (Stages of Readiness, Pos/Neg Fitness, Publish Gate, CC-30 Behaviour Seam)

Updated `CompositionContract.md`, `README.md`, and `skills/openusd-composition-contract/SKILL.md` from `0.2.16` to `0.3.0`:

- **§1 Purpose and scope:** Added **Horizontal composition governance vs. vertical domain blueprints** (positioning the contract as horizontal ownership/lifecycle governance alongside vertical blueprints such as Isaac 3.0, DSX, Kitchen Set, and ASWF `intent-vfx`) and the **Stages of Readiness** model (Stages 1–2 core/look, Stage 3 goal branches, Stage 4 package/prove, Stages 5–6 reserved seams).
- **CC-04 & CC-12:** Added explicit **positive and negative fitness** declarations (`PosModelPurpose` / `NegModelPurpose` or equivalent profile claims) and validation-honesty rules (attribute-presence checks do not establish type, unit, semantic, or runtime validity).
- **CC-27:** Added the **internal-vs-outward key publish gate** (internal PDM/CAD keys stay in the source system; only declared outward keys ship) and external **EU DPP** boundary (ESPR / `IDTA 02099-1` linked via outward IDs, never embedded as a USD layer).
- **§25 CC-30 (new):** Added the ownership seam for executable behaviour and control-loop bindings (`IDTA 02005` FMU/SSP, firmware, and Stage 5 I/O): type-level behaviour ≠ instance-level `.ssv`/I/O map ≠ system-level `.ssd`/fieldbus wiring, mapping ports to `PortsLyr` and outputs to `SimLyr`/`RuntimeLyr` under `CC-23`, while keeping concrete schemas (`UsdFMU`, `sim:*`, `GenICam`) in pinned domain profiles.
- **Skill sync:** Updated `SKILL.md` (`0.3.0`) with the new rules and `§25 CC-30` map entry. Ran `python tools/sync_composition_skill.py --install` (updated `references/CompositionContract.md` and `references/source.json` in-repo plus `SKILL.md`, `references/CompositionContract.md`, and `references/source.json` in `C:\Users\jhalu\.codex\skills\openusd-composition-contract`) and `python tools/sync_composition_skill.py --check --install` (`stale 0 file(s)` in both, `0.3.0`).
- **Remaining limitations:** Documentation/contract update only; no USD scenes, validators, FMU bindings, or Kit runtime tests were executed.

## 2026-10-12 — LayeredScene lock maps and coordinates

Jan requested repairing the stale authoring lock maps and checking environments
and world coordinates in `examples/01_LayeredScene`. Updated the saved
`omni_layer.locked` maps in nine roots: Lofted, Instanced, Instanced Rings,
Instanced Spiral, Instanced Wave, MotionGraphics, and the three Lofted asset
roots (CubeLofted, ConeLofted, DisplayPairLofted). The maps now enumerate every
persistent layer in each `LoadAll` dependency stack, locking all except that
entrypoint's Opinion layer. Each active Kit root remains outside the lock map per
CC-01.

Audited all 18 SceneROOT/AssetROOT entrypoints with usd-core 26.8 and `LoadAll`.
All 18 have valid Opinion targets, complete lock maps, Z-up and nominal
centimetre units (`metersPerUnit` approximately 0.01), and zero composition
errors. Each of the 12 SceneROOTs defaults to an identity `/World` and contains
top-level `/Environment` with the teaching ground, DomeLight and DistantLight.
The six reusable asset roots have no `/Environment`, as expected for asset
packages; the scene owns the environment. No USD coordinate/environment edits
were needed beyond lock metadata. `git diff --check` passed. The Kit viewport was
not launched, so visual lighting and later payload-load lock behavior remain
unverified. The skill guidance did not change; version 0.2.0 install sync updated
zero files and `--check --install` found zero stale files in the repository
package and personal installation.

## 2026-10-12 — Essentials coordinate and environment review

Jan requested aligning `examples/02_USDEssentials_Minimal` with the established
Omniverse scene conventions. Read the applicable contract/skill rules and opened
both scene entrypoints plus all four Cube/Cone asset entrypoints with usd-core
26.08 in LoadNone. All six declare Z-up and nominal `metersPerUnit = 0.01`; the
composed Cone declares axis Z. Both `SceneROOT_` stages compose `/Environment`
with ground, lights and scene presentation content. All six stages opened with
zero composition errors. The reported Y-up condition was not present in these
files, so no coordinate conversion was made. The Cube entrypoint environment
follow-up is recorded below.

Clarified coordinate and environment ownership in the example README. The profile
remains a centimetre-based introductory example, not SimReady metre-unit or general
production acceptance. Kit viewport/render behavior was not evaluated. Skill impact
review found no guidance change; contract and skill remain 0.2.0. Installed skill
refresh updated zero files, and the read-only synchronization check found zero
stale files in both the repository package and personal installation.

## 2026-10-12 — Cube direct-open environment

In response to Jan's correction that the two Cube asset entrypoints need an
environment when opened directly, added
`examples/02_USDEssentials_Minimal/010_ASS_USD/Envs/OmniverseStandard/Environment.usda`
and composed it as the weakest root sublayer in `AssetROOT_Cube.usda` and
`AssetROOT_Cube_ColorVariants.usda`. It provides the same Z-up teaching ground
and lighting with resource paths relative to the shared Envs folder. The
environment is a sibling of the `/Asset` default prim: USD readback confirms
both Cube files open with `/Environment`, while the two consumer SceneROOTs keep
their own environment and do not import the referenced asset's `/Environment`.
At that point Cone entrypoints remained without this direct-open preview layer;
the follow-up below supersedes that state. Updated the example README. The composition behavior was
inspected using usd-core 26.8 and `LoadNone`; no Kit viewport evaluation or tests
were requested. Skill review found no change to contract guidance; refresh and
verify its generated and installed copies before completion.

## 2026-10-12 — Cone direct-open environment

Jan requested the same behavior for `AssetROOT_Cone.usda` and
`AssetROOT_Cone_ColorVariants.usda`. Added the shared environment layer as the
weakest root sublayer in both Cone entrypoints and updated the README to describe
all four asset roots consistently. Verification with usd-core 26.8 and
`LoadNone` confirms all four asset entrypoints open with `/Environment`, all four
assets preserve the `/Asset` default prim, and both consumer scenes continue to
contain only their scene-owned environment (the referenced asset sibling is not
imported). All four asset and both scene stages open with zero composition
errors; shared environment textures resolve. No Kit viewport evaluation or tests
were requested. Skill guidance remains unaffected; `sync_composition_skill.py
--install` updated zero files and `--check --install` found zero stale files in
both the repository package and personal installation (version 0.2.0).

## 2026-10-12 — Fixed-material color distinction

Jan requested stronger color differentiation in the non-variant lesson. Added
Yellow and Green shader definitions to the shared Palette_v001 material library
and changed only the fixed scene MatLyr bindings: Cube → Yellow, Cone → Green.
The separate ColorVariants lesson and its asset-owned Red/Blue branches remain
unchanged. Updated both lesson READMEs, the example folder map and profile palette
inventory. USD readback with usd-core 26.8 and `LoadNone` confirms the fixed
scene's effective Cube/Yellow and Cone/Green bindings, and the ColorVariants
scene's Cube/Red and Cone/Blue bindings; both opened with zero composition
errors. Profile JSON parsed successfully. `git diff --check` passed. Composition
skill guidance is unaffected; version remains 0.2.0, install sync updated zero
files and `--check --install` found zero stale files in the repository package
and personal installation. No Kit viewport evaluation or tests were requested.

## 2026-10-12 — Essentials Opinion targets and saved layer locks

Jan requested the Opinion authoring target and locked persistent layers across
the Essentials package. Audited all six SceneROOT/AssetROOT entrypoints: each
already declared `cc:defaultAuthoring`, `cc:opinionLayer` and
`cc:lockPersistentLayers`, but lacked the saved per-layer `omni_layer.locked`
map (scene-root maps were empty; asset roots had no map). Added a complete map to
each entrypoint using its resolved `LoadNone` dependency stack: all 54 persistent
layer entries across the six roots are locked except each entrypoint's own
Opinion target. The active root is omitted and remains writable per CC-01's Kit
metadata exception. Updated the package README and profile to state this behavior.
USD readback confirms every map exactly matches each root's loaded persistent
layers, its Opinion path is the declared target and is unlocked, all other listed
layers are locked, and all six stages have zero composition errors. Profile JSON
parses. `git diff --check` passes. Skill guidance did not change; version 0.2.0
sync updated zero files and `--check --install` found zero stale files in the
repository and personal installation. Runtime Kit UI behavior was not tested.

## 2026-10-11 — Example source and TutorialBuilder copy relationship

Jan requested provenance and synchronization guidance in both repositories. Added
`examples/README.md` here to establish `examples/01_LayeredScene` and
`examples/02_USDEssentials_Minimal` as the canonical composition-arc examples in
this repository and identify the matching TutorialBuilder packages. Updated the
LearnMat index there to state that its packages are redundant teaching copies that
can drift, and that cross-repository reconciliation is manual. No USD scenes or
example profiles changed. This documentation does not create an automated sync
or change acceptance status.

Skill impact review: this records provenance and manual maintenance only; contract
0.2.0 and reusable skill guidance are unchanged. The installed skill refresh and
read-only synchronization check found zero updated and zero stale files in both
the repository package and personal installation. No tests were requested or run.

## 2026-10-11 — User-authorized commit and push scope

Jan requested committing and pushing the completed work on main: contract 0.2.0
and NVIDIA/identity evidence, the reusable composition skill and synchronization
workflow, and the LayeredScene Mermaid rendering fix. The selected set contains
16 files, enumerated with sizes before staging. Origin/main matched HEAD after
fetching; skill synchronization reported zero drift for the repository and the
personal installation. No additional rule or skill-guidance change was needed.

The pre-existing motion_graphics.json control edits, deletion of the Essentials
defaultscene.usda and untracked direct_root_kit.log are outside this commit scope
and remain local. Historical acceptance limits remain unchanged. Commit identity
and publication state are recorded by Git; no tests were run for this operation.

## 2026-10-11 — LayeredScene README Mermaid preview fix

Jan supplied a Markdown preview screenshot showing Mermaid 11.12.2's
`splitLineToFitWidth does not support newlines in the line` error and repeated
syntax-error panels. Updated all 15 inline Mermaid blocks in
`examples/01_LayeredScene/README.md` to use HTML labels at both root and flowchart
configuration scope. The MotionGraphics runtime feedback edge retains its arrow
toward ENTRY but is declared ENTRY-to-SRC to preserve root/layers/sources ordering.

Updated `tools/document_scene_graphs.py` to emit the same inline configuration and
feedback edge on regeneration. Existing reuse SVGs and their export configuration
were preserved. No USD scene or runtime adapter changed.

Actual document preview: rendered all 15 inline diagrams successfully with the
exact Mermaid 11.12.2 browser bundle; visually inspected the motion data-flow and
final MotionGraphics composition diagrams. Temporary SVG/PNG previews are outside
the repository. The user's VS Code preview was not directly controlled; reopening
it may be necessary to clear error panels from the previous failed render. No USD
acceptance tests or repository test suite ran.

Skill impact review: this fixes Markdown presentation and its generator; CC rules,
profiles and reusable skill guidance are unchanged. Contract and skill remain 0.2.0.
Refreshed the managed skill installation and checked synchronization with no drift.

## 2026-10-11 — Reusable composition skill and required synchronization

Jan requested a skill derived from the composition contract and an AGENTS.md rule
requiring skill maintenance when this repository changes, with matching versions.

Created `skills/openusd-composition-contract/SKILL.md` and `agents/openai.yaml` as
the maintained package. The skill routes tasks to the relevant CC sections and
preserves ownership/context rules, Opinion and host exceptions, conditional values,
instancing boundaries, imported packages, early ERP/PLM identity, composable bindings,
readiness evidence and authoring/deployment separation. Its normal discovery mode
is enabled by default. It adds guidance, not USD enforcement.

`tools/sync_composition_skill.py` derives the version from the main paper, generates
the full reference with portable companion links and records normalized source/file
hashes plus all 33 CC definitions in `references/source.json`. It supports read-only
`--check` and bounded `--install`; it preserves unrelated files and refuses to
overwrite a foreign or locally modified managed installation. Human review of
semantic skill changes remains required; regeneration cannot perform that review.

Installed the four package files in
`C:/Users/jan/.codex/skills/openusd-composition-contract` at version **0.2.0**, equal
to the contract. The source contract's requirements and version were unchanged by
this task. This host uses the `.codex/skills` catalog; `--skills-root` supports other
configured locations without editing application configuration.

AGENTS.md and WORKFLOW.md now require skill impact review on every repository change,
instruction updates where affected, reference/version refresh on every contract
edit, personal-installation sync and a recorded outcome. README documents invocation
and maintenance; DISCUSSION and SOURCES record the decision and packaging provenance.

Actual checks: skill-creator's static metadata validator passed; the sync helper's
read-only comparison found zero stale repository/installed files. Whitespace diff
review passed. No behavioral eval, USD test, scene repair, commit or publication was
performed. Prior unrelated edits and historical example evidence remain untouched.
Future contract changes must use this synchronization workflow; runtime and industrial
acceptance work remains as recorded below.

## 2026-10-11 — NVIDIA findings and early identity adopted in draft 0.2.0

Jan requested the NVIDIA architecture conclusion and nesting/performance explanation
in README.md with evidence links, and the remaining assessment in CompositionContract.md.
He additionally required stronger emphasis on stable unique identifiers, introduced
as early as possible from governing ERP/PLM or equivalent systems, and Composable Bindings.

Actual documentation changes:

- README now cites both VFI guides, explains modular authoring and deployment, and
  foregrounds early authoritative identity as a foundation of dependable digital twins.
- CompositionContract.md is draft 0.2.0 with existing CC-01–28 IDs preserved. Section 21
  records NVIDIA alignment, specific SimReady packaging/units/geometry gaps, robotics
  and industrial-schema requirements, evidence limits and a bounded industrial pilot.
  CC-12 adds versioned profile/results requirements; CC-24/25/26 distinguish maintained
  authoring conventions from traceable generated target packages and measured deployment.
- CC-27 requires identity at intake/first authoring, authority and uniqueness scope,
  separate type/occurrence/physical-instance identity, repeated-import continuity,
  controlled local allocation when external identity is absent, and reconciliation.
  CC-28 resolves bindings through those identities and blocks unresolved affected targets.
  Direct links to Aaron Luk's draft and the Composable Bindings PDF accompany the policy.
- DISCUSSION.md records the adopted decisions; ROADMAP.md reflects early identity,
  the industrial pilot and deployment work; SOURCES.md records the review boundaries.
  A stale README starter-guide anchor discovered during link review was corrected.

Documentation review covered local Markdown destinations/heading anchors, unchanged
CC rule definitions and whitespace diffs. No scene changes, generator execution,
validator, runtime acceptance or test suite were part of this documentation update.
Existing motion-control edits, deleted Essentials source and untracked Kit log were
preserved. No sibling repository edits, commit, push or publication occurred.

The earlier assessment below remains historical evidence; its recommended policies
are now adopted only to the extent specified in the 0.2.0 text. Existing 0.1.1 sample
profiles, starter copies, inventories and recorded hashes retain their original
baseline and have not acquired 0.2.0 acceptance. Remaining work: define machine-readable
identity/profile/result schemas, preserve source IDs in fixtures, implement binding
resolution and validation, then evaluate the proposed industrial/deployment pilot
under a separate implementation or verification request.

## 2026-10-11 — NVIDIA industrial twin and robotics alignment review

Jan requested a repository assessment against NVIDIA guidance, using the executive
summary links in USD_GoodStart/WIP_Docs/LAYER_ORDER_REFERENCES_RESEARCH.md (1.12.0).
Reviewed the current CC text, entry docs, roadmap, tooling requirements, example
profile, selected asset/layer sources and existing evidence limitations. Project
README is labelled 0.2.0; the contract and example profile remain 0.1.1, and the
profile's rule range stops at CC-26 although the prose includes CC-27/28.

Assessment: recursive ownership, public interfaces, preservation of imported
packages, conditional authoring and separate asset/assembly acceptance provide a
credible composition foundation. Universal readiness and NVIDIA conformance are
not demonstrated. Recommendations below are review findings, not adopted changes
to CC rules or authorization to implement a migration.

Followed the research's public NVIDIA routes: Isaac Asset Structure, SimReady
Foundation, DSX and its Generic CDU source, and VFI. The supplied Isaac 6.0.1 URL
was inaccessible through the web tool; used the accessible official
[6.0.0 asset structure page](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/robot_setup/asset_structure.html)
and its tuning tutorial. SimReady requirement comparisons use the accessible
[2026.08.0 documentation](https://nvidia.github.io/simready-foundation/2026.08.0/),
including FET_001_STANDARD 1.0.1, Robot-Body, ISA.001, RV.011, NP.002/003/005,
non-visual materials and AIF-Entity. These are retrieved documentation baselines,
not installed or executed validator versions. Robot-Body documentation itself
notes a composition-document/validator naming disagreement; pin the actual
manifests and implementation before any conformance decision.

Concrete findings and proposed next work:

- Example Cube/Cone assets and SceneROOT_Example use approximately 0.01 metres
  per unit. The selected minimal SimReady feature requires UN.007 (1.0), and
  VG.MESH.001 requires mesh geometry; the asset examples use native Cube/Cone.
  These are demonstrated data differences against selected requirements, not a
  validator execution or a defect in their declared teaching scope. Use a
  separate simulation publication profile with deliberate dimensional conversion.
- CC-25 preserves incoming NVIDIA packages appropriately. For locally authored
  outgoing assets, explicitly resolve CC-26 naming/layout and role conventions
  against selected packaging features. NP.005 defines a particular asset folder
  layout; ISA.001 selects base-layer arcs/layouts. Our generic layer layout does
  not itself establish compliance. Keep authoring and delivery contracts distinct.
- CC-12/24/25 already require readiness evidence. Materialize the checklist into
  versioned profiles, selected upstream requirement/feature IDs, supported
  configurations and per-requirement results. No general inspector or SimReady
  validation integration exists; PhysicsLyr_Starter is an empty authoring slot.
- Define robotics acceptance for placement/attachment frames, articulation and
  collision behavior, units/mass/time, runtime isolation, sensors and applicable
  semantic/non-visual materials. CC-05b/21/23 provide ownership boundaries; their
  implementation and composed runtime behavior require a real robot fixture.
- DSX Properties/Ports/Connections roles can carry domain data, but domain schemas
  and consumer behavior remain unspecified. AIF-Entity versions even differ in
  connection-point representation; preserve the selected version explicitly.
- Add a generated deployment contract under CC-24, with source/output mapping,
  preserved composition behavior and measured cold/warm load, memory and runtime
  performance. [VFI deployment guidance](https://docs.omniverse.nvidia.com/vfi/latest/guide/asset-structure-optimizations-and-tradeoffs.html)
  distinguishes modular authoring from runtime packaging. Existing instance counts
  are not a factory-scale benchmark.
- CC-27/28 specify identity/binding continuity, but example occurrence IDs and the
  mock MoGraph adapter do not demonstrate industrial integration. Include repeated
  assemblies, rename/reparent, source updates and binding invalidation in acceptance.

Proposed bounded pilot: one pinned robot plus gripper/sensor/fixture, two independently
configured occurrences, a reusable workcell repeated in a line, and a small DSX/AIF
equipment case for a second domain. Pin target runtimes and profiles first. Evaluate
asset rules and composed behavior separately, including change impact and generated
deployment equivalence. Define measurable tolerances and performance budgets before
running. This pilot remains proposed.

Actual inspection: read-only Usd.Stage/Sdf-backed opening of Cube, Cone and
SceneROOT_Example with usd-core 26.8, LoadNone, saved default selections. All three
reported zero composition errors; metrics and geometry types are recorded with 28
input hashes in [the inventory](evidence/nvidia_alignment_inventory_2026-10-11.json).
This does not cover renderer resources, variants, physics, persistence or throughput.
No SimReady validator, Isaac/Kit runtime, benchmark or test suite ran. GoodStart
authority lookup searched spec, manual and full for `instancing` and `metersPerUnit`;
matches establish occurrence, with the physics units discussion supporting explicit
conversion. No formal universal layer-order definition or absence claim was inferred.

Only this review record and its JSON evidence were added. Existing README, motion
controls, deleted Essentials source and untracked Kit log changes were preserved.
No scene repair, contract revision, sibling-repository edit, commit or push.

## 2026-10-11 - repository identity renamed

GitHub repository rename completed through authenticated gh CLI:
jph2/OpenUSD_Composition_Contracts -> jph2/OpenUSD_GoodStart_CompositionContract.
Verified GitHub reports the new public repository URL. Local origin fetch/push
URLs now point to the new slug; fetch completed and main tracks origin/main.
Renamed authoritative document to CompositionContract.md and updated active
repo/docs/scripts/archive references and display titles. Starter ZIP now contains
_contracts/reference/CompositionContract.md and refreshed inventory. Historical
evidence retains the name in effect when captured.

Jan manually renamed the local checkout to
E:/SynologyDrive/9999_LocalRepo/OpenUSD_GoodStart_CompositionContract and reopened
it here. Verified that the new path exists, the old path is absent, the Git root
resolves to the new directory, and origin fetch/push both use the renamed GitHub
repository. No commit/push of accumulated working-tree changes was requested.


## 2026-10-11 - naming convention made explicit in CC-26

Documented exact class-directory names and singular _LYR under existing CC-26,
including canonical 040_DATA_LYR and 050_REVIEW_LYR. Clarified recursive scope,
unchanged role filenames, explicit sublayer strength, coordinated path/metadata
updates, and imported/historical evidence exceptions. Updated project structure,
root README and both example guides. Synced shipped Markdown and ZIP inventory.
Documentation/package update only; no new scene edits or tests. Prior retained
legacy DATA folder exception remains recorded below. No commit/push requested.


## 2026-10-11 — DATA and REVIEW folder naming standardized

Adopted 040_DATA_LYR and 050_REVIEW_LYR throughout active contract/layout docs,
scene/asset roots, profiles, workflow scripts, generators and diagram labels.
Renamed role directories in both examples and nested asset packages; Essentials
scene-level directories had already been renamed by the user. Updated starter ZIP
entry names and text references and regenerated its hash inventory. Existing
archived motion control values preserved; local user controls copied intact.
Historical reports/raw logs and older STATE entries retain their original paths.

Exception: Windows denied renaming examples/01_LayeredScene/040_DATA_LYRs.
Automatic approval review blocked the follow-up move/remove command (no specific
reason supplied beyond policy). Copied its contents to 040_DATA_LYR instead;
all current scene/script references use the new directory. The old directory is
retained as a redundant copy; starter builder explicitly excludes it. Remove it
later after releasing its lock, with user authorization. Reload open Kit scenes
and rerun helpers before editing so in-memory stages stop using old paths.
No tests or Kit acceptance executed. No commit or push requested.


## 2026-10-11 — Essentials uses supplied Omniverse default scene

User renamed the package to examples/02_USDEssentials_Minimal and supplied
its defaultscene.usda. Rebuilt both SceneROOTs by copying that baseline's
root specs/metadata and merging each lesson's direct sublayer list plus Opinion
policy. No nested defaultscene sublayer/reference. Environment, ground, lights,
render settings and viewport-camera settings retained under CC-01. Original
source file unchanged. HDR/grid texture copied from its referenced Kit template
resources into the package and root asset paths made relative; OmniPBR.mdl still
requires Omniverse's shader search path. Role layers and Opinions preserved.
Builder now uses this template on future regeneration and supports --roots-only.
Updated new-location links, READMEs/diagrams/profile and portable starter ZIP.
Unrelated motion controls and raw Kit log remain untouched. USD parsing/export
performed during authoring; no tests or Kit viewport acceptance performed.
No commit/push requested.


## 2026-10-11 — Essentials rebuilt at standalone location

User moved the teaching package to examples/USDEssentials_Minimal and requested
contract-aligned structure. Replaced legacy Assets/Layers with numbered role
categories, recursive Cube/Cone packages and AssetROOT entrypoints. Plain and
ColorVariants asset roots share GeoLyr/TransLyr; only color roots compose asset
MatLyr/VariLyr. Scene roots directly compose sibling roles and independent
Opinions; GeoLyr remains weakest. Stage metrics are Z-up/cm/60 fps. Scene
placement uses occurrence parents; intrinsic centering belongs to asset TransLyr.
Reserved SOURCE/SIM/RUNTIME/DATA categories contain notes, no empty USD roles.

Added portable Kit launcher and existing session_defaults helper, ownership/stack
profile, two updated teaching guides and diagrams, and bounded USD author
tools/build_essentials.py (explicit replacement flag, existing Opinions retained).
Updated larger example links, contract teaching profile and project structure.
Starter builder now includes sibling Essentials as a portable subpackage and
rewrites its README links. Refreshed archive Essentials/docs/inventory selectively
so unrelated user motion_graphics.json changes are not silently packaged.
Legacy moved files were removed only after comparing their bytes with HEAD.
TutorialBuilder and PowerPoint were not changed.

Actual readback with usd-core 26.8: both roots load with Z/cm/60 fps; each composes
one Cube and one Cone with resolved Red/Blue bindings at the intended sites.
USDA parsed during authoring; git diff --check clean. No test suite, variant sweep,
Mermaid rendering or Kit UI/viewport acceptance ran. Opinion helper behavior is
reused, not newly observed in this package. No commit/push requested this turn.
Unrelated motion JSON edit and harness/evidence/direct_root_kit.log remain intact.


## 2026-10-11 — second Essentials lesson: color variants

Added SceneROOT_USDEssentials_ColorVariants under USDEssentials_Minimal with
independent asset-owned Color=Red/Blue choices. Two lightweight interfaces reuse
the original Cube/Cone geometry and common asset Mat/Vari layers referencing the
original palette. Scene Geo/Vari files reuse existing placement. The original
scene's fixed binding layer is excluded only from the new root. Added a tutorial,
Mermaid diagram, main README navigation and explicit teaching-profile exceptions.
Read back all four color combinations with usd-core 26.8 in a temporary Session;
resolved material paths matched each selection. No files saved by read-back and
no Kit viewport inspection. Updated ZIP documentation, new files and inventory;
unrelated local motion controls and shipped settings preserved. The subsequent
user request authorizes committing and pushing this lesson and its package.


## 2026-10-11 — README Mermaid rendering repairs

Replaced invalid labeled reverse arrows in all generated scene diagrams with
consumer-to-dependency arrows, retaining the root/layers/sources layout intent.
Renamed the reserved-looking root style class to ccRoot; MotionGraphics namespace
styles now have unique motion prefixes and explicitly unfilled connectors.
Consolidated its six long VariLyr selection arrows into one labeled site-control
edge and increased spacing. Updated the generator and README arrow legend.
All 16 README Mermaid blocks rendered successfully with the cached Mermaid CLI;
inspected the namespace PNG and confirmed the oversized filled shapes are gone.
GitHub's deployed renderer was not directly exercised. Updated the starter ZIP
README and inventory only, preserving other packaged contents and new local
motion-control edits. No USD scene/runtime changes.


## 2026-10-11 — remaining tracked changes prepared for publication

Retained the user-edited MotionGraphics controls and rebuilt the starter ZIP
from the current example folder so its controls and documentation agree with
the repository. Included the earlier comparative-research handoff note in this
repository; the research paper itself remains in the separate USD_GoodStart
checkout. The generated direct_root_kit.log remains local and untracked.
Packaging and diff checks only; no new Kit execution or runtime acceptance.


## 2026-10-11 — USD Essentials minimal teaching scene copied here

Added the self-contained TutorialBuilder USDEssentials_Minimal scene under
examples/01_LayeredScene, preserving all seven USDA files byte-for-byte. Added
README navigation, a composition Mermaid and opening/editing walkthrough, plus
a declared teaching profile in CompositionContract.md. Explicitly documents
Y-up/24 fps, manual edit targets, no automatic locks or Opinion layer, and the
simplified Assets/Layers folders. The tutorial source and slides are untouched.
Updated the portable ZIP and its inventory with these files and documentation;
other packaged bytes, including shipped motion controls, were preserved.
Source-copy and ZIP byte/dependency checks plus diff review performed; no Kit
execution, rendering or USD acceptance tests. Prepared a scoped commit excluding
the existing motion-control edits, Kit log and earlier research state note.


## 2026-10-11 — comparative composition research updated

Updated the existing local draft in `USD_GoodStart/WIP_Docs/LAYER_ORDER_REFERENCES_RESEARCH.md`
from its pre-existing uncommitted 1.10.0 draft to 1.11.0, preserving the 1.10.0
profiles/composition-contracts edits. Added Section 21 with a quick comparison table
for the locally inspected Kitchen Set, NVIDIA DSX, Isaac Sim Asset Structure 3.0,
and the OpenUSD GoodStart Composition Contract project/sample set labelled 0.2.0. The table
compares scope, composition center, specialization/benefit, and fit/boundary; the
follow-up explains how the patterns can compose instead of treating them as rival
universal structures.

Important version finding: the Composition Contracts project README says 0.2.0,
while `CompositionContract.md` still labels its normative working text 0.1.1.
The research therefore describes 0.2.0 as the current project/example state, not
as a released 0.2.0 contract specification. Kitchen evidence is attributed to a
bounded read-only local audit (425 reference sites, 76 packages, 425 instanceable
sites, 114 prototypes; stage layer counts 230 LoadAll / 78 LoadNone including the
anonymous session layer). Explicitly states these are not performance benchmarks.
The local MotionGraphics and general conformance work remain under development.

Reviewed official NVIDIA DSX SimReady asset-journey and system-architecture pages;
the Asset Structure 3.0 section already links and analyzes NVIDIA's published
robot-package guidance. Checks: `git diff --check` on the research paper and
targeted `rg` inspection of version/section routes. No USD, Kit, benchmark, test,
or validator ran. No commit/push. The target GoodStart checkout already had an
uncommitted paper edit to 1.10.0 and an unrelated untracked `_Generated_Test/`;
both were preserved, and only the requested paper was edited there.

## 2026-10-11 — README version label updated

Updated the repository README project version from 0.1.1 to 0.2.0, including
the Mermaid diagram title. Kept the `Composition_Starter_0.1.1` package path
unchanged because it identifies the existing starter bundle, not the project
version. No scene or package contents changed; no tests or USD validation ran.

## 2026-10-11 — MotionGraphics marked as under-development proof of concept

Jan reports that MotionGraphics remained visually inactive after the runtime and
read-back changes, then began working after restarting Kit and reloading the
scene. This is evidence that a manual lifecycle reset restored the visible
result in that session; it does not identify the cause or prove automatic
refresh/rebind behavior.

Expanded the sample README with three Mermaid diagrams and an implementation
walkthrough: local JSON mock input versus future publishers; DATA declaration;
shared validation/evaluation model; Kit watcher/panel/timeline; direct root
sublayers and PointInstancer namespace; saved AnimLyr fallback; temporary
anonymous Session overlay and its five arrays; USD-to-Fabric-to-renderer path;
stop/reload lifecycle and current stale-viewport boundary. Marked the sample as
an under-development proof of concept in both the sample and repository READMEs.
Updated the machine-readable profile with the reload observation and clarified
that JSON is a local file, not a server/live connector.

No scene or runtime implementation changed. Rebuilt the portable starter ZIP
(173 files), then read back its README and MotionGraphics profile: three or more
Mermaid diagrams, proof-of-concept status, mock-source description and reload
observation are present and the packaged profile matches the source JSON. No
tests or Kit execution ran. Resume with automatic viewport refresh/rebind still
open; this documentation and package update does not fix it.

## 2026-10-11 — Live arrays reach Fabric; renderer-specific safeguard added

The newest attached auto-diagnostic has six playback snapshots: timeline seconds
advance, sampled USD `positions` change, `positions_time_varying=true`, and Fabric
`positions` match USD and change at each sample. The viewport remains bound to the
same stage with updates enabled and no freeze frame. The user's image is still
visually static. This localizes the remaining failure after USD-to-Fabric value
sync; position authoring is not the current suspect. The Kit log identifies the
host as Kit 110.3.2, FSD enabled, with `usdrt.scenegraph` 7.6.3.

NVIDIA Kit 110.3 release notes document an FSD defect where scene-partitioned
instanced prim transforms could remain visually stationary while Fabric world
transforms were correct (OMPE-104540). The MotionGraphics USD does not author
`primvars:omni:scenePartition`; RTX scene partitioning is disabled by default, so
the user's effective app setting was not established by the prior diagnostic.
NVIDIA's release notes mark the cited defect fixed in Kit 110.3, while the user's
installed extensions identify as 110.3.2; this match alone therefore does not
establish that the older defect is present in their build.
Added that setting to playback read-back. The helper now temporarily disables
`/renderer/scenePartitioning/enabled` only when the host reports it true, and
restores true on controller detach; it does not edit the app config or scene.
This is a targeted compatibility guard, not yet confirmed as the cause/fix.

README and source provenance updated; portable starter ZIP rebuilt. No tests or
Kit execution ran here. Next: rerun the main MotionGraphics bootstrap, inspect
the panel/log for the scene-partitioning warning and visible playback. If it was
already disabled and the render is still static, the next decisive A/B is to
disable Fabric Scene Delegate in the app's Rendering preferences and reopen the
scene, comparing OmniHydra rendering. Do not change scene geometry or writer
again until that renderer comparison is known.

## 2026-10-11 — Paused read-back received; live writer now uses time samples

User supplied three diagnostics with playing=false, seconds=3.3666667 (frame
202), updates=1. All three sampled positions match between runtime default,
composed USD and Fabric; viewport uses the same stage, updates=true and
freeze_frame=false. Log confirms Play at 22:04:04Z occurred AFTER diagnostics
at 22:03:55Z, followed by advancing time/counters; later Pause was explicit.
This proves a paused pose reached Fabric, not dynamic propagation or rendering.
Requested a viewport/panel screenshot during Play; none received at edit time.

Changed live writer from default replacement to a rolling two-sample window at
current time and one stage time code ahead, evaluated with identical accepted
controls. Set overlay timeCodesPerSecond to stage rate; prune old samples within
the change block. Same five arrays, anonymous layer, precedence and cleanup;
no scene/control files or renderer settings changed. This makes the live arrays
explicitly time-varying for imaging; it is a candidate playback repair, not a
proven explanation for the earlier static image. It evaluates twice per update;
throughput and shutter-time behavior outside the narrow window remain unmeasured.

Controller loads the diagnostic from current source and runs it on attach/Play.
It waits up to 60 seconds for three advancing playback snapshots, reports
time-varying state/sample times, and exposes USD/Fabric position-change results
in a separate panel label. Paused captures no longer stand in for moving data.
Tasks cancel on detach/reconnect; standalone diagnostic remains read-only.
README, runtime note, machine profile, source evidence and ZIP updated. No tests
or new Kit execution ran by the agent. Next: rerun MAIN motion_graphics.py (not
the diagnostic), press Play and leave running. Inspect automatic report and
viewport. Actual resolution remains pending; do not call this confirmed fixed.

## 2026-10-11 — Timeline and writer active; visible motion still unresolved

User confirms Play/Pause work but there is no animation or error. Read the live
Kit log: 21:53:46–21:54:59Z reports advancing seconds and runtime update counts,
successful Reconnect and accepted JSON, without masking/visibility warnings.
The context timeline is the default empty-name timeline. This does not prove
the values change in composed USD or that rendering consumes them. The earlier
timeline-binding improvement did not resolve the reported symptom.

Added `_workflows/kit/diagnose_motion_graphics.py`: three read-only snapshots
0.37 seconds apart, logging selected positions from the controller's layer,
composed USD and an already-present Fabric prim, plus layer sources and viewport
stage/time/updates/freeze state. It does not force synchronization, mutate scene
or render settings, change playback or write report files. Requested that Jan
run it once while playing; the output can be read from the existing Kit log.
No response or diagnostic output received at this update. No speculative
render-setting changes or motion-writer changes applied. README and ZIP include
the diagnostic. No tests or Kit execution ran by the agent.

Read installed USDRT 7.6.3 FSD comparison/known-issues and viewport 110.0.0 API.
FSD normally synchronizes USD before rendering; general documentation of array
diffing limitations is not proof of this fault. Next: inspect the three live
reports, then repair the specific failed boundary. Do not claim animation fixed
based on counters alone or switch render delegates without evidence.

## 2026-10-10 — Visible panel with apparently inactive playback

User reports Play has no visible effect or errors although widgets work. Existing
log through 21:43:29Z shows successful restart after cleanup, stage attachment,
accepted valid JSON and subsequent saves. Current controls are the visible-wave
preset (live=true, strength=1, amplitude=600, wavelength=1800, speed=0.5). These
establish input connectivity, not timeline advancement or composed motion. Asked
for panel status/screenshot; no answer yet at implementation time. Current live
timeline state and masking opinions have not been inspected directly.

Replaced global-default timeline use with UsdContext.get_timeline/name (installed
omni.usd 1.18.0 API). Play/Pause now have explicit controller callbacks, logging,
readiness/range/director checks and visible failures. Play uses stage time-code
range and enables auto advancement if disabled, retaining/restoring its prior
state on detach. Changed callbacks so cancelled tasks from Reconnect cannot
detach the new run. Reconnect restarts only this controller, discards panel draft,
reloads saved controls and recreates its anonymous overlay; no other scene
layers are unmuted or edited.

Added a separate half-second runtime status with live/baked, playing/paused,
seconds and output-update count. It diagnoses stalled clocks, detached/muted
overlay, missing/invisible PointInstancer and stronger authored opinions for the
five controlled arrays. Diagnostic errors are isolated from the motion writer;
state changes and Play clicks are logged. Input status remains separate.

README/profile/source evidence and portable ZIP updated. No saved controls or USD
scene files modified by this repair. No tests or live Kit execution ran. Context
timeline binding fixes a real implementation weakness, but a different timeline
has not been proven to be the cause in the user's current session. Next evidence:
rerun bootstrap, Play, inspect advancing seconds/update count and any named
blocking opinion in the panel. Actual playback resolution is still unconfirmed.

## 2026-10-10 — Restart cleanup after expired USD layer handles

User reports the panel ran nicely before an ArgumentError in old
session_defaults.restore at 21:31:03Z. Existing Kit log confirms panel opening
at 21:27:03/21:27:40Z, repeated successful DATA JSON saves/acceptance through
21:30:01Z, then layer muteness changes before the failed restart. The failure
calls SetPermissionToEdit on a saved Sdf layer handle; an expired handle is
consistent with this trace and the composition changes. No direct live-object
inspection was performed. Panel startup/control-save evidence is now recorded;
this is not full rendering or lifecycle acceptance.

Updated both session_defaults.py copies: capture identifier, instance handle and
original permission; registry-find the same surviving instance for restoration;
skip expired/replaced handles without opening files. Consume cleanup records
before processing, isolate/log each restore failure and continue UI-setting
restoration. Stop is repeatable, subscriptions/tasks are released, and stopped
helpers cannot reschedule. Crucially, bootstrap invokes the new stop_helper on
the previous object rather than its old stop/restore methods, supporting the
already-running helper's legacy two-field permission records. Motion bootstrap
now runs authoring-helper recovery before stopping the prior motion controller.

README/profile/project structure and source evidence updated; starter ZIP rebuilt.
Control values, scene USD files and installed Kit code unchanged. Read-only
inspection and source edits only; no tests or Kit script execution ran. User
must rerun the same bootstrap. Cleanup after muting/unloading, scene changes and
subsequent reruns still needs observation in the running Kit instance.

## 2026-10-10 — Panel startup loaded an outdated motion model

User's Kit traceback at 21:25:21Z reports missing cc_motion_model.control_hints
in panel construction. The function exists in the current core source. Read-only
inspection found the Kit/Python 3.12 core pyc still dated 20:59 local, predating
the panel changes, while the newer authoring runtime's pyc was updated. Installed
Kit kernel stat_cache.py patches importlib's file-stat lookup with a cache whose
refresh is explicit. This supports a stale import-cache explanation; no live
module introspection or cache-invalidation experiment was performed.

Changed the bootstrap's two fixed local helper loads to read source bytes and
compile into fresh ModuleType namespaces. This bypasses loader/pyc/stat caching
without changing global import hooks, sys.modules, installed files or caches.
Startup logs the source path/hash and checks required model functions/attributes
before stopping the previous controller or creating the panel. Panel construction
now releases partially built UI on errors; stop is idempotent for repeated runs.
README updated and starter ZIP rebuilt. Control JSON and scene assets unchanged.
No tests or Kit execution ran; user must rerun the same runpy bootstrap once.
Panel display and interactions remain pending acceptance in the running Kit app.

## 2026-10-10 — Ranges beside controls and visible native Kit panel

User asked for ranges/comments, understandable rejection reasons and the missing
Script Editor UI. Added optional `_comment_<control>` strings immediately above
each JSON value, with units, limits and useful examples. The shared core owns
these hints, validation and the IDE schema; annotation strings are excluded from
evaluation. Existing plain controls remain supported. Syntax errors now include
nearby text as well as line/column. A single invalid value still rejects input.

Added `_workflows/kit/motion_graphics_panel.py`: Motion Graphics Controls opens
with the existing bootstrap, with bounded sliders, choice lists, explanations,
persistent accepted/rejected/draft states, Apply & Save JSON, Reload JSON,
Visible wave preset and Play/Pause. Panel edits wait for explicit Apply; saves
validate, detect stale disk revisions, preserve original bytes under ignored
motion_graphics/panel_save_* and atomically replace only the DATA JSON. Reload
discards a draft for valid disk values; invalid disk input can be repaired from
the displayed controls with an explicit Save and backup. No USD bake/save is
performed. Controller owns the window/listeners and releases them on rerun/stop;
stage changes rebind it. A dispatched disk save finishes for its original path
even if the scene closes, without later UI/USD callbacks into that scene.

Fresh input was valid JSON but speed_hz=500. Changed only that control to 0.5;
preserved spacing=100, wavelength=111 and all other numeric/choice values.
Original bytes are under panel_save_08df78fbdb584444865e97742fba582e. The existing
writer validated the candidate as part of applying this repair; no tests or
rebake ran. Short wavelength relative to spacing may still look irregular; the
panel's Visible wave preset offers an explicit alternative.

Updated scene guide, project structure, workflow notes, motion profile and source
evidence. Starter ZIP is rebuilt from these files. Inspected installed omni.ui
3.3.1 and timeline 1.1.0 APIs; did not execute the new panel or visually verify
playback in Kit. User must rerun the bootstrap once to replace their old in-memory
controller: it cannot read the new comment fields or show the panel. UI, closing,
reload, external-edit conflicts and root-save acceptance remain pending in Kit.
No commit/push or installed application modifications.

## 2026-10-10 — Kit root save compatibility and more visible motion

User supplied SETTINGS_SAVING exceptions: root customLayerData/cameraSettings
writes failed because our helper hard-locked the root. Inspected installed Layers
2.7.2, Widget Layers 1.9.3 and Viewport 110.0.0 source; the active Kit traceback
reports USD 0.25.11.kit.5. Updated both session_defaults.py copies to keep the
active root API-writable while protecting other persistent work/source layers and
retaining Opinion authoring. Record/restore prior permissions on teardown. This
is a host exception, not metadata-only write protection. CC-01, diagrams' lock
label, profiles/expected text, generator text, READMEs, PROJECT_STRUCTURE and the
decision record now say so. No installed code, root USD files or geometry changed.
The running helper needs one rerun; updated settings-save behavior is unverified.

User also reported little visible reaction. Latest JSON had broken layout and
missing commas, wavelength_cm=6 outside limits, and amplitude_cm=20. Repaired it
and installed an explicit visible rings preset: amplitude 600 cm, wavelength
1800 cm, speed 0.5 Hz, base scale 1, scale wave 0.8, tilt 60 degrees, spin 45 deg/s,
falloff radius 12000 cm; retained spacing 200 and other values. Original bytes and
changes retained under ignored motion_graphics/visible_preset_fef36514b0364d2fa11ba6ddbfa8449c.
Candidate was parsed/validated as part of authoring. Existing Kit log at 21:05:31Z
confirms accepted controls and recovered input. No visual playback inspection,
tests or bake ran. README distinguishes JSON edits in the IDE from the one-time
Python bootstrap in Kit and explains falloff. Portable ZIP refreshed with the
current helper/docs/controls; saved animation still reflects its original bake.

## 2026-10-10 — Corrected latest live control edit

After repeated watcher rejections and the interrupted turn, inspected the latest
file rather than replaying the old repair. spacing_cm was already 160 and speed_hz
already 1; the remaining issues were a missing comma after spacing_cm and
scale_wave=8. Added the comma and changed scale_wave to 0.8, preserving all other
values. Parsed and validated the candidate as part of the repair before atomic
replacement. Original bytes retained in ignored motion_graphics/repair_cde856268d004bc696f86f73bd560e49.
No USD edits, tests or rebake. This repairs the active local control file, not the
previously shipped preset. Existing Kit log records "accepted saved JSON controls"
and "control input recovered" at 20:58:13Z after this repair. Live input acceptance
is therefore observed; viewport response was not visually inspected.

## 2026-10-10 — Live watcher reports a new malformed save

User supplied the running helper's JSON syntax warning at 18:59:35Z; this confirms
the watcher is now active, not viewport correctness. Inspected current controls:
missing commas after spacing_cm=5000 and speed_hz=2000. Added only those commas,
retaining every control value and a prior-byte backup under the ignored motion
repair folder. JSON parses after the repair. Range validation will still reject
spacing_cm=5000 (50–500), speed_hz=2000 (−2–2), and scale_wave=22 (0–0.9).
These newly chosen values were preserved for user correction rather than silently
normalized again. No tests, USD edits or archive refresh; the shipped preset was
left with its previously valid controls. Live viewport response remains unverified.

## 2026-10-10 — JSON changes appeared ineffective

User reported editing motion_graphics.json without a scene response. Read the
saved JSON, running Kit command line and its existing direct_root_kit.log. Kit
loaded SceneROOT_MotionGraphics at 18:47:30Z, but this process was launched with
session_defaults.py only; there were no CC motion startup/accepted-input messages.
It was displaying the bake without the live adapter. The JSON also had an
unterminated swirl string, missing speed comma and four unsupported values.

Repaired syntax and normalized those four fields to their declared maxima:
strength 10→1, spacing_cm 1160→500, speed_hz 22→2, color_cycle_hz 11.375→2.
Preserved other controls, including swirl/noise/spin edits. Exact original bytes
and field-change record retained under ignored _pipeline_reports/motion_graphics/
repair_d452904c10b948179c0b7f5ee41cd8ae. The repair invokes the existing validator
before writing; no test suite or Kit playback check ran. Runtime still rejects
out-of-range saves rather than automatically clamping user input.

Added syntax line/column and aggregated numeric diagnostics. Kit adapter now
posts optional host notifications for accepted/rejected JSON and runtime/watcher
failures; inspected installed notification_manager 1.0.16's public API. README
includes one-time runpy activation in the already-open scene, required success
messages and common range/syntax pitfalls. No script was injected into the running
Kit process, no new Kit process launched, and no USD layer saved. Activation in
the user's existing window remains the next step. Refreshed the portable ZIP;
notifications and live playback remain application acceptance work.

## 2026-10-10 — Animated cloner and live JSON controls

Added independent `SceneROOT_MotionGraphics.usda`: one PointInstancer, 1024 fixed
IDs (32 x 32), six Cube/Cone × Red/Blue/Yellow prototypes with Size=Normal. Uses
existing lofted sources and materials; no Kitchen content copied. Root retains
the standard cm/Z-up/identity-World baseline and directly lists its own Opinion,
DATA, Anim, Cam, Trans, Vari and Geo roles. DATA declares the local JSON input and
cloner target. BASE AnimLyr_MotionGraphics.usdc stores 241 samples over 0–480 at
60 time codes/s (eight seconds). Whole-cloner placement remains in TransLyr;
CamLyr supplies /World/MotionOverview. No prior scenes were replaced.

Portable motion_graphics_core.py supplies validated controls and deterministic
grid/rings/spiral, plane/radial/swirl waves, scale, tilt/spin, noise, falloff and
colour cycling. Controls sit at the top of DATA/Controls/motion_graphics.json;
adjacent JSON Schema provides ranges for IDEs. Fixed IDs/topology remain stable.
build_motion_graphics.py defaults to a plan; --apply creates only new named files.
--rebake changes only the clip, retaining prior bytes, exact input and provenance
with stale-input/output checks and atomic single-file replacement. Backup records
are ignored by Git and excluded from packaging. Rebaking was not exercised.

Launcher option MotionGraphics activates the existing Opinion/lock helper and a
new opt-in Kit controller. The latter uses timeline seconds, asynchronously reads
JSON about every 250 ms, and writes the five declared arrays into its own anonymous
RUNTIME sublayer of Session on Kit's update thread. It does not save files or change
the user's edit target. Invalid input holds the last valid controls; before any
valid input the bake remains visible. live_preview=false removes the overlay.
Stage close/replacement, rerun and explicit stop release owned tasks/layers. No UI
panel was built: Jan's follow-up asked whether script-created omni.ui panels are
possible; explained that they are, with explicit lifetime/cleanup, and that the
same model can support a later panel or packaged extension.

Added CC-05d, motion profile, README instructions/ownership table and the twelfth
scene's Mermaid/SVG diagrams. Updated project structure and launcher. Authoring
ran with usd-core 26.8; an Sdf constructor keyword error was fixed before outputs
were written. References are authored as Sdf specs to avoid anonymous-layer path
resolution warnings. Documentation extraction opened saved stages at LoadAll;
Mermaid CLI rendered 12 reuse SVGs. No tests, Kit launch/playback, live reload,
renderer/camera/lock acceptance or performance measurements ran. These remain
required application acceptance, including interruption and malformed-input cases.
The 4.94 MB clip uses USDC to keep sample storage manageable. No installed Kit
files changed, no commits or pushes. Rebuilt portable ZIP with 171 files, including
controls/schema, bake, runtime helper, source model, updated guide and diagrams.

## Standalone SVG label compatibility

Jan reported missing text when opening the full-size SVG despite visible inline labels. Disabled Mermaid HTML labels globally and for flowcharts, regenerated all six reuse SVGs, and inspected the Example raster preview. Each SVG now contains 43 native text elements and zero foreignObject elements, removing the embedded-HTML dependency. Rebuilt ZIP with corrected SVGs and sources. No USD changes or Kit execution.

## Fixed-layout reuse SVGs

Jan's screenshots showed unchanged layout despite Mermaid spacing directives. Replaced the six inline reuse Mermaid renders with generated SVG embeds and full-size links, retaining .mmd sources under examples/01_LayeredScene/diagrams. tools/document_scene_graphs.py accepts --mermaid-cli to regenerate them. Rendered all six with mmdc and visually inspected the Example PNG preview: tall layout with separated rows; SVG viewBox is 3063.94 × 1692. Markdown host handling of Mermaid directives is no longer responsible for reuse-view spacing. Rebuilt ZIP to include SVG/source files. No scene edits, acceptance tests, commit or push.

## Vertical diagram spacing correction

Jan clarified that diagrams need more separation top-to-bottom, not extra width. Changed LR flowchart nodeSpacing to 200 (vertical separation) and rankSpacing to 35 (horizontal separation), with modest internal padding. Regenerated README diagrams and portable ZIP. No scene changes or tests.

## Diagram spacing

Increased Mermaid node padding and node/column spacing for all per-scene composition and reuse diagrams at Jan's request. Updated the shared diagram generator, regenerated README diagrams and refreshed the portable ZIP. Layout-only change; no tests or scene edits.

## Source reuse diagrams corrected

Replaced expanded composed namespace trees with source-reuse graphs in all six README sections. One Cube, one Cone and one definition each for Red/Blue/Yellow now have converging reference edges from their consumers; scene occurrences retain their selections. Distinguishes ordinary references from native instancing and source definitions from composed prims. Explicitly separates the unused Palette Ground entry and the baseline Grid ground material. Updated diagram generator and rebuilt ZIP. Documentation only; no scene edits, tests, commit or push.

## Concise sample README

Removed sample README origin attribution, migration narrative, historical layer counts and old read-back tables at Jan's request. Kept a short launch guide, six-scene chooser, practical authoring rules, folder mapping and current limitations. Preserved all per-scene composition/namespace diagrams and rebuilt the portable ZIP. History remains in harness evidence rather than the user guide. Documentation only; no tests, commit or push.

## Per-scene composition and namespace diagrams

Added six Mermaid composition diagrams and six collapsible composed prim-hierarchy diagrams to examples/01_LayeredScene/README.md using tools/document_scene_graphs.py. Read actual saved root/asset sublayers and composed default prim trees through USD; this is documentation extraction, not acceptance testing. Root-left / stack-middle / assets-right layout includes numbered stack order, nested Data layers, recursive asset stacks, shared material/resource routes and scenario/review distinctions. Scene graphs include saved selections and all traversed prims, not every variant branch or property connection. Rendered outcomes to the left of root remain deferred per Jan. Rebuilt portable ZIP with updated README. No Kit render, tests, commit or push.

## Portable delivery refresh

At Jan's request, refreshed the BAT/PowerShell companions and rebuilt the ZIP from the current corrected sample. Setup notes identify the flat BASE layout, recursive AssetROOT packages, Opinion target metadata and material-path correction. Existing extracted projects are not automatically migrated; use a fresh destination. No installer or Kit execution, no commit/push.

## Ground material path and flat scene BASE storage

Jan reported a red ground and unnecessary nesting in 020_BASE_LYR. Found that the previous recursive path migration had anchored the OmniPBR.mdl search identifier as ./OmniPBR.mdl. Restored the search identifier in all roots and guarded that migration against modifying unanchored search paths. Flattened Starter role layers to <Role>_Starter.usda and scenario variants to VariLyr_Scenarios.usda, updating references, lock metadata, profiles, generator and docs. tools/simplify_base_layout.py records the bounded USD-aware migration. Rebuilt portable bundle. No tests or Kit rendering check; ground appearance after reloading remains unverified. No changes to unsaved application edits, no commit/push.

## Recursive asset package layout

Portable bundle rebuilt with 95 files. Automatic approval review blocked removal of the three obsolete empty layers/ directories; left them on disk. They contain no USD files, are not composed, and Git does not track empty directories.

Jan requested the same readable folder/layer pattern at asset scope. Migrated Cube, Cone and DisplayPair from named .usda roots and layers/ into AssetROOT_<Name>.usda and 020_BASE_LYR. Added package-owned Opinion and reserved class folders with notes. tools/adopt_recursive_asset_layout.py updates USD asset paths, lock metadata and profile/ownership references; tools/build_example.py reproduces the layout and standalone Opinion policy. Scene roots lock referenced asset Opinions; opening an asset itself selects its own Opinion. Updated CC-25/26, docs and portable bundle. Original prim paths and variant implementations retained; no tests or Kit runtime verification. Historical evidence keeps old filenames. No commit/push. AssetROOT is role-based, including reusable buildings/workcells; SceneROOT remains the working-scene convention. External imported packages are not automatically normalized.

## Opinion target restoration fix

Jan reported Opinion was not the default authoring layer. Inspected installed omni.kit.usd.layers 2.7.2 layer_utils.py: Kit restores omni_layer.authoring_layer via a root-relative path. Our generator/migration incorrectly removed that field from the former Session workflow. Added it to all six scene roots, generator and migration script, leaving Opinion unlocked. Helper now uses Kit's set_edit_target_by_identifier and checks the resulting target. Rebuilt portable preset with corrected roots/helper. Source inspection and USD-aware metadata authoring only; no tests or Kit runtime execution. Existing open stages or previously extracted copies need the updated files reopened; unsaved work was not touched. No commit/push.

## Starter publication checkpoint

Jan requested commit/push of the Opinion authoring change, generous starter master and portable setup bundle. Include their source scripts, authored layers, profile/expected records and documentation; retain the raw Kit log locally. Packaging completed, but installer execution, generator acceptance and updated Kit startup remain untested. Git history records the publication commit; push outcome is reported in the task.

## Portable project setup

Inspected only USD_GoodStart's supplied batch/PowerShell launchers as requested. Added our own Windows BAT/PowerShell setup and tools/build_starter_bundle.py, which packages authored sample/starter files and dependencies into starter/Composition_Starter_0.1.1/Composition_Starter.zip. The portable folder can be copied to a destination and run offline without Python; extraction preflights collisions and destination paths, never overwrites existing files and installs no applications. Bundled launcher defaults to STARTER. Historical acceptance manifests are excluded and replaced by a packaging-only inventory. Packaging executed; installer, updated generator and Kit runtime were not tested. No commit/push. The companion BAT, PS1 and ZIP must remain together.

## Opinion authoring and generous starter master

Jan confirmed normalized OpinLYR_default.usda and SceneROOT_STARTER.usda names, requested a deliberately generous starter, and superseded Session-default authoring with editable Opinion plus all other persistent layers protected. Added shared Opinion to five demo roots and independent Starter work layers: copied demo references/placement/variants/data, optional BASE roles plus SIM/RUNTIME slots, supplied Omniverse baseline in the root. Relative references were reanchored through USD APIs; authoring emitted transient warnings before reanchoring, and the generator now groups those mutations in Sdf.ChangeBlock. Updated generator, bounded migration script, launcher, profile, expected outcomes, CC-01 and docs. Startup helper selects the declared Opinion with legacy session-policy support. Existing build reports are historical. No tests or Kit launch, no conformance claim, no commit/push. Runtime target/lock UI acceptance remains pending; copying the whole package is required for independent projects.

## AI assistance disclosure

Added a README disclosure at Jan's request acknowledging AI tools, including OpenAI Codex, in research support, documentation, code and examples. It retains human responsibility and distinguishes recorded checks from unverified content. Documentation only; no tests, commit or push in this increment.

## Publication checkpoint

Jan requested commit and push of the accumulated 0.1.1 work: contracts, roadmap, diagrams, direct SceneROOT entrypoints, launcher/generator updates and retained migration evidence. The raw direct_root_kit.log remains local; the research-paper edit belongs to its separate repository and is outside this commit. No tests were run for publication. See Git history for the resulting commit; push outcome is reported in the task.

## Asset-interface and acceptance requirements adopted

Jan approved the proposed integration. Extended CC-25 with a concrete asset-interface checklist (purpose, provenance, coordinates, dependencies, controls, simulation alternatives, writer/lifecycle and evidence) and clarified that imported packages need no forced internal rewrite or extra wrapper. Extended CC-12 with separate asset, independent-reuse, configuration, assembly and change-impact acceptance, including explicit not-evaluated outcomes. README links the requirements; DISCUSSION records the decision. Existing IDs, diagram, folders and scenes remain unchanged. Documentation only; no tests, implementation, commit or push. Applying the checklist to actual sample profiles and selecting a pinned SimReady robot/runtime remain future work.

## Incoming assets, SimReady and upstream priorities

Clarified Asset Structure 3.0 as incoming robot packaging preserved inside larger workcell/line/facility composition, in README, contract comparison and the previously authorized research §6.3.8. Added upper README context for SimReady, relevant OpenUSD developments and Jan's AOUSD/IEDT workcell discussions, with official status explicitly unconfirmed. Added bounded CC-12/24/25 evaluation implications and a roadmap priority table for UsdValidation, SimReady, profiles/capabilities, namespace editing, LOD, splines and nested bodies. Sources distinguish upstream status from local availability. No diagram/layout or USD edits, installations, tests, commit or push in this increment. Next: agree a pinned robot/workcell profile and supported runtime before implementing adapters or claiming conformance.

## Research integration and NVIDIA comparison

At Jan's explicit request, added §6.3.8 and the repository link to the sibling AAS_OPC_OpenUSD_INTEGRATION/docs/AAS_OPC_OpenUSD_RESEARCH_v14.md. Kept contract additions bounded: requirement-to-evidence/promotion in CC-12 and external-data lifecycle/consumer impact in CC-24. Added a sourced comparison with Isaac Sim Asset Structure 3.0 and DSX SimReady documentation, distinguishing domain profiles from our scene conventions. DSX scene files were not inspected; compatibility remains unverified. Documentation only, no tests or scene changes, no commit/push.

Refined README prominence following Jan's correction: purpose, requirements and composition evaluation lead again. Identifier separation and composable bindings remain linked near the introduction as industry-driven requirements for identity continuity, clear responsibilities and integration stability during development, rather than the project's headline objective.

README now leads with composition contracts for digital twins and physical AI, immediately followed by the linked identifier-separation proposal and Composable Bindings paper. Preserved the personal OpenUSD journey and evaluation framing below it; removed the duplicated upstream introduction from Working with agents. Documentation-only change.

## README upstream integration references

Read the full Composable Bindings v1.0 whitepaper (November 2025) and added both requested links to README: Aaron Luk's identifier-separation proposal #105 and the Microsoft/NVIDIA Composable Bindings paper, crediting Christoph Berlin and Aaron Luk. Clarified our intent to integrate these ideas and distinguished the paper's future declarative-config direction from Jan's more detailed proposed binding artifacts. Documentation only; no implementation or tests.

## Identity and composable bindings

Reviewed bounded sections of Jan's AAS_OPC_OpenUSD_RESEARCH_v14 and Aaron Luk's proposal #105/source draft. Added CC-27 for namespace/source/occurrence/physical-instance separation and ownership-level placement, and CC-28 for declarative bindings, execution artifacts, output routing and evaluation. Clarified the current example IDs as illustrative scene-occurrence fields, not mesh tags or an upstream standard. README/roadmap/source notes and chart identity hints updated. No asset IDs, binding engine, scene migration or tests were added; identifier encoding and pilot implementation remain open.

## SceneROOT naming adopted

Jan selected the exact repository-wide scene entrypoint convention SceneROOT_<Purpose>.usda, now CC-26. Renamed the five active example roots to SceneROOT_Example, SceneROOT_Manual, SceneROOT_Scenarios, SceneROOT_MaskedSize and SceneROOT_MaskedSelection. Updated active docs, profiles, generator and launcher references; retained original template/evidence filenames and the historical migration script. Existing open Kit sessions still refer to their previously opened paths and must be reopened via the updated launcher; do not save them back to the obsolete filenames. Prior manifest observations and hashes remain historical. No USD content changes or tests were required for the filename migration.

## Grouped class boxes

Refined the README, contract and project-structure Mermaid charts to four class boxes containing role lists: BASE, SIM, RUNTIME and DATA. Preserved root-left / stack-middle / assets-right, asset/assembly details and bottom GeoLyr. REVIEW remains an optional annotation/contribution. Regenerated the SVG successfully. Class boxes do not create USD aggregate layers or prescribe optional-class strength. Naming remains under discussion: recommend ROOT_<Purpose>.usda for this project; no files renamed. Official NVIDIA asset-structure guidance uses root layer as a role and treats /World as an agreed prim namespace, not a required filename; no evidence establishes a universally most-common filename convention.

## Naming and diagram classifications

Adopted Root / ROOT_<Purpose>.usda as entrypoint terminology, with scene reserved for the composed result. Existing World_* filenames are explicitly legacy pending coordinated migration; this documentation task does not rename live scene files. Added ASSET USD, BASE, SIM, RUNTIME, DATA and REVIEW class labels to the existing Mermaid nodes in README, CompositionContracts and PROJECT_STRUCTURE, preserving edges, columns and GeoLyr's bottom position. Added the storage/class/role mapping and distinguished BASE physics setup from SIM results. SVG is regenerated from the detailed contract chart. No USD changes or tests are part of this increment.

## Direct scene root correction

Opened the corrected World_Manual in a separate existing-build Kit 110.3 Composer process using the session-default startup helper. Runtime log at 2026-10-10T11:19:08Z reports: `CC: Session Layer selected; 22 persistent layers protected.` This covers loaded persistent layers including the root; visual UI acceptance and subsequently loaded dependencies were not checked. Existing application windows and their unsaved edits were left open. The application also reported remote sample-thumbnail upload errors. No test suite was run.

Jan's screenshots exposed an unintended root-within-root structure in Manual and review entrypoints. Updated the generator and migrated World_Manual, World_MaskedSize and World_MaskedSelection through Sdf: each now owns the supplied startup baseline and directly composes its work layers, with optional ReviewLyr strongest and GeoLyr weakest. Original wrappers/profile/expected/report are retained in evidence/before_direct_scene_roots. Updated profile stacks and marked the previous manifest observations/file inventory historical. No scene flattening or asset hierarchy migration was used. Persistent lock metadata and session authoring policy remain; Kit runtime confirmation is pending. Screenshots show unsaved application edits; disk correction does not incorporate those live edits.

Updated 2026-10-10 after adding the source-editing and composition-workbench roadmap. Draft 0.1.1.

## Composition workbench roadmap

Recorded Monaco Editor as an implementation/functionality candidate for CW-05 after bounded source inspection of AI Harness Control Center's Studio File Editor. Its separate diff library/custom inline review are distinguished from Monaco. A proposed Kit web-panel/bridge architecture requires an embedding feasibility assessment; no integration, dependency adoption or source-code copying has occurred.

CW-05 also includes requested search and replace: selection/current-buffer scope, single/all replacement, case/word/regex options, match preview and undo. Cross-layer replacements need an explicit batch plan; text substitution is distinguished from semantic namespace editing.

Added CW-05 Embedded USDA Scene Editor at Jan's request: a dockable internal ASCII scene panel, inspired by his Houdini comparison, with authored-layer navigation and editing. The roadmap defines buffer/Apply/Save states, parsing, revision reconciliation, locks, undo, representation/format boundaries and proposed acceptance. This is scene-description editing, not a script console. Documentation only; no application implementation or tests were performed.

Jan further requested bulk cleanup scripts with confirmation breakpoints when moves are unclear. The roadmap and tooling requirements now specify versioned recipes, authorized bulk execution for explicit mappings, scoped decision checkpoints for ambiguous groups, resumable plans, stale-input checks and unattended needs-decision reports. No cleanup scripts have been implemented in this documentation increment.

Added four requested features to ROADMAP.md: CW-01 Open Original Layer Source, CW-02 Open Referenced Asset With, CW-03 Opinion Inspector and Routing, and CW-04 Contract-Guided Bulk Migration. Each includes user actions, definitions still needed, side effects and proposed acceptance. The preferred asset editor is a separate custom Omniverse instance with a lighter alternative renderer; no renderer/build has been selected or verified. Source identity, dirty-state reconciliation, shared-source impact, semantic delta classification, exact variant destinations, selective moves, recovery and evaluation are explicit requirements. TOOLING_REQUIREMENTS.md links these adapters to DT-01–09.

This increment changes roadmap documentation only. No implementation, source cleanup, tests or application checks were performed. Next planning work is to agree source/resolver support, application presets, inventory/plan schemas and bounded acceptance fixtures before implementing these features.

## Purpose and shared evaluation

Jan requested that README.md introduce the project through his OpenUSD journey and its purpose, replacing the opening focus on named reviewers. It now defines scalable composition from assets into nested assemblies and scenes, with control at the rightful ownership level. Jan clarified that the contract itself is the eval for agents and other humans: compare results against the applicable contract/profile, then revise the work until it fits. The README records that loop, maps the stated requirements to existing CC/DT provisions, and explains its role in consistent work across tasks, projects, repositories and agents. The compact paradigm diagram and version 0.1.1 remain.

Concept review used the current ownership/interface rules, CC-12 acceptance requirements, CC-17–19 deterministic execution/evidence requirements, CC-20–25 profiles and boundaries, the DT requirements, and the example's profile/expected outcomes. These support the stated direction. Remaining work is to define scenario-specific evaluation inputs, pass/fail criteria and scale/performance limits, then implement and execute the agreed evaluations. The existing example/default observations do not establish broad scalability or automated conformance. This was a documentation and concept review; no USD/code changes, tests or new acceptance runs were made in this step.

## README paradigm overview

Jan requested a simpler version of the paradigm in README.md. A new section near the top gives the core idea, a compact left-to-right Mermaid chart (root → vertical scene layers → reusable sources), the bottom GeoLyr position, session-authoring/persistence guidance, and links to the detailed ownership diagram and project structure. The detailed charts retain their full content. The README diagram was rendered with Mermaid 11.4.1 and visually inspected; no USD files, runtime behavior or acceptance results changed in this documentation step. No tests were run.

## Current version and stack clarification

Jan corrected the current version to **0.1.1** and confirmed the root-plus-stack paradigm: GeoLyr is the bottom (weakest) scene sublayer, with other scene contributions above it. Jan then clarified that the overall diagram must remain left-to-right and retain the original explanatory detail. The Mermaid charts in CompositionContract.md and PROJECT_STRUCTURE.md now show three columns: root/authoring, vertical scene stack, and reusable sources. They restore asset geometry/intrinsic transforms/materials/variants, assembly-owned child choices, material-library links, optional work roles, review exceptions and owner/variant-context guidance. The existing DataLyr → TransLyr → VariLyr → GeoLyr order is numbered; optional and review roles use dashed rows. CC-23 records the bottom-GeoLyr convention; the profile still declares the relative order above it.

The SVG memory chart is exported from the detailed Mermaid source. A headless Mermaid 11.4.1 render was visually inspected: root left, vertical stack middle with GeoLyr lowest, reusable sources right, and all column titles and role descriptions visible. Edges connect the column subgraphs to preserve their independent vertical layout; their labels name the actual contributing layer. This is diagram preview evidence, not USD or Kit acceptance.

Current prose, generator/profile labels and the `cc:profile` custom metadata in all 29 active USD layers now use 0.1.1. USD metadata was updated through Sdf APIs; sublayer order, geometry, transforms, variants, template content and session defaults were retained. The current build manifest refreshes file identities and explicitly carries forward its earlier USD observations. Its original bytes are preserved in `harness/evidence/build_before_version_0.1.1.json`; earlier evidence, including `source_review_0.2.json`, keeps its original labels. No tests, new stage read-back or Kit/renderer acceptance were run for this correction.

## Version control handoff

Jan requested commit and push on 2026-10-10. The repository already contained initial commit `0ea84b4` on `main` and the configured origin `https://github.com/jph2/OpenUSD_Composition_Contracts.git`. At preparation, GitHub reported the repository private and fetching origin found no incoming changes. The requested commit includes the draft, example, template, startup tools, composition chart and retained evidence. `.gitattributes` preserves their recorded byte identities across Git checkouts; ordinary prose uses LF. Exact intended paths and sizes are enumerated before committing. Git history and the remote branch record the resulting commit and push; no tests were requested or run for this handoff.

## Current starting scene

`examples/01_LayeredScene/ROOT_example.usda` is now the standard scene and launcher default. It retains the supplied `/World`, `/Environment`, `/Render` and OmniverseKit camera opinions, Z-up, exact saved centimetre metric, 60 fps and time codes 0–100. The original assets compose under `/World` via DataLyr, TransLyr, VariLyr and GeoLyr. World_Manual is a compatibility alias; the scenario and conflict entries use the same baseline. Session authoring and persistent-layer protection remain the requested default through the launcher/helper.

The supplied root and prior package versions were preserved in `harness/evidence/standard_root_adoption`. The reusable template and two locally copied Kit texture dependencies live in `templates/Omniverse`; generated texture copies live under `010_ASS_USD/Envs/OmniverseStandard/Resources`. The previous scene Env/Mat/Cam/Light/Render layers and Ground asset files were retired to evidence. The active package now has 29 USD layers. No installed Kit or sibling project files changed.

Actual checks: a fresh candidate was authored using OpenUSD 26.08 before applying the bounded replacement. Initial authoring exposed a temporary Sdf layer handle lifetime issue; the generator now retains that handle and completed the fresh build. USD read-back covers five saved entrypoints and records identity `/World`, unchanged asset configuration, Z-up, the exact supplied units, 60 fps, 0–100 and `/OmniverseKit_Persp`. No coordinate conversion was needed or introduced. Kit material/viewport behavior, runtime session defaults and full variant acceptance remain untested. The supplied ground collider is retained; no simulation result is claimed.

## Previous session-default increment

Jan requested all persistent layers locked on open, Session Layer selected for authoring. CC-01 and the example guide distinguish default temporary session work from deliberate persistence. `tools/build_example.py` applies Kit lock metadata to package/scene roots and ships `Open_In_Kit.ps1` plus `_workflows/kit/session_defaults.py`. The helper protects loaded persistent layers including the root and selects the fresh session after the Layers UI initializes; it acts only on roots declaring `cc:defaultAuthoring = session`. No filesystem permissions or installed Kit app configuration are changed.

Installed `omni.kit.usd.layers` 2.7.2 and `omni.kit.widget.layers` 1.9.3 source inspection established that saved authoring-layer metadata skips anonymous targets and the usual lock helper excludes the root. Therefore direct USDA opening alone cannot guarantee the full requested default. Use the bundled launcher, or run the helper in the current Kit Script Editor. Helper execution and UI behavior have not been tested; no existing live Kit session was switched or discarded by this task.

Actual follow-up checks: the Python helper/generator and PowerShell launcher parsed successfully. USD read-back found the session policy in all four scene roots, 28 saved dependency locks in each baseline root and 30 in each review root, with zero composition errors for their saved defaults. Eight scene/asset entrypoints received policy metadata. Root edit protection is supplied by the runtime helper rather than the saved dependency lock map. The prior build manifest is retained at `harness/evidence/build_before_session_defaults.json`; the current manifest records the updated files and metadata. No tests were run.

## Exists

- CompositionContract.md moved here as the authoritative draft, with CC-01 through CC-23 preserved.
- README, AGENTS, governance, workflow, tooling requirements, source routes, roadmap and review agenda.
- HANDOVER.md records the brief history and working decisions; AGENTS.md routes incoming agents to it. Added at Jan's request after bootstrap.
- TutorialBuilder source location replaced by a forwarding note; variant scene folders left in place.
- PROJECT_STRUCTURE.md records the revised diagram, numbered folder layout, ownership boundaries, explicit stack order and edit destinations. The user-supplied schematic, bounded VariantSetups reads and `USD_GoodStart/_Generated_Test` informed it.
- `examples/01_LayeredScene` contains 29 active USD layers: Cube/Cone packages, two standalone cube occurrences, DisplayPair, shared asset materials, supplied Omniverse startup content, project data, standard/scenario entrypoints and two deliberate review conflicts. The earlier 35-layer layout is preserved in evidence.
- `tools/build_example.py` authors this bounded fixture into a new/empty folder through OpenUSD APIs. It refuses nonempty output and is pinned to OpenUSD 26.08. It is not a general inspector or repair tool.
- `_contracts` in the example contains draft profile, ownership and expected-outcome JSON. `_pipeline_reports/build_manifest.json` records file hashes, script/contract identity, runtime and default-entrypoint read-back. `harness/evidence/source_review_0.2.json` records bounded predecessor source identities.

## Actual observations and limitations

- Authoring ran with Python 3.13.3 and OpenUSD 26.08 through `uv run --no-project --with usd-core==26.8`.
- The five current saved entrypoints reopened with default selections, default time, LoadAll and an empty session; no composition errors were returned. Cube01/Cube02 selections, resolved scale and bound material paths were read back.
- Manual and Normal-scenario entries resolve Cube02 Tall to scale `(1,1,2)`. The masked-size entry keeps Tall selected but resolves `(1,1,1)`. The masked-selection entry resolves Cube01 Finish and material to Blue despite the Normal scenario's Red selection.
- No acceptance tests, complete variant sweep, relocation trial, viewport rendering or Omniverse save/reopen review were run. Exploded, all assembly configurations and other intended behaviors remain expected outcomes awaiting that evaluation. No general conformance claim is made.

## Does not exist yet

No executable general inspector/repair pipeline, accepted conformance verdict, test suite/results, Omniverse extension, MCP integration or pipeline-nodes adapter. The bootstrap and example-authoring work did not initialize Git or publish the project; the subsequent commit/push request uses the existing private remote recorded above. No collaborator invitation or public release is part of this handoff. No license has been selected. The private pipeline repository has not been assessed.

## Next useful task

Open `examples/01_LayeredScene/ROOT_example.usda`, using Open_In_Kit.ps1 for the complete session-authoring defaults. Review the supplied viewport/environment behavior and the CC-01 template exception, then agree acceptance for variants, assembly choices, relocation and target-application persistence. Separately agree a general read-only inspector input/output contract for DT-01–03; the example JSON is a starting fixture, not an accepted general schema. If asked to share, establish hosting/access and source-resource distribution rights deliberately.

## Decisions in this increment

- Preserve CC-01–23; add CC-24 for portable storage/lifecycles and CC-25 for retained-source and published-interface boundaries.
- Keep familiar numeric directories but no numeric strength semantics. Reuse 010_ASS_USD, USD_Startpoint and USD_Wrappers; add Assemblies and 050_REVIEW; use generic `_workflows`. Reserved slots have READMEs instead of empty composed USD layers.
- Place ordinary transforms in the rightful owner's TransLyr, including asset geometry centering and scene camera/light poses. Keep variant-dependent scale/order and scene adjustment operations inside their branches.
- Use separate manual/scenario entrypoints, explicit review exceptions, asset Size/Finish and assembly Palette interfaces. Materials reference a bundled versioned library. The initial scene MatLyr ground binding was later retired when adopting the supplied root.
- Added CC-08a and a CC-23 clarification for the placement-to-scenario promotion lifecycle: preserve the original TransLyr for provenance, author complete layouts in variants, exclude only superseded unconditional placement opinions, preserve unrelated transforms, document the migration, and evaluate every promoted variant after reopen. The contract permits profile-declared exclusion, persistent muting, or layer splitting; it does not treat a note or mute alone as proof of a complete migration.
- Extended CC-08a with a selective ownership example: a shared MatLyr can retain Cube → Blue while Cone material bindings move into Cone VariLyr (Blue/Red/Green), with only the active unconditional Cone binding cleared, excluded or split. The same prim/property-level rule applies to transforms; whole-layer disabling is reserved for fully superseded layers.
- Use centimetres, Z-up and `/World` for the new example. The inspected generated predecessor uses Y-up and `/world`; it was not converted or edited.
- Keep predecessor projects and the initial HANDOVER.md intact. New USD content and the authoring script were created here; no private pipeline content was accessed or copied.
- `.gitignore` excludes Python caches and local virtual environments. Shell policy rejected deletion of the generated `tools/__pycache__` cache; it was left ignored. A concurrently present `COMPOSITION_MEMORY_CHART.svg` was preserved and is not attributed to this task.

## Continuity

The origin was a TutorialBuilder discussion of local opinions masking variants. It developed into explicit ownership at asset/assembly/scene scopes, separate layer roles and deterministic inspection/repair requirements. The independent project enables focused feedback from Nandu, Dylan and the AOUSD IEDT group while leaving future GoodStart/workcell integration open. Their review or acceptance has not occurred here.

## 2026-10-10 — Authority terminology routing

Authorized cross-repository routing improvement after the manual-only lofting
lookup missed Pixar's full API snapshot. GoodStart's authority router now offers
`lookup TERM`, bounded excerpts across spec/manual/full, per-source counts and
hashes, and a retrieval-hint index containing payload lofting. The route fallback
and both repositories' agent guidance now include unresolved terminology.
Hints record term occurrence separately from formal definition; no new normative
vocabulary or AOUSD conformance claim was introduced. Existing unrelated
GoodStart changes were preserved. Source/diff inspection only; no tests or
execution of the new lookup command performed. Runtime validation remains
pending. No scene, diagram, bundle, commit or publication changes in this task.

## 2026-10-10 — Launcher explanation
Added a brief explanation beside the sample README launch command: new Kit process, bundled Python helper, Opinion target, in-memory layer protection, UI setting changes/restoration, no automatic USD save or Windows policy change, ordinary Kit logs/caches/preferences, and direct-open alternative. Read both launcher and helper; neither executed. No tests run.

## 2026-10-10 — Setup and project README separation
Outer README_SETUP.md now documents manual extraction/copy, direct PowerShell setup and batch setup, destinations and process-only execution-policy bypass. Canonical setup text lives in tools/setup/README_SETUP.md and is copied by the builder. Inner README.md covers opening/using scenes and distinguishes setup from Kit launch. Removed generated START_HERE.md from new archives. Rebuilt the portable ZIP (106 files); inspected archive entry names and confirmed its README bytes match the example README. No installer, Kit or tests run. Previously extracted folders are not changed and may retain their old START_HERE.md.

## 2026-10-10 — Scene guide navigation and walkthroughs
Numbered the three project setup options in the scene README, changed the scene chooser to internal heading links, and replaced the folder table with an ASCII directory tree. Added goal/ownership/graph walkthroughs for all six scenes in the documentation generator so regeneration preserves them. Regenerated documentation from saved USD and rebuilt the 106-file portable ZIP. Mermaid/SVG presentation retained. No tests or Kit run.

## 2026-10-10 — Extracted-project README scope correction
Removed extraction/setup options and setup cross-instructions from the inner scene README. It now starts with choosing among existing scenes and opening them in Kit. Outer README_SETUP.md retains all three setup options. Rebuilt the portable ZIP with the corrected README. No tests or Kit execution.

## 2026-10-10 — Kitchen Set comparison (read-only)

Inspected the user-supplied Kitchen_set package using Sdf across 230 USD files
(76 asset packages) and Usd.Stage with LoadNone/LoadAll for both entrypoints.
Each root has 425 reference sites, 76 unique asset targets, no sublayers and
placement authored directly alongside references/variant selections. The
instanced entrypoint has 425 instanceable sites and composed 114 prototypes.
Observed 21 asset interfaces with variant sets; Nail publishes empty NailA/NailB
branches above its payload while geometry supplies implementation. Unloaded
stages retain the variant names: actual payload lofting. Both roots used 78
layers with LoadNone and 230 with LoadAll, including the anonymous session.
These are composition observations, not memory/speed benchmarks. No Physics
attributes/applied schemas, Material/Shader prim types, or time samples were
found in the authored-file scan; displayColor supplies appearance (Book sampled).
Roots author Z-up but omit metersPerUnit; USD resolved fallback 0.01. Geometry
includes legacy export IDs/primvars; no industrial identity-binding contract
was established. Reader emitted crate 0.7.0 deprecation warnings. No migration,
rendering, simulation, edits to Kitchen_set or acceptance tests occurred.

Interpretation: published visual set demonstrates reference/payload interfaces,
lofting and optional instancing beyond our starter's current implementation.
Our role separation adds authoring ownership and proposed identity/runtime
contracts; reserved role layers do not establish robotics readiness. Recommend
preserving imported internals and adding purpose-specific integration layers;
selective instancing/payload boundaries should follow required access and
physics topology. No contract changes adopted by this analysis. GoodStart's
new lookup was used for lofting: spec/manual no match, full one term occurrence;
this establishes a successful lookup observation, not a router test suite.

## 2026-10-10 — Lofting, extensive instancing and driven formations

User authorized new samples/contracts from the Kitchen comparison, then requested
extensive instancing, variant diversity and separate code-driven formation scenes.
Added SceneROOT_Lofted, Instanced, Instanced_Wave, Instanced_Spiral and Instanced_Rings.
Each is a direct root with its own Opinion; the three formations own Trans/Vari
and share Instanced Geo plus original Data. Lofted contains five shapes; each
Instanced scene adds 1024 sites (32 x 32, half Cube/half Cone), for 1029 shape sites.
Shape Asset prims are instanceable; assembly and occurrence parents stay editable.
Three new lightweight interfaces payload ContentsLyr aggregates referencing our
existing role files; the original source variants/geometry/materials stay shared.
Source demo Opinion layers are excluded; lofted interfaces have their own Opinions.
No Kitchen assets or code were copied, migrated or modified.

Added tools/add_scalable_examples.py (bounded USD author, explicit replacement flag)
and portable _workflows/arrange_instances.py. The latter maps 1024 JSON values in
[0,1] to TransLyr placement/heading and VariLyr Size/Finish choices. Default is plan
only; --apply writes the named derived scene, two roles and preserved/new Opinion.
It keeps prior bytes plus input/plan locally and attempts rollback on ordinary write
errors. Backups are ignored by Git and excluded from the portable archive. Hard
process termination is not a cross-file transaction; backups support recovery.
The bundled signal is synthetic; all 18 shape/size/finish configurations were emitted
by each formation run. These are static snapshots, not animation/live integration.

Expanded CC-05 with CC-05a/b/c (load evidence, native sharing boundaries, generated
writer/input contracts) and the asset-interface checklist; updated both READMEs,
PROJECT_STRUCTURE, profile links and launcher scene choices. Added exact diagrams
and walkthroughs for all 11 scenes; instancing graphs aggregate the 1024 sites into
two explicitly counted groups. README remains Mermaid/SVG. Rebuilt starter ZIP
with all new scenes, driver and data (154 files; inventory is packaging evidence).

Executed authors/driver with usd-core 26.8 and generated documentation by opening
saved stages at default LoadAll; Mermaid CLI rendered all 11 reuse SVGs. Authoring
API and profile-serialization errors were corrected while generating; no original
source-role files were changed. No tests, variant sweep, benchmark, Kit viewport,
new-scene unloaded inspection or robotics validation ran. Scene placement extends
beyond the standard camera/ground; frame /World/InstanceGrid in Kit. Prototype
counts/performance are not claimed. Load/unload locks, source-interface sync,
relative-path relocation and host authoring persistence remain acceptance work.

## 2026-10-12 — Standalone Cube teaching assets

At Jan's explicit request, replaced both Essentials Cube entrypoints with
self-contained USDA: plain geometry, and the same geometry plus inline Red/Blue
Color variants/materials. Preserved defaultPrim Asset, /Asset/Geometry, size 100,
Z-up centimetres and the 50 cm intrinsic lift. Removed their dependency stacks,
Opinion/lock metadata and preview environment/render content. Old Cube role files
remain on disk, unused by these entrypoints. README and profile record the teaching
exception; the general composition contract remains unchanged. Backed up the
pre-edit files (including local Kit edits) to
C:/Users/jan/AppData/Local/Temp/cube-before-simplification-20261012-111029.
Skill review: no general guidance change needed; version 0.2.0 install sync updated
zero files and synchronization check found zero stale files. No USD tests or Kit
runtime evaluation were run. Changes are local; no commit/push requested this turn.

## 2026-10-12 — CC-00 and minimum necessary composition (0.2.1)

Jan approved self-contained leaves as a normal form, composed packages using only
needed role boundaries, full creation scaffolds with deliberate cleanup, and a
full scene-folder catalogue retained for teaching. Added CC-00, qualified the
recursive role rules, and placed the same three-sentence principle immediately
below the title in the contract and root README. Updated structure definitions,
agent/skill guidance, example profiles and the bounded shape author.

Both canonical example packages now use standalone Cube/Cone leaves. Essentials
keeps plain and Color entrypoints; LayeredScene keeps Size/Finish in its leaves.
DisplayPair retains assembly layers; lofted shape ContentsLyr now loads the leaf
entrypoint to preserve the deliberate payload boundary. Rebuilt saved dependency
lock maps from actual USD dependencies. Removed retired leaf role folders after
backing up their complete pre-edit contents to
C:/Users/jan/AppData/Local/Temp/composition-leaves-20261012-112148.
Scene scaffolds and unrelated motion-graphics edits are retained.

USD-aware layer-stack merging preserved variant specs; material definitions were
copied inline with Sdf path remapping. Stage loading was used to construct dependency
metadata, not as acceptance testing. No tests, generator run or Kit runtime review
were performed. Skill 0.2.1 install sync and read-only synchronization check completed
with zero stale files. Earlier acceptance/profile evidence remains historical.
TutorialBuilder teaching copies have not been synchronized in this task. No commit
or push was performed.

## 2026-10-12 — Direct-open asset preview rule (0.2.2)

Added CC-00a at Jan's request: all assets, including leaves, must load basic
preview environment lighting on direct open, outside the default asset prim.
A shared portable preview dependency is compatible with self-contained asset
content; consumer references target only the asset prim. Preview content must
not override asset properties. Updated root README, project structure and skill;
contract/skill version 0.2.2. Install sync completed and check reported no stale
files. This turn updates the rule only: the previously simplified leaves still
need their preview dependencies restored in a subsequent scene-authoring change.
No tests, scene edits, commit or push performed this turn.

## 2026-10-12 — Preview implementation and adjacent asset files (0.2.3)

Implemented CC-00a for all AssetROOT entrypoints in both canonical packages using
shared package-local Envs/OmniverseStandard/Environment.usda. Preview content stays
outside each default asset prim. Copied the existing portable environment layer
into LayeredScene, using its existing Resources. Moved the four Essentials shape
entrypoints directly into 010_ASS_USD; removed the now-empty Cube/Cone and
USD_Wrappers directories. Updated scene reference arcs and dependency lock maps.
Backups: C:/Users/jan/AppData/Local/Temp/preview-flat-assets-20261012-113830.

Added CC-00b in contract 0.2.3: neighboring asset files are valid; separate folders
are a team decision based on dependencies, ownership, revision/publication and
navigation. Cited NVIDIA Learn OpenUSD's usage/team-dependent structure guidance.
Updated README, project structure, example profiles/guides and bounded author so
future generated asset entrypoints include the preview environment. Skill install
sync completed; check found zero stale files. Stage loading was used to construct
saved metadata; no tests, generator execution or Kit visual evaluation performed.
TutorialBuilder copies remain unchanged. No commit/push performed.

## 2026-10-12 — Cleanup workflow, shared resources and archives (0.2.4)

Added CC-00c/00d and a six-step asset cleanup workflow to the reusable skill:
discovery, ownership/resource classification, exact migration planning, bounded
USD-aware execution with rollback, optional delivery packaging, and evidence-based
reporting. Shared MatLib and texture folders are permitted; leaf simplicity does
not require resource duplication. Distinguish ordinary transport ZIP from USDZ,
retain editable sources and account for variants, payloads and preview resources.
Consulted OpenUSD 26.08 USDZ specification for uncompressed/aligned package access
and supported file types; current HDR/OmniPBR preview portability is not assumed.
Contract/skill 0.2.4 synchronized; check reported zero stale files. No assets moved,
archives created, tests or benchmarks run, or commit/push performed this turn.

## 2026-10-12 — Clarified USDZ delivery convention

Expanded CC-00d, README and skill: USDZ may signal a self-contained delivery
artifact only after confirming contained file dependencies for supported
configurations and target compatibility. A single package may contain multiple
layers/resources; retain editable sources; packaging is optional. Clarification
retains version 0.2.4. Restored the external AIF-Entity 0.2.0 version citation,
which had incorrectly followed project version substitutions. Skill sync completed
and check found no stale files. No packages created, tests run or commits made.

## 2026-10-12 — Explicit leaf/resource maintenance roles

Expanded skill 0.2.4 with leaf, shared material, shared texture, private resource,
preview and delivery ownership roles. Roles do not mandate empty folders or layers.
New leaf authoring should reuse compatible governed resources within authorized
scope; maintenance uses explicit dependency planning and bounded USD-aware scripts.
Distinguished skill decisions from deterministic execution and documented proposed
helper inputs, dry-run reports, revision checks, rollback and stopping conditions.
A general cleanup CLI remains unimplemented; no background automation implied.
Updated skill UI description. Install sync completed and check found zero stale
files. No asset changes, tests, archives, commit or push in this turn.

## 2026-10-12 — Track cleanup implementation explicitly

Added roadmap CW-04a, Clean leaf assets and shared resources, linked from the
skill. Existing CW-04 covered general migration; CW-04a explicitly tracks clean
leaf grouping, shared/private resources, dependency-safe moves, recovery and a
read-only first delivery. Natural-language requests/future UI require no terminal
use by the user. Optional USDZ delivery is a later step. Status remains planned.
Skill 0.2.4 sync completed; check found zero stale files. No implementation,
scene changes, tests or commit/push performed.

## 2026-10-12 — Remove redundant Cube/Cone wrapper nesting

Moved LayeredScene Cube/Cone files one level up into USD_Wrappers. Updated incoming
scene/assembly references and generator paths. CubeLofted/ConeLofted now payload
the leaf entrypoints directly; removed their forwarding ContentsLyr files and empty
BASE folders. DisplayPairLofted retains its meaningful assembly ContentsLyr.
Environment remains a root sublayer, defining a sibling outside the default prim.
Updated descriptions and saved dependency lock maps. Initial path rewrite missed
arcs beside metadata containing @; corrected the paths and rebuilt maps in a fresh
USD process. That pass emitted no USD warnings. This was authoring/dependency
inspection, not tests or Kit visual acceptance. Backups are in
C:/Users/jan/AppData/Local/Temp/simplify-wrapper-paths-20261012-120125.
Skill 0.2.4 guidance unchanged; synchronization check found no stale files.
No commit/push or TutorialBuilder copy update performed.

## 2026-10-12 — OPINION folder convention (0.2.5)

Renamed 050_REVIEW_LYR to 050_OPINION_LYR throughout examples, updating authored
arcs, metadata, guides and profiles; updated generators and current convention
owners. Removed CubeLofted's inspected-empty Opinion layer and its authoring/lock
metadata; shared environment remains its only root sublayer. Opinion is optional
for simple wrappers. Other example Opinion workflows remain in place under the
new name. Dependency maps rebuilt with no USD warnings. Updated scalable-example
author to use current standalone shape paths/direct payloads and omit Cube Opinion.
Backup: C:/Users/jan/AppData/Local/Temp/opinion-folder-rename-20261012-120715.
Contract/skill 0.2.5 synchronized; check reported zero stale files. No tests,
generator execution, Kit visual acceptance, commit/push or downstream copy update.

## 2026-10-12 — Essentials leaves fully independent

At Jan's explicit correction, removed MatLib and Envs from Essentials. All four
leaf files contain their own texture-free preview Environment outside Asset;
variant materials remain inline. Fixed-scene MatLyr now owns its palette inline.
Scene preview replaced by the same dome/key lights and plain ground, removing
HDR/grid resource dependencies while retaining other scene startup specs.
Updated saved lock maps, profile, guide notices and generator environment-source
path. Clarified containment priority in CC-00c and the skill (0.2.5 clarification).
Backup: C:/Users/jan/AppData/Local/Temp/essentials-contained-20261012-121108.
Skill sync/check completed with no stale files. No tests, Kit lighting review,
commit/push or downstream copy update performed. LayeredScene's resource workflow
was not migrated by this Essentials-scoped change.

## 2026-10-12 — Adopt user's geoANDenvEXAMPLE preview

Copied Environment, Render, viewport camera specs and stage viewing metadata from
the supplied reference into all four Essentials AssetROOT leaves. Retained their
Asset default prim, original geometry and Color variants; reference untouched.
Preview sibling prims are excluded when referencing Asset. HDR and grid resource
paths match the supplied file and resolve on this host; OmniPBR remains a Kit
runtime dependency. This supersedes the texture-free preview and its standalone
portability claim. Profile/README record the distinction. Backup:
C:/Users/jan/AppData/Local/Temp/leaves-reference-preview-20261012-121728.
Skill guidance unchanged; synchronization check found no stale files. No tests,
Kit visual comparison, scene-root edits, commit or push performed.

## 2026-10-12 — Minimal preview baseline in contract

Recorded geoANDenvEXAMPLE.usda as the selected Essentials minimal Omniverse
preview reference in the contract. Preserve its inline Environment/Render/camera
setup outside Asset, four adjacent leaf files and declared Kit dependencies;
no generic preview substitution without a corresponding request. Distinguished
this runtime profile from dependency-free delivery. Skill now follows that
profile-specific baseline. Version 0.2.5 retained as profile clarification;
sync completed and check found zero stale files. No scenes changed or tests run.

## 2026-10-12 — Explicit Omniverse repository focus

Added prominent scope statements to README and contract: NVIDIA Omniverse/Kit is
the primary platform; definitions, rules, snippets and USD content intentionally
include RTX settings, viewport/environment data and Kit metadata/APIs. Updated
agent/skill guidance to preserve selected host behavior, declare dependencies and
distinguish USD mechanics from project and application rules. Other platforms
require separate scope/acceptance; no endorsement implied. Editorial clarification
retains 0.2.5. Skill sync/check completed with no stale files. No scenes changed,
tests run or commit/push performed.

## 2026-10-12 — Repair Essentials scene environment mismatch

Both SceneROOTs still had the earlier simplified preview and an untyped Looks
prim. Replaced only their Environment subtree with the supplied Omniverse preview
as preserved in AssetROOT_Cube.usda (geoANDenvEXAMPLE.usda is no longer present).
Re-anchored HDR/grid paths for the scene-root directory. USD diagnostic readback
shows Looks is Scope, ground resolves to /Environment/Looks/Grid, and both HDR
and grid texture paths resolve for each scene. Scene sublayers, asset variants,
render settings and cameras retained. This is binding/path evidence, not Kit
shader/viewport acceptance. Backups: C:/Users/jan/AppData/Local/Temp/scene-env-repair-20261012-125743.
Skill guidance unchanged; sync check found zero stale files. No commit/push.

## 2026-10-12 — Opinion selections and optional ConfigLyr (0.2.6)

Updated CC-01/08/11, role table, diagrams, structure definitions, README and skill:
saved scene selections live in Opinion by default and need not be promoted.
Session is transient. Optional ConfigLyr.usda/ConfigLyr_<Purpose>.usda under
020_BASE_LYR supports independently managed configurations; VariLyr defines
variants/scenarios and conditional contents. Preserve masking/strength rules.
Existing direct-selection VariLyr examples are legacy, not new naming mandates.
Rules-only change: no scene migration or files renamed. Contract/skill 0.2.6
sync completed; check found zero stale files. No tests or commit/push.

## 2026-10-12 — Essentials selection storage implementation

Moved the saved Cube Red / Cone Blue selections from VariLyr_ColorVariants into
existing OpinLYR_ColorVariants without overriding any existing Opinion selection.
Removed the standalone selection file, its root sublayer entry and saved lock entry.
Updated profile and guides to the Opinion/TransLyr/GeoLyr composition; no ConfigLyr
needed. Disk Opinion was empty before migration; unsaved UI/session edits were not
accessible. Geometry, variants, environments and other scene content retained.
Backup: C:/Users/jan/AppData/Local/Temp/essentials-opinion-selections-20261012-135027.
Skill guidance
unchanged; synchronization check found no stale files. No tests or commit/push.


## 2026-10-12 — Opinion filename scope (0.2.7)

Recorded Jan's naming rule: OpinLYR_Scene<SceneName>.usda for scene ownership,
including SceneDefault and SceneColorVariants; OpinLYR_<Purpose>.usda without
Scene for intentional sharing, with consumers documented. Updated contract,
structure definitions, README and skill; synchronization check found zero stale
files at 0.2.7. Rules-only update; no files renamed, scene changes or tests run.

## 2026-10-12 — Essentials links follow user-renamed Opinion files

Confirmed SceneDefault and SceneColorVariants Opinion files exist. Replaced old
Opinion filenames throughout Essentials text assets, including scene sublayers,
cc:opinionLayer, omni authoring/lock metadata, profile and guides. Preserved the
renamed Opinion files' content. Backups recorded in tool output under TEMP.
No tests, commit or push; naming rule and skill unchanged.

## 2026-10-12 — Opinion contributor suffix (0.2.8)

Added agreed author/team identifier after scene specification or shared purpose:
OpinLYR_SceneDefault_jph2.usda, OpinLYR_SceneColorVariants_jph2.usda, and shared
OpinLYR_<Purpose>_<Identifier>.usda. Underscore separator, lowercase extension;
identifier expresses contributor/working stream, not permissions or asset identity.
Updated contract, structure definitions, README and skill. Install sync/check
completed with zero stale files. Rules only: existing scene files and links were
not renamed. No tests, commit or push.


## 2026-10-12 — Essentials Opinion contributor suffix applied

Renamed both SceneDefault/SceneColorVariants Opinion files with _jph2 suffix; updated sublayer arcs, authoring targets, saved lock keys, profile and guides throughout Essentials. Existing Opinion contents preserved. Backup: C:/Users/jan/AppData/Local/Temp/essentials-jph2-20261012-141417. No scene geometry changes, tests, commit or push. Skill naming guidance unchanged.


## 2026-10-12 — Optional dot-separated Opinion identifier (0.2.9)

Identifiers are optional and omitted by default; when used the form is <base>.name.usda. Removed _jph2 from both Essentials Opinion filenames and updated references, metadata, profiles and guides, preserving contents. Updated contract, structure, README and skill. Backup: C:/Users/jan/AppData/Local/Temp/optional-opinion-id-20261012-141558. No tests, commit or push.


## 2026-10-12 — LayeredScene cleanup to 0.2.9

Implemented the agreed simple-leaf, optional-layer, Opinion/ConfigLyr and filename
rules in 01_LayeredScene. Four shape/interface files now sit in 010_ASS_USD;
shape preview content is inline and preserves the selected Omniverse baseline,
with declared Kit dependencies. Assemblies retain meaningful role/payload layers.
Ordinary selections moved to separate named Opinion files for each of 12 scenes;
generated Instanced/MotionGraphics configurations renamed ConfigLyr. Scenario
variant definitions and intentional masking overlays retained. Removed empty
Starter layers, empty asset Opinion files, redundant wrapper directories,
unused palette and note-only nested assembly scaffolds. Scene folder catalogue
and historical pipeline reports retained. Existing motion controls/Opinion edits
preserved. Updated bundled workflows, metadata and profiles. Replaced obsolete
README diagrams with a concise current guide; retained detailed operation
instructions in OPERATIONS.md. Root-level historical generators are not claimed
to reproduce this edited package; README makes that limit explicit.

Full pre-change backup: C:\Users\jan\AppData\Local\Temp\layered-cleanup-20261012-143533. Migration receipt:
examples/01_LayeredScene/_contracts/cleanup_0_2_9.json. USD stages opened to
reconstruct dependency/lock maps without USD warnings. No tests, generator run,
Kit visual review or benchmarks were performed. Skill 0.2.9 guidance unchanged;
install/check completed with zero stale files. No commit/push or TutorialBuilder
copy update.

### 2026-10-12 — Motion Graphics quickstart

Added examples/01_LayeredScene/MotionGraphics_QUICKSTART.md beside the scene,
with the existing-window Script Editor bootstrap, exact panel labels,
preset/apply/play sequence, steering controls, persistence explanation and
known viewport-refresh workaround. Linked from the package README and operation
guide. Inspected launcher/controller/panel source; no runtime test or scene
changes. Skill impact reviewed: this is a discoverability guide for an existing
workflow, with no new contract or skill requirements (version stays 0.2.9).
Commit/push remains paused at the user's request.


### 2026-10-12 — Combine Motion Graphics guides

Merged OPERATIONS.md into MotionGraphics_QUICKSTART.md at user request.
Startup steps remain first; detailed controls, diagrams, lifecycle, baking and
instancing instructions follow with navigation links. Removed the redundant
OPERATIONS.md and updated active README links. Updated inherited diagram labels
to the existing ConfigLyr/inline-material layout. Original guides backed up at
C:\Users\jan\AppData\Local\Temp\motion-guide-merge-20261012-144918.
Documentation only; no scene/runtime changes or tests. Skill guidance unchanged
(version 0.2.9); no new workflow capability or contract rule. Commit/push paused.

## 2026-10-12 — Contract consistency review (0.2.9)

Read-only audit of CompositionContract.md after the simple-leaf / minimum-structure
revision. Found wording conflicts or unresolved scope interactions to resolve in a
future authorized contract edit:

- CC-20 says its roles apply recursively to assets and that TransLyr remains
  mandatory when ordinary transforms are needed (line 431), while CC-00 and
  CC-03 allow leaf transforms inline and CC-02 scopes layer separation to composed
  packages. Clarify that the mandatory TransLyr rule applies to composed scopes,
  not intrinsic transforms in self-contained leaves.
- CC-00a requires a direct-open environment for every asset entrypoint (line 143),
  while CC-25 allows imported packages to remain behind an owned interface without
  certification against our role conventions (line 644). State whether preview
  lighting is a maintained-local-asset requirement or also an intake/adoption gate
  for opaque third-party packages, and how exceptions are recorded.
- The Essentials profile says numbered role folders, sibling stacks and Opinion
  authoring apply at scene and asset scope (line 101); its later minimal profile
  explicitly gives leaf files no work-layer stack or Opinion layer (lines 157-160).
  Scope the earlier sentence to scenes and composed assets.
- Opinion naming is prescribed as scene-specific or purpose-shared at line 187,
  but the recursive scaffold names `OpinLYR_default.usda` as the default target at
  line 650. Align the sample name or explicitly mark it as a placeholder/profile
  exception.
- The overview diagram labels Cube/Cone as a “self-contained leaf file” while
  showing an external shared material-library dependency (lines 57-61). CC-00c
  distinguishes self-contained asset content from dependency-complete delivery;
  use that terminology in the diagram too.
- The minimum-structure principle says only justified boundaries should remain,
  but directs composed packages to start with the full scaffold and remove unused
  folders/layers later (lines 3-6, 180). If the scaffold is a discovery checklist
  rather than a required creation step, state that directly to avoid encouraging
  unnecessary transient structure.
- CC-26 says to use the class-directory names throughout and “Retain” both
  `000_SOURCE` and `010_ASS_USD` (line 604), while CC-00/CC-25 exempt simple leaves
  from the full scaffold and allow asset grouping to be chosen by purpose. Clarify
  that names apply when a directory/category is present; source lanes are needed
  only when retained source inputs exist.

No contract or skill files changed and no tests were run. Skill 0.2.9 remains
version-aligned; this review found no new operational guidance requiring a skill
change. Kit rendering, imported-package sampling and profile-wide acceptance were
outside this text-only consistency review.

## 2026-10-12 — Composition simplicity clarifications (0.2.10)

Applied Jan's decisions from the consistency review:

- Leaves have no transform ops by default. Add a necessary intrinsic/pivot
  correction inline; ordinary transforms in scenes and composed packages use the
  owning TransLyr.
- Essentials folder/layer and Opinion workflow summary is scoped to scene roots;
  simple Cube/Cone leaves remain inline without work-layer stacks.
- New Opinion names express scene or purpose scope. OpinLYR_default.usda is
  explicitly retained only as an older convention, not a new scaffold default.
- The overview now presents Cube/Cone as leaf entrypoints with owned material
  choices and declared dependencies rather than calling them self-contained files
  while diagramming a shared library dependency.
- Owned direct-open assets default to an inline Environment sibling outside the
  default asset prim. An external shared environment remains optional when reuse
  justifies it. Opaque imported originals are not edited only to add previews;
  use an owned adapter or record the limitation when readiness is required.
- Every composed scene/asset starter provides the full scaffold; owners tailor the
  finished package. Class-directory names are exact when those directories are
  used. Source and asset lanes are not required for every leaf/project.

Updated CompositionContract.md to 0.2.10, README.md, PROJECT_STRUCTURE.md and
DT-05 in TOOLING_REQUIREMENTS.md. Updated semantic skill guidance and synchronized
the generated reference, manifest and personal installation with
`python tools/sync_composition_skill.py --install`; follow-up
`--check --install` reported zero stale files in both locations. No USD files or
examples were migrated, no tests or Kit visual checks were run, and no
commit/push was requested. Historical/profile-specific conventions remain where
identified; full scaffold generation tooling is still future work.


## 2026-10-12 — Direct names for simple leaf assets (0.2.11)

Applied Jan's naming distinction: `ROOT` identifies a composed entrypoint, not a
single leaf. Renamed the six Cube/Cone leaf entrypoints in examples 01 and 02 to
direct asset names (`Cube.usda`, `Cone.usda`, and `_ColorVariants` variants),
then updated USD references and Kit `omni_layer.locked` maps. Composed
`AssetROOT_CubeLofted`, `AssetROOT_ConeLofted` and DisplayPair entrypoints keep
their prefix; scene entries remain `SceneROOT_<Purpose>`.

Clarified CC-26, project layout, active example docs, and the skill naming rule.
Bumped the contract and synchronized skill version to 0.2.11. A USD-aware LoadAll readback opened all 14 scene entrypoints in examples 01 and 02
with zero composition errors. `sync_composition_skill.py --check --install`
reported zero stale files in the repository skill package and personal installation;
`git diff --check` passed. No tests, Kit render
review, commit or push were requested. Historical cleanup evidence retains old
filenames by design.


## 2026-10-12 — README opening tightened

Shortened the README opening to retain the composition principle, concise NVIDIA
Omniverse scope, and independent-proposal status. Moved Opinion naming, selection,
folder/resource grouping, preview and USDZ guidance to a compact Practical
authoring conventions section after the paradigm. No contract rule changed; the
composition skill was reviewed and needs no guidance change. The README's version
remains aligned with contract and skill 0.2.11.


## 2026-10-15 — ROOTS quick-start handout drafted

Added a standalone employee-facing quick-start manifest with the ROOTS mnemonic
and links to the legacy GoodStart scaffold generator, bounded Contract example
builder, minimal USD Essentials leaves, and layered-scene examples. Explicitly
distinguished the legacy scaffold from the current Contract profile and noted
the builder's reproduction limits. Linked the handout immediately after the
README's opening principle. No generator was run. Reviewed the composition
skill: no normative contract guidance changed, so no skill update is needed.


## 2026-10-15 — Scope-only reference organization and variant-safe placement (0.2.12)

Jan requested a contract rule that keeps unnecessary transform opinions out of
GeoLyr reference sites. CC-02 now prefers `Scope` for grouping-only nodes, but
requires preserving the referenced prim's type/interface. It distinguishes a
transformable Xform type from actually authored `xformOp:*`, `xformOpOrder` and
reset-stack properties. CC-06 places needed occurrence transforms on a distinct
parent path in TransLyr; the reference site stays free of local transform opinions
when the referenced asset variant controls the same transform properties. A move
to TransLyr alone does not resolve a same-prim-path strength conflict. Optional
TransLyr/VariLyr layers and grouping scopes are added only when the package needs
them.

Updated the main README/diagram version labels, PROJECT_STRUCTURE, the active
LayeredScene guide, skill workflow, and Sources evidence. Bumped Composition
Contract and skill to 0.2.12. Evidence: Pixar UsdGeomScope and UsdGeomXformable API
references and Authoring Variants tutorial (see SOURCES.md). No scene migration or
Kit UI verification was performed; the user's report that its Xform-creation
workflow authors transform opinions remains profile-specific. Ran
`python tools/sync_composition_skill.py --install` and
`python tools/sync_composition_skill.py --check --install`; both repository
artifacts and the personal installation are synchronized at 0.2.12. No USD
stage/readback was run because this was a documentation-only change with no scene
edits.


## 2026-10-15 — Correct reference-site rule (0.2.13)

Jan rejected the prior 0.2.12 recommendation to avoid an Xform reference site and
use Scope as a workaround. That recommendation confused the Xform prim type with
authored transform opinions and could break the asset interface's transformable
semantics. CC-02/06 now preserve the required reference-site type, including
Xform, and use Scope only for grouping. The cleanup rule targets accidental local
opinions Kit may add when authoring the reference: identity transform ops/order,
reset-stack values and invisible visibility, unless GeoLyr intentionally owns
them. Same-path TransLyr placement is allowed when no variant owns those same
properties; a distinct adjustment path is conditional on an actual ownership
conflict. CC-21 and both ownership tables were aligned with this rule.

Bumped the contract, README, LayeredScene guide and skill to 0.2.13. Updated
PROJECT_STRUCTURE, source provenance and this state record. The user-provided
screenshots are evidence of the described Kit workflow, not proof of behavior
across all Kit versions/profiles. No USD scene was changed and no Kit UI test was
run. Ran `python tools/sync_composition_skill.py --install` and
`python tools/sync_composition_skill.py --check --install`; repository artifacts
and the personal installation are synchronized at 0.2.13. `git diff --check`
passed. No USD stage/readback was needed because no scene files changed.

## 2026-10-15 — Y-up Omniverse teaching examples (0.2.14)

Jan requested Y-up across all current examples. Updated the Omniverse template,
LayeredScene and USD Essentials profiles together: stage metadata, leaf coordinate
corrections, environment orientation, scene/assembly placements, cameras, instance
layout, Motion Graphics generation and its baked clip now use Y-up while preserving
the intended scene layout. Updated active coordinate documentation and the
Composition Contract to state that changing `upAxis` metadata alone does not rotate
content, and that conversions belong at an owned package boundary.

The target is explicitly the repository's Omniverse teaching profile, not a
universal NVIDIA or SimReady axis rule. NVIDIA's Omniverse stage guide says Y is
the fallback and warns existing objects do not rotate with the metadata. SimReady
asset-creation guidance and some named requirements/profiles specify Z-up. Added
these links and the profile distinction to `harness/SOURCES.md`, the contract,
README and skill. Bumped the contract and maintained skill to 0.2.14.

Actual inspection: OpenUSD 26.08 `LoadAll` opened all 25 scene, leaf, composed
asset and Omniverse-template entrypoints; every stage resolved to Y-up and no open
failed. All 27 authored `upAxis` metadata layers under the examples/template are
Y. World bounds show the ground planes at Y=0 and Essentials cube/cone geometry
from Y=0 to Y=100 cm. The LayeredScene sample occurrences remain on the ground;
Motion Graphics readback reports 1,024 instances with vertical position varying
on Y. The rebake completed. `git -c core.whitespace=cr-at-eol diff --check` passed.

No Kit visual review, SimReady validator run, target-runtime test, general test
suite or performance benchmark was performed. Existing log evidence at
`harness/evidence/direct_root_kit.log` was present before this task and left
untouched. `python tools/sync_composition_skill.py --install` updated the generated
contract reference/provenance and installed the maintained skill;
`--check --install` reported zero stale files in the repository package and
personal installation at version 0.2.14.

## 2026-10-16 — Integrated opinion inspection and migration requirements

Jan asked whether the separately planned CW-03 Opinion Inspector/Routing and CW-04
Contract-Guided Bulk Migration should be one feature. Folded them into one staged
CW-03 capability: read-only inspection, destination/move preview, then explicitly
authorized application backed by the shared deterministic USD-aware core. The
roadmap now defines the authored-opinion table and category labels, ownership-aware
suggestions, coherent transform/material/variant handling, source/destination
comparison, revision checks, rollback and audit; the four workflow points are
called out as requirements, not implementation.

Added a narrowly scoped, opt-in GeoLyr cleanup action for confirmed accidental
neutral transforms and related host opinions. It preserves transformable Xform
reference-site types and intentional/non-neutral values; ordinary placement is
routed or left unresolved rather than deleted. Opinion remains a deliberate home
for selections/experiments and is not automatically cleared. The workflow shows
and verifies the active edit target. Recorded that Kit layer locks are UX
protection rather than filesystem ACLs, so external revisions must be detected.

Updated `harness/TOOLING_REQUIREMENTS.md`, `harness/SOURCES.md` with NVIDIA Kit
layer-state/EditTarget sources, and the skill's planned-tooling guidance. Contract
rules did not change; Composition Contract/skill remain 0.2.14.
`python tools/sync_composition_skill.py --install` updated the generated source
manifest and installed skill metadata; `--check --install` then reported zero
stale files in both the repository package and personal installation. No
extension, routing engine, repair script or tests were implemented or run.

## 2026-10-16 — Publish-prim and source-aware application requirements

Jan requested two Omniverse context-menu capabilities: open the exact composed asset
source in a configured external application, and publish a selected prim as its own
composition/flattened output/package with optional recomposition. Expanded CW-02 to
resolve the selected reference/payload arc or sublayer source and identify whether
the action opens a source layer, asset entrypoint, selected prim or composed preview.
The application registry must track app/build, USD capability, plugins, resolver
context and reload behavior; no Max/Maya/Houdini/Blender/Loki integration is assumed
to exist or support full USD round-trip.

Added planned CW-06 requirements in ROADMAP and TOOLING_REQUIREMENTS. The wizard
separates composition-preserving assets, flattened snapshots, file encoding and
USDZ packaging. It inventories authored/composed coverage, dependencies, variants,
load state, identity and bindings, supports a versioned target-paradigm registry,
and defaults to publish-only with reviewable/recoverable recomposition. Prim-level
insertion presents reference/payload; a sublayer contributes an entire LayerStack
and is a separate whole-layer workflow. Generic ZIP is transport, not USDZ.

Jan clarified that registry labels must match the comparison paper. Updated them to
the exact Section 21 names: Kitchen Set — film/animation scene and reusable asset
packages; NVIDIA DSX — AI-factory digital twin and SimReady delivery pipeline;
NVIDIA Isaac Sim Asset Structure 3.0 — configurable robot asset; and OpenUSD
GoodStart Composition Contract project/sample set 0.2.0 — nested scene and assembly
authoring. Kept USD WG `intent-vfx` — supplementary VFX workflow guide as the paper
labels it. The 0.2.0 label describes the comparison snapshot, while the current
contract is 0.2.14. Intent Gaming remains a separate future candidate, outside the
paper's comparison. Added the research and official OpenUSD mechanics/package links
to SOURCES.md.

These are tooling/workbench requirements only; normative CC rules did not change,
so contract and skill remain 0.2.14. Added the publish/source-launch workflow to
the skill and synchronized its generated provenance and personal installation
with `python tools/sync_composition_skill.py --install`; it updated the repository
manifest and personal skill metadata at version 0.2.14. The subsequent
`python tools/sync_composition_skill.py --check --install` reported zero stale
files in both locations. No extension, publisher, app adapter, tests, or
target-profile validator was implemented or executed. No commit or push was
requested.

## 2026-10-16 — Pipeline/startpoint and target-application boundary (0.2.15)

Jan asked to integrate `OpenUSD_GoodStart_Pipeline_nodes` into the Composition
Contract and described pipeline-produced USD starting layers followed by
Omniverse-authored contributions. Bounded read-only review covered only the
sibling Horizon Map, Composition Pipeline Vision, WP-E108 and USD BRep research.
Its working tree contained many pre-existing changes; it was left untouched.
No node/code was copied, and compatibility, licensing, runtime execution and
cross-repository persistence acceptance remain unassessed.

Added CC-29 and bumped the contract/skill to 0.2.15. CC-29 separates the optional
pipeline producer, the contract's composition/identity/evaluation rules, and
target-application authorship. It requires immutable source evidence, explicit
versioned startpoint manifests, stable governing identity, generated-output
ownership and regeneration diffs, and preserved downstream layers. The profile
declares when peer contributions use sublayers and when reusable packages enter
through Reference/Payload; it does not add a universal import layer or force all
pipeline outputs to be stronger/weaker than all application opinions.

Recorded the sibling USD BRep proposal as a pipeline capability: BRep Tessellate
first, then Primitive/Boolean only after gated evidence. NVIDIA's `omniSolid`
BrepArray schema is plugin/runtime dependent, not universally available core
OpenUSD geometry. NURBS/BRep solids, plugin/schema requirements and tessellated
mesh deliveries are distinct outputs. No node IDs or implementation requirements
were added to the sibling repository.

Updated README, roadmap, tooling requirements, source provenance, governance,
handover and skill. Refreshed active version labels to 0.2.15. The maintained
skill was reviewed and synchronized with `python tools/sync_composition_skill.py
--install`; the follow-up `--check --install` reported zero stale files in the
repository package and personal installation. `git diff --check` passed. No USD
tests, pipeline tests, Omniverse runtime, renderer delegate, or BRep package was
executed. Composition Contract is 0.2.15; implementation adoption and target
acceptance remain open.

## 2026-11-20 — Immutable-leaf-only USDZ policy & zero-compression rationale (0.2.16)

Jan requested updating the Composition Contract after reviewing the AOUSD Core
§16.4.1 / Apple Safari USDZ packaging mechanics: USDZ uses zero ZIP compression
(`STORE`) and 64-byte alignment so readers can memory-map (`mmap`) and slice
byte ranges directly (with internal `.usdc` layers and textures providing data
compression), whereas compressed `.zip` defeats direct access. Per Jan's policy
decision, USDZ delivery is an accepted optional workflow **only for leaf assets**
where the team is quite certain those assets will not be modified inside
themselves during production; scenes, composed assemblies, active multi-team
editing, heavy Omniverse RTX (`OVRTX`) streaming, and `OmniPBR`/MDL workflows
remain unzipped folder packages.

Updated `CompositionContract.md` (`CC-00d`, status/revision/diagram labels to
`0.2.16`), `README.md`, `ROADMAP.md`, `PROJECT_STRUCTURE.md`,
`harness/SOURCES.md`, and `skills/openusd-composition-contract/SKILL.md`. Kept
historical `examples/01_LayeredScene/README.md` (`0.2.15`) and the Section 21
comparison label (`0.2.0`) unchanged. Synchronized the skill package and
personal installation (`C:\Users\jhalu\.codex\skills\openusd-composition-contract`)
with `python tools/sync_composition_skill.py --install`, and verified zero stale
files in both locations via `python tools/sync_composition_skill.py --check
--install` (version `0.2.16`). No USD runtime or Kit tests were run; no commit
or push was requested in this repository.
