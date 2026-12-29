# Deterministic tooling requirements

**Draft 0.1. The capabilities below are planned, not implemented, except the first checker slice in [Contract checker 0.2.0](#contract-checker-020) and the [asset definition check](#asset-definition-check).**

The 0.1.1 example adds `tools/build_example.py`, a bounded author for a new fixture directory. It uses OpenUSD 26.08, refuses nonempty output, records files/hashes and reads back the five saved default entrypoints. This supplies preliminary fixture evidence for DT-01; it does not implement the general DT-01–09 core, enumerate inactive opinions, classify arbitrary scenes or certify the fixture. Example-specific JSON documents are draft inputs, not an accepted general schema.

We need repeatable scripts as the execution foundation. An LLM may explain findings or propose an ownership decision; it must not improvise USD repair operations for each run. A UI, MCP bridge or pipeline node should call the same core.

| ID | Requirement | Future acceptance evidence |
|---|---|---|
| DT-01 | Reproducible inputs: identify stage, contract/profile revision, USD version, resolver, dependencies, load rules, variants, session state and time range. | Same declared inputs produce equivalent stable reports, with volatile run metadata separate. |
| DT-02 | Read-only inventory through USD/Sdf APIs: authored specs and composed contributions, fields, selections, variant context, operation order, bindings, samples and provenance. | Inventory covers supplied fixtures; unavailable dependencies and excluded states are explicit. |
| DT-03 | Rule classification: apply CC IDs and explicit ownership/profile mappings; ambiguity becomes a finding, not a guessed repair. | Each finding identifies source, destination if known, rule, evidence and uncertainty. |
| DT-04 | Dry-run plan: exact field-level changes, affected dependencies, expected effect, conflict handling and preconditions; no source mutation. | Source content stays unchanged and a reviewer can reconstruct the proposed edits. |
| DT-05 | USD-aware candidate repair: preserve variant context, relative path anchoring, metadata/list operations and coherent transform operations/order. For composed packages, create/register the rightful TransLyr when an ordinary transform is needed; keep a needed intrinsic leaf transform inline. | Candidate and source-removal effects considered together; no flattening or collateral field deletion. |
| DT-06 | Explicit execution authorization; revision checks, rollback and audit for multi-file edits. | Interrupted/conflicting operations leave recoverable state; repeat application is idempotent. |
| DT-07 | Compare expected composed behavior across declared configurations, samples and load contexts. | Transforms, selections and resolved materials match expected outcomes or documented intentional changes; incomplete coverage is visible. |
| DT-08 | Shared core independent of Omniverse UI, agents and private pipeline backend. | Local standalone invocation and adapter invocation use the same input/output contract. |
| DT-09 | Bounded operation and reporting: deterministic ordering, explicit limits/errors, machine-readable findings plus readable summaries. | No silent skipped assets, swallowed failures or accidental whole-repository scans. |

These requirements elaborate CC-17 through CC-23. Future fixtures should include direct local opinions masking variants, parent/child placement, inactive branches, missing dependencies, referenced relative paths, animation ownership and conflicting destination fields. Tests are planned work requiring an implementation task; none are claimed here.

## Contract checker 0.2.0

`tools/contract_check.py` (0.1.0 on 2026-12-22, 0.1.1 on 2026-12-24, 0.2.0 on 2026-12-29) is the first slice of DT-03, DT-08 and DT-09: a read-only checker that turns precise contract rules into findings. Each finding names its rule, CC IDs, prim path and layer. It never writes USD. Ruleset pinned to contract 0.4.1; the report warns when the repository contract differs.

**Decision: standalone usd-core module, not custom rules for `usd-validate`.** NVIDIA's `usd-validate` (PyPI 1.24.0, 2026-12-02, Apache-2.0 AND CC-BY-4.0) is the stated standalone successor of `omniverse-asset-validator`; it needs only OpenUSD, and custom rules subclass `BaseRule`, register with `@register_rule` and report through `_AddFailedCheck(message, at, requirement, suggestion)`. Facts read from its PyPI and authoring/migration pages on 2026-12-22; the package was not installed or run here. Reasons for the standalone core:

1. DT-08 asks for one core independent of Omniverse UI, agents and private backends. usd-core 26.08 is already this project's authoring runtime, so the checker adds no dependency.
2. The rules need the contract profile (metrics, taxonomies, source-ID scope), the package's layer graph and the defining spec of each prim. A per-stage validator rule has no package or profile input.
3. Our exit codes separate check failure (1) from run failure (2); `usd-validate` returns 1 for issues and for an unwritable report.
4. An unverified dependency would make the first result depend on a tool not yet run here.

The rule functions keep `usd-validate`'s reporting shape (message, prim, requirement = CC IDs, suggestion = dry-run fix). A thin adapter can register the same functions as `BaseRule` subclasses later, so the 6.1 deck's fourth validator family can also run inside the NVIDIA tool. The adapter is not written.

**Severity and exit codes.** `reject`: the owner must decide or repair, no edit proposed. `fix`: a deterministic, behaviour-preserving field edit, reported as a DT-04 dry-run (`op`, `layer`, `spec_path`, `field`, `value`) and never applied. `advice`: a convention or evidence note that never fails the run. Exit 0 = no reject or fix; 1 = at least one; 2 = run failed (bad arguments, missing profile, unopenable stage, `--max-stages` exceeded, crash). Reports: JSON (`cc-check-report/0.1`: inputs with file hashes, USD version, profile, load rules, variant coverage; rules; summary; findings; not-checked list) and CSV. Findings are sorted and merged across entrypoints. Repeated runs on unchanged inputs gave byte-identical JSON.

**Scope (DT-09).** One package per run: its top-level `SceneROOT_*.usd*` files or `--entrypoint`; asset entrypoints are the in-package reference and payload targets those stages compose. No repository scan. Layers outside the package are listed, not checked. Saved variant selections only; LoadAll, plus LoadNone for the payload rule.

| Rule | CC | Checks | Safe fix |
|---|---|---|---|
| CCK-01 | CC-04, section 9 | Entrypoint composes without composition errors. A sublayer, reference or payload whose file is missing, is not USD or lies on a server that is not reached here is a reject at the file that refers to it, also in variants that are not selected | none |
| CCK-10 | CC-04 | `defaultPrim` set and valid | set it when exactly one root prim exists |
| CCK-11 | CC-31, CC-26 | Scene root named after the scene, not `/World`. Profile convention: CC-31 and the CC-01 template exception allow `/World`. Policy `off`/`advise` (default)/`require` via `--scene-root-policy` or profile `contract_check.scene_root_policy` | none: a rename is a namespace edit (CC-27) |
| CCK-12 | CC-04 | `metersPerUnit` authored and equal to the profile | author it when unauthored and the fallback equals the profile |
| CCK-13 | CC-04 | `upAxis` authored and equal to the profile | same |
| CCK-20 | CC-31 | Top-level scene prim is `assembly` or `group` | none: the choice is the scene owner's |
| CCK-21 | CC-31 | Asset root `component` for a leaf, `assembly` when it holds models | author the missing kind |
| CCK-22 | CC-31 | Every parent of a model is group-kind (PointInstancer subtrees excluded) | author `group` when the parent is defined in a GeoLyr or asset root of the package |
| CCK-23 | CC-31 | A consumer does not repeat or override a referenced asset's kind | clear a repeated (equal) kind |
| CCK-24 | CC-31, CC-05 | Kind readable above a payload while it is unloaded | author the kind on the spec that carries the payload |
| CCK-30 | CC-32 | `SemanticsLabelsAPI:<taxonomy>` on each asset root for each profile taxonomy, non-empty, `class` terms lowercase | none: labels come from the type owner |
| CCK-40 | CC-27 | `assetInfo` `sourceId` on each asset root; authority, kind and scope in `assetInfo` or the profile; scope equals profile `ontology.source_id_scope` | none: IDs are never invented |
| CCK-50 | CC-20 | Role-shaped layer names use the CC-20 catalogue, the CC-01 file table (`OpinLYR`, `ConfigLyr`) or the CC-22 DATA sublayers; profile `contract_check.extra_roles` may declare more. A sublayer without a role name is advice (CC-25 resource; accept via `contract_check.resource_layers`) | none: a rename touches arcs and lock metadata |
| CCK-51 | CC-26 | `SceneROOT_<Purpose>` scene entrypoints; no `Asset`/`ROOT` in a leaf name; `AssetROOT_` only on a layer with arcs (advice) | none |

**Materials, physics and sensors (0.2.0).**

| Rule | CC | Checks | Applies |
|---|---|---|---|
| CCK-60 | CC-10a | `outputs:mtlx:surface` leads to the OpenPBR node and `outputs:surface` to `UsdPreviewSurface`; each pair of the [mapping table](../profiles/openpbr-preview-mapping.json) shares one Material input or reads the same texture files | every Material below the default prim that the package defines. A reason in `contract_check.material_exceptions` (by prim path) turns its findings into advice |
| CCK-61 | CC-10b | Sensor class on the look Material, attribute names and types, words in the pinned table, `base` present | types: always. `base` when `contract_check.nonvisual_sensors` is true. Words when `contract_check.nonvisual_tokens` holds the pinned table (lists `base`, `coating`, `attributes`), else advice |
| CCK-62 | CC-10c | Look and contact values on separate Materials; no solver values in the layer block of the neutral base; a real physics material on each collider. Solver variant sets `PhysX`, `Newton`, `MuJoCo`: on the default prim, `Disabled` empty and default, `Enabled` with one payload, at most one active per stage. Each selection is tried in the session layer; it may show only its own solver's values on a physics material | separation and solver sets: always. A leaf for one solver may keep inline values with `contract_check.single_solver` (by prim path: `solver`, `reason`). Colliders when `contract_check.physics` is true |
| CCK-63 | CC-20a | Sensor prims in SensorLyr or a leaf, their render product in RenderLyr, no SensorLyr opinion on a material, schema pinned | when `contract_check.sensor_types` lists the prim type names. The tool knows no type names itself; `sensor_schema` names the extension and version |

None proposes a safe fix: values, classes and owners are the owner's decision. Materials beside the default prim are the direct-open preview and are not judged. Solver values are recognised by the attribute prefixes `physx`, `newton:` and `mjc:` and by applied schemas that start with `Physx`, `Newton` or `Mjc`. CCK-62 looks at them on physics materials only, not on colliders, bodies or scenes. A solver set inside an instance prototype is not switched. `newton:` values under MuJoCo are advice, because the SimReady matrix has no row for them. The payload of a solver set is not judged as an asset. SimReady metadata and payload paths (RV.002–RV.009) are not checked. Both examples have no sensors and no physics, so CCK-61 to CCK-63 ran on synthetic files only. On 2026-12-29 CCK-60 found the 16 example materials before their migration and none after it.

**Files that cannot be read (0.1.1).** 0.1.0 stopped with exit 2 at the first such file inside the package. Now each one is a CCK-01 finding and the rest of the package is checked. An address with `://` that does not open is never a pass: run the checker where the server can be reached. Repair these findings first, because metadata, labels or a source ID can stand in the missing file. As long as such a file is missing, CCK-10 proposes no `defaultPrim` and CCK-21/22/23 do not judge a kind that can stand in it. A file inside a `.usdz` is listed with the hash of its package. An unreadable scene entrypoint still ends the run with exit 2, now with a plain message. Missing textures are not checked. `tools/test_contract_check.py` holds the tests.

**First results (2026-12-22, usd-core 26.08).** Evidence in `harness/evidence/contract_check_2026-12-22/` (JSON, CSV, console text).

- `examples/02_USDEssentials_Minimal`: 6 stages (2 scene, 4 asset). PASS, exit 0: 0 reject, 0 fix, 2 advice (CCK-11: both scene roots are `/World`).
- `examples/01_LayeredScene`: 18 stages (12 scene, 6 asset). FAIL, exit 1: 1 reject, 0 fix, 13 advice. The reject is CCK-50: `ContentsLyr` (the DisplayPairLofted payload content layer) is not a catalogue role. Jan decides whether to add a role, declare it in the profile or rename it. Advice: CCK-11 on all 12 scene roots; CCK-50 on `Envs/OmniverseStandard/Environment.usda`, which the asset roots sublayer as their direct-open preview environment.

Negative checks on mutated scratch copies of both packages (not kept) produced the expected findings: composition error, defaultPrim, metersPerUnit, upAxis, scene kind, asset kind, a missing `group`, a repeated consumer kind, kind only below a payload, missing and capitalised labels, a missing source ID and an unknown role name. A defect inside an asset merges into one finding on the asset's layer, however many occurrences show it. The stage limit and a missing profile both exit 2. Not exercised: the CCK-10 single-root fix, CCK-51 rejects.

**Not checked:** CC-33 ports and connections; occurrence labels contradicting type labels; `cc:role` layer metadata against file names (the examples use `Opinion` and `OpinionLyr` and tag DATA sublayers `DataLyr`); unselected variant contexts; normal maps, texture colour space and the recorded mapping difference of a material; whether a sensor is computed by the renderer or the physics engine; transform and opinion ownership (CC-02/17–21); occurrence and physical-instance IDs; Kit or renderer behaviour. A pass is not conformance.

## Asset definition check

`tools/asset_definition.py` (2026-12-24, definition draft 0.2) is a small read-only tool beside the contract checker. It reuses the role catalogue, helpers and exit codes of `contract_check.py`. The [schema](../profiles/asset-definition.schema.json) owns the field rules and the help text. The [guide](../profiles/README.md#asset-definition) explains the fields, the tolerance and what is not checked. The tool adds what JSON Schema cannot say:

| Check of the definition | Result |
|---|---|
| A key is written twice, for example two owners for `MatLyr` | run failed, exit code 2. Plain JSON would keep the last one silently |
| A number is not finite; a text holds an invisible character, an outer space or a placeholder such as TODO; a source value begins with a drive, `\\` or `file:` | reject. In `source`, `-` and `NA` are allowed, because some systems use them as a revision |
| The asset name holds a role or file type; two parts have one supplier name; OpenUSD does not allow a part name | reject |
| A capability is not in the CC-20 role catalogue | reject |
| A goal differs from a profile ID of this repository only in case, spaces, `-` or `_`; it has another revision, is named twice or also stands in `not_fit_for` | reject |
| A goal names a profile of another registry, with "did you mean" when the name is similar; size or origin is not stated; the schema follows another Contract version | advice |
| Status is `trial` | advice, and reject with `--published` |

| Check of the USD file (`--published`) | Next step in the finding |
|---|---|
| A file is missing at or below the asset root | put it there or correct the path. If it is a USD file, the comparison stops here |
| A file on a server (`://`) cannot be opened from here | advice: run the check where the server can be reached. The comparison continues without size, origin and absent values |
| The preview environment (CC-00a) is missing as a sublayer | advice. The comparison continues |
| A point is not a finite number | the owner exports the mesh again |
| The file name is not the asset name | compare the right file or rename it |
| Kind, class or source is missing in USD | the owner writes it into the USD file |
| Kind, class or source differs | the USD file is authoritative: update the definition or correct the asset |
| Unit or up-axis is not written in the file | the owner adds it. The OpenUSD fallback is not accepted |
| A part is missing, switched off or only an `over` | add it, switch it on or define it |
| Size or origin is outside the tolerance | convert, turn or move the geometry, depending on the measured box. A turned cylinder, sphere or other basic shape is named, because its box can be too large |
| A role layer has no owner | name the owner |
| A layer looks like a role but is not in the catalogue | rename the layer first |

The exit codes are 0 pass, 1 findings and 2 run failed. A file that cannot be read gives 2 and does not stop the other files. The tool needs `jsonschema`, and `usd-core` for `--published`. The contract checker itself still needs only `usd-core`. `tools/test_asset_definition.py` holds the tests and builds its small USD files itself.

## Workbench and bulk cleanup delivery

CW-05 adds an embedded USDA scene editor in a dockable Omniverse panel. It shares source identity and revision handling with CW-01 and authored-spec navigation with the integrated CW-03 workflow. Require distinct text-buffer, in-memory Apply and persistent Save states, candidate parsing, stale-buffer detection, recoverable undo and explicit representation/format handling. It edits scene description and provides no script-execution function. Detailed requirements and proposed acceptance are in the [editor roadmap](../ROADMAP.md#cw-05--embedded-usda-scene-editor).

The [composition workbench roadmap](../ROADMAP.md#8-source-editing-and-composition-workbench) now defines CW-03 as one integrated Opinion inspection, routing and contract-guided migration capability; the former separate CW-04 migration feature is folded into it. CW-03 uses DT-01–09 end to end: inventory and classification (DT-01–03), plan and candidate edits (DT-04/05), authorization/recovery and behavior comparison (DT-06/07), shared UI-independent core and bounded reporting (DT-08/09). The Kit extension is the interactive front end; IDE/CLI adapters call the same core. Detailed UI and acceptance requirements remain planned; no general inspector, router, migration implementation or extension is claimed.

The integrated CW-03 capability includes a versioned catalogue of cleanup/routing recipes and resumable decision checkpoints. Under DT-03/04/06, unresolved ownership, destination/context, collision or behavior intent must produce a scoped needs-decision record before the affected edits are applied. Authorized unambiguous groups may execute under the declared batch policy. Persist decisions and source revisions; re-plan after decisions or changed inputs. Unattended invocation returns unresolved work explicitly. See the [checkpoint requirements](../ROADMAP.md#reusable-cleanup-scripts-and-decision-checkpoints) for grouping, recovery and proposed acceptance.

CW-02 is a source-aware application launcher: resolve the chosen reference/payload arc or sublayer row to the exact source, identify whether the user is opening a layer, asset entrypoint, referenced prim or composed preview, and launch only a configured, verified application adapter. Track app/build/plugin/resolver capabilities, source revisions and parent reload state; DCC USD support is not assumed to round-trip every schema or composition feature.

CW-06 adds prim-scoped publish-and-recompose workflows. Reuse DT-01–09 for source inventory, dependencies, identity, revision checks, plans, recovery and comparison. Keep composition-preserving output, flattened snapshot, file encoding and USDZ packaging as explicit separate choices; USDZ is a constrained package, not ordinary ZIP. A prim-level recompose action offers Reference or Payload. Sublayers compose whole LayerStacks, so full-layer contribution requires a separate operation. A versioned target-paradigm registry carries a profile's source/revision, domain, output recipe, resolver/runtime, validator, exclusions and acceptance evidence. It must not claim universal equivalence or conformance from a label alone. The initial registry entries and gating rules are in the [CW-06 roadmap](../ROADMAP.md#cw-06--publish-selected-prim-as-an-asset); no publisher or application extension is implemented.

## Pipeline-to-composition handoff

**Contract boundary:** [CC-29](../CompositionContract.md#24-pipeline-generated-startpoints-and-target-authoring) defines the source-pipeline → generated USD startpoint → composition contract → target-application handoff. A pipeline is an optional producer. It emits persisted USD plus a typed/versioned manifest and report; the composition profile declares layer/asset ownership, arcs, strength and target acceptance. The downstream scene remains inspectable without the producer UI/runtime.

For any producer adapter, require immutable Source identity/revision and a separate explicit Target; output hashes and dependency closure; governing IDs and source-to-USD mappings; USD/runtime/schema versions; units/up-axis; declared profile and layer/prim destinations; diagnostics; and a saved-stage read-back. Regeneration may update only producer-owned outputs after revision checks and candidate-versus-current comparison. Preserve target-application layers, surface overlaps and require a reviewed plan for namespace/identity/binding changes. A pipeline execution or manifest alone does not prove USD composition or consumer correctness.

A bounded source review of `OpenUSD_GoodStart_Pipeline_nodes_Priv` read its Horizon Map, Composition Pipeline Vision, relevant Roadmap item WP-E108 and USD BRep research. It did not inspect the full implementation, verify licensing/API compatibility, run the extension/nodes, or establish persisted Omniverse acceptance. Treat it as the current optional candidate only; no private code or credentials are included here. Any future adapter must meet DT-01–09/CC-29 and remain replaceable.

The sibling BRep research proposes one BRep Tessellate node before considering separate Primitive and Boolean operations. NVIDIA's [USD BRep project](https://github.com/NVIDIA-Omniverse/usd-brep) uses an `omniSolid` schema plugin for its BrepArray representation and supports NURBS-based boundary representation; this plugin/runtime is not baseline OpenUSD geometry support. Keep solid, USD BrepArray and tessellated mesh artifacts typed separately, versioned, unit-aware and independently validated. BRep roadmap WP-E108 remains deferred in the owning repository; this contract adds no node IDs or implementation scope.
