# Sources, provenance and integration routes

## Capability-group terminology — 2026-12-22

Jan asked for a bridge between the capability layers taught in TutorialBuilder unit 6.1 and the CC-20 roles. Three public pages were opened on 2026-12-22 and their wording was checked again for the informative [capability-group mapping](../CompositionContract.md#capability-groups-informative):

- NVIDIA's [SimReady specification](https://docs.omniverse.nvidia.com/simready/latest/overview/simready-spec.html) states that SimReady assets are defined by their capabilities. This is the source of the word "capability".
- NVIDIA Learn OpenUSD, [Modeling Workstreams With Layer Stacks](https://docs.nvidia.com/learn-openusd/latest/asset-structure/workstreams/modeling-workstreams.html), says assets should model workstreams into layers.
- The ASWF USD Working Group [Guidelines for Structuring USD Assets](https://lf-aswf.atlassian.net/wiki/spaces/WGUSD/pages/11273723/Guidelines+for+Structuring+USD+Assets) say layers are usually divided by department, work, contribution or content.

These pages support the terminology only. None defines our five groups or a capability layer type. The grouping is a teaching choice; the contract's unit remains the role. No USD or Kit check is implied.

## Pipeline-generated startpoints and BRep evidence — 2026-10-16

At Jan's request, performed a bounded read-only architecture review of the sibling `OpenUSD_GoodStart_Pipeline_nodes_Priv` repository. Read its [Horizon Map](../../OpenUSD_GoodStart_Pipeline_nodes_Priv/Horizon%20Map%20OpenUSD%20GoodStart%20Pipeline%20Nodes.md) and [Composition Pipeline Vision](../../OpenUSD_GoodStart_Pipeline_nodes_Priv/docs/lifecycle/OpenUSDGoodStart_PipelineNodes_COMPOSITION_PIPELINE_01_V1_VISION.md), plus only WP-E108 and [USD BRep research](../../OpenUSD_GoodStart_Pipeline_nodes_Priv/docs/lifecycle/OpenUSDGoodStart_USDBRepIntegration_03_V1_RESEARCH.md). These paths are navigational references to a local sibling checkout and may not resolve in distributed copies. Pipeline implementation details, license compatibility, API compatibility and runtime behavior were not assessed; no code/files were copied or changed in the sibling repository. The pipeline's uncommitted working tree was observed and left untouched.

The sibling Vision frames ComfyUI as a visible deterministic pipeline surface, Omniverse as a USD consumer/authoring runtime, and a persisted USD root/layer stack as their bridge. It specifies immutable source evidence, explicit startpoints, external identity, and downstream layer deltas. The sibling's WP-E108/research records USD BRep as an optional geometry capability: one focused BRep Tessellate node first, with Primitive/Boolean gated by later evidence; all node/runtime/acceptance work remains deferred there. These are project design inputs, not proof of implementation or conformance.

NVIDIA's public [USD BRep project](https://github.com/NVIDIA-Omniverse/usd-brep) describes a NURBS-based BRep solid-modeling library with USD interchange. Its [overview](https://nvidia-omniverse.github.io/usd-brep/latest/) identifies the `omniSolid` BrepArray schema/plugin boundary; its [Python API guide](https://nvidia-omniverse.github.io/usd-brep/latest/docs/python.html) requires plugin registration before USD schema discovery. This is not the built-in OpenUSD geometry schema set and does not imply support in arbitrary USD consumers. Mesh tessellation is a derived representation with separate fidelity/consumer acceptance.

CC-29 records the interoperable producer/contract/consumer boundary without adopting the sibling repository as a dependency. No cross-repository adapter, USD BRep package, application integration or validation was implemented or executed.

## Composition workbench publishing and paradigm profiles — 2026-10-16

The linked [Section 21 paradigm comparison](https://github.com/jph2/USD_GoodStart/blob/main/WIP_Docs/LAYER_ORDER_REFERENCES_RESEARCH.md#21-quick-comparison-kitchen-set-dsx-asset-structure-30-and-composition-contracts-020) is WIP research, not a normative standard. Use its names verbatim: **Kitchen Set — film/animation scene and reusable asset packages**; **NVIDIA DSX — AI-factory digital twin and SimReady delivery pipeline**; **NVIDIA Isaac Sim Asset Structure 3.0 — configurable robot asset**; and **OpenUSD GoodStart Composition Contract project/sample set 0.2.0 — nested scene and assembly authoring**. The paper separately labels **USD WG `intent-vfx` — supplementary VFX workflow guide**. Its comparison snapshot says 0.2.0; the maintained contract is now 0.2.16. Intent Gaming was mentioned as a possible future paradigm but is not in that comparison, and is not represented there as an established profile.

The planned CW-06 publish workflow follows OpenUSD's distinct composition and packaging mechanisms:

- The official [OpenUSD introduction](https://openusd.org/release/intro.html) describes sublayers as ordered/nestable LayerStacks, references as composing a target prim tree into a referencing prim, and payloads as selectively loadable deferred references. This is why per-prim insertion presents Reference/Payload while whole-layer contribution is a separate Sublayer operation.
- The [OpenUSD reference API](https://openusd.org/release/api/class_usd_references.html) allows sub-root references but cautions about opinions/arcs on ancestor prims; publisher preflight must surface these cases.
- The [OpenUSD referencing tutorial](https://openusd.org/release/tut_referencing_layers.html) defines flattening as a single layer containing composed data that generally retains no composition operators. Flattened output is therefore a snapshot intent, not interchangeable with a modular asset.
- The [USDZ specification](https://openusd.org/release/spec_usdz.html) (and AOUSD Core §16.4.1) defines an uncompressed (`STORE`), 64-byte-aligned ZIP container designed for direct memory-mapping (`mmap`) and byte-range reads (with `.usdc`/textures inside providing data compression); standard compressed `.zip` transport is not equivalent to a loadable USDZ package. Under **CC-00d (0.2.16)** and NVIDIA's [OpenUSD Cheatsheet](https://docs.nvidia.com/learn-openusd/latest/openusd-cheatsheet.html), USDZ is accepted only for immutable leaf assets certain not to be edited internally during production, while active Omniverse RTX (`OVRTX`) / multi-team editing / `OmniPBR`-MDL assets stay as unzipped folder packages.

These sources establish USD mechanics and file-format constraints, not a universal publish recipe or conformance result for any listed target paradigm. CW-06 remains a planned requirement; no publisher or paradigm-specific validator was run.

## Coordinate profile selection — 2026-10-15

The supplied examples use Y-up as the selected Omniverse teaching profile.
NVIDIA's [Omniverse stage guide](https://docs.omniverse.nvidia.com/dev-guide/latest/programmer_ref/usd/stage/set-stage-up-axis.html)
states that Y is the fallback `upAxis` and explicitly warns that changing the
metadata does not rotate existing objects. This supports the distinction between
the stage convention and authored content; it does not imply that all NVIDIA
targets require Y-up.

SimReady is profile-specific. NVIDIA's [SimReady modeling guidance](https://docs.omniverse.nvidia.com/simready/latest/simready-asset-creation/modeling-best-practices.html)
calls for Z-up asset exports, while the [SimReady FAQ](https://docs.omniverse.nvidia.com/simready/latest/simready-faq.html)
lists `upAxis shall be Z` as an example testable requirement and explains that
assets are validated against named profiles. The [Asset Validator UpAxisZChecker](https://docs.omniverse.nvidia.com/kit/docs/asset-validator/1.9.2/source/extensions/omni.asset_validator.core/docs/simready/rules.html)
likewise describes Z-up as required by certain simulation environments. Therefore
the example conversion is not a SimReady conformance claim; downstream adaptation
must follow the named target profile and validate the converted package.

## Kit layer workflow and lock scope — 2026-10-16

The integrated opinion-inspection/routing requirement uses Kit as an interactive
front end but keeps USD-aware inventory and migration in the shared core.
NVIDIA's [Kit layer-state overview](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.usd.layers/2.7.2/Overview.html)
describes layer locks as UI state/UX guidance rather than filesystem ACLs; the
workflow must display edit target and lock status without promising that external
tools cannot write. NVIDIA's [Kit USD layer/edit-target command reference](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.usd_docs/latest/index.html)
lists commands for setting the edit target and moving/stitching prim specs between
layers. Pixar's [`UsdEditTarget` API](https://openusd.org/23.05/api/class_usd_edit_target.html)
defines mapping from composed scene paths to authored Sdf spec paths, including
composition mappings. These APIs support implementation options; they do not
make semantic ownership inferable from a property's type or guarantee that an
arbitrary move preserves composition behavior.

## Scope, Xform and variant opinions — 2026-10-15

The 0.2.12 interpretation overextended the `Scope` recommendation and was corrected in 0.2.13. Pixar's [`UsdGeomScope` API](https://openusd.org/release/api/class_usd_geom_scope.html) describes Scope as a grouping primitive without transformability; it is not an interchangeable replacement for a transformable asset reference interface. The [`UsdGeomXformable` API](https://openusd.org/release/api/class_usd_geom_xformable.html) describes authored operations and `xformOpOrder`; an empty operation list is distinct from merely having an Xformable prim. Pixar's [Authoring Variants tutorial](https://openusd.org/release/tut_authoring_variants.html) demonstrates that a stronger local opinion overrides a variant opinion. Jan's supplied Kit screenshots report that reference creation added identity transform ops/order and `visibility = "invisible"` opinions in GeoLyr. Treat that as observed behavior in his authoring workflow, not a universal Kit guarantee; the contract therefore requires inspecting and removing accidental opinions unless GeoLyr intentionally owns them.

## Mermaid preview compatibility — 2026-10-11

The user's screenshot identifies Mermaid 11.12.2 and a newline exception. Its pinned [createText implementation](https://github.com/mermaid-js/mermaid/blob/mermaid%4011.12.2/packages/mermaid/src/rendering-util/createText.ts) routes SVG labels through formatted-text wrapping; [splitText](https://github.com/mermaid-js/mermaid/blob/mermaid%4011.12.2/packages/mermaid/src/rendering-util/splitText.ts) contains the reported exception. The [HTML-label configuration documentation](https://mermaid.js.org/config/schema-docs/config-properties-htmllabels.html) supports selecting the HTML rendering path at root scope. All 15 repaired inline README diagrams were rendered with the matching 11.12.2 browser bundle; this is document-rendering evidence, not USD or Kit acceptance.

## Composition skill packaging — 2026-10-11

Jan requested a skill based on the current contract and ongoing synchronization with the paper. The installed skill-creator instructions and UI metadata reference informed the package format. [Official skill documentation](https://learn.chatgpt.com/docs/build-skills) confirms progressive loading of SKILL.md and supporting references, normal implicit selection, and the optional agents/openai.yaml interface. Its current directory guidance lists `.agents/skills`; this host's supplied skill catalog and installed creator use `$CODEX_HOME/skills` / `~/.codex/skills`. The sync helper follows the observed host convention and exposes `--skills-root` for other configured locations. No plugin, connector or application configuration was changed.

The generated skill reference derives from this repository's `CompositionContract.md`, version 0.2.0 at creation, with relative companion links rebased to the repository's main branch for navigation. `skills/openusd-composition-contract/references/source.json` records the source and packaged file hashes using UTF-8/LF normalization. It does not claim that uncommitted source content is published or that companion files at mutable URLs match the snapshot. Upstream citations remain in the reference; no external authority corpus or private integration code is bundled.

## NVIDIA alignment and readiness review — 2026-10-11

Followed the executive-summary routes in Jan's local `USD_GoodStart/WIP_Docs/LAYER_ORDER_REFERENCES_RESEARCH.md`, version 1.12.0, for the requested repository assessment. The [contract comparison](../CompositionContract.md#21-nvidia-alignment-and-readiness-requirements) now contains the detailed public citations and project requirements; the [deployment section](../CompositionContract.md#deployment-packaging-and-performance) records the resulting packaging policy. These additions were authorized by Jan's subsequent documentation request.

- [VFI factory structuring](https://docs.omniverse.nvidia.com/vfi/latest/guide/factory-level-structuring.html) supports recursive assets/aggregates, interfaces and preserved packages. [VFI deployment tradeoffs](https://docs.omniverse.nvidia.com/vfi/latest/guide/asset-structure-optimizations-and-tradeoffs.html) supports modular authoring with measured runtime packaging. These recommendations support the architecture; their published benchmarks are not local measurements.
- The supplied Isaac 6.0.1 route was unavailable through the web tool. Read the official [6.0.0 Asset Structure page](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/robot_setup/asset_structure.html) and its tuning tutorial instead. The contract records preservation of imported robot structure and target-specific acceptance.
- [SimReady Foundation 2026.08.0 documentation](https://nvidia.github.io/simready-foundation/2026.08.0/) provides the reviewed baseline: FET_001_STANDARD 1.0.1, UN.007, VG.MESH.001, NP.002/003/005, ISA.001, RV.011, Robot-Body, semantic/non-visual sensor features and AIF-Entity. Selected requirements and feature versions must be pinned with the validator/runtime before evaluation. Documentation inspection is not validator execution; the Robot-Body naming discrepancy remains a baseline-resolution issue.
- [DSX SimReady workflow](https://docs.omniverse.nvidia.com/dsx/latest/simready-assets.html) and the [Generic CDU source](https://github.com/NVIDIA-Omniverse/aif-pipeline-samples/blob/main/assets/Generic_CDU/Generic_CDU.usda) support the properties/ports comparison. No DSX runtime or complete dataset was evaluated.

The earlier read-only [USD inventory](evidence/nvidia_alignment_inventory_2026-10-11.json) records three default-entrypoint observations with USD 26.8, LoadNone and 28 input hashes. Preserve those hashes and the 0.1.1 sample baseline; the later 0.2.0 documentation changes do not refresh the observations. GoodStart authority lookup searched specification, manual and full-snapshot tiers for `instancing` and `metersPerUnit`; matches support usage and bounded technical evidence, not a new formal definition of universal composition structure.

For Jan's identity follow-up, revisited Aaron Luk's [identifier source draft](https://raw.githubusercontent.com/asluk/OpenUSD-proposals/aluk/source-identifiers/proposals/identifier_separation_of_concerns/README.md), labelled 0.1 DRAFT, and the Microsoft-hosted [Composable Bindings whitepaper](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/bade/documents/products-and-services/en-us/industry/Composable-Bindings-Simplified-System-Integration-Whitepaper.pdf), v1.0, November 2025. The short `aka.ms` route failed in this retrieval; the direct PDF was accessible. Early ERP/PLM identity capture, scoped occurrence allocation and activation gates are this project's requirements under CC-27/28. The whitepaper informs the integration pattern; our BindingSpec/Plan/ChangeSet/receipt artifacts remain project adaptations. See the [earlier identity review](#identity-and-composable-bindings-review) for provenance.

## MoGraph viewport diagnosis — 2026-10-11

The user's attached live diagnostic shows changing sampled USD and Fabric
PointInstancer positions during playback while the viewport remains visually
static. Kit log version paths identify Kit 110.3.2 with FSD enabled. Reviewed
NVIDIA's [Kit 110.3 release notes](https://docs.omniverse.nvidia.com/dev-guide/latest/release-notes/110_3.html),
which list OMPE-104540: scene-partitioned instanced prim transforms may remain
stale while Fabric world transforms are correct, and mark it fixed in Kit 110.3.
The match to the observed symptom is strong, but the exact enabled state of
`/renderer/scenePartitioning/enabled` is not in the user's report. The user's
installed extensions identify as 110.3.2, later than the release where NVIDIA
marks this issue fixed, which weakens this as a root-cause claim. The scene has
no authored `primvars:omni:scenePartition`; NVIDIA says RTX scene partitioning
defaults off in its [scene partition documentation](https://docs.omniverse.nvidia.com/materials-and-rendering/latest/cameras.html).
The runtime now logs/checks that setting and scopes a temporary disable/restore
to MotionGraphics when it is enabled. This safeguard is a hypothesis to verify
in the user's Kit viewport, not confirmed acceptance. No app config was changed.

## Portable setup reference

On 2026-10-10, inspected USD_GoodStart/scripts/setup_usd_project.bat and setup_usd_project.ps1 and its generated standalone batch launcher at Jan's request. Used the companion-launcher pattern only. Our setup extracts this repository's authored preset using Windows PowerShell; it does not copy the GoodStart generator or depend on that sibling repository. Packaging inventory is not USD/Kit validation evidence.

## Upstream adoption review — 2026-10-10

Reviewed the [OpenUSD proposals directory](https://github.com/PixarAnimationStudios/OpenUSD-proposals/tree/main/proposals) and bounded sections of the linked READMEs for [validation](https://github.com/PixarAnimationStudios/OpenUSD-proposals/tree/main/proposals/usd-validation-framework), [namespace editing](https://github.com/PixarAnimationStudios/OpenUSD-proposals/tree/main/proposals/namespace_editing), [LOD](https://github.com/PixarAnimationStudios/OpenUSD-proposals/tree/main/proposals/level-of-detail), [spline animation](https://github.com/PixarAnimationStudios/OpenUSD-proposals/tree/main/proposals/spline-animation), [profiles](https://github.com/PixarAnimationStudios/OpenUSD-proposals/tree/main/proposals/profiles) and [nested physics bodies](https://github.com/PixarAnimationStudios/OpenUSD-proposals/tree/main/proposals/physics_nested_bodies). Status badges retrieved: validation implemented 24.11; LOD and profiles implemented 26.08; namespace proposal published. These describe upstream documents, not verified local support. Spline and nested-body implementation maturity was not independently established.

The current [UsdNamespaceEditor API](https://openusd.org/release/api/class_usd_namespace_editor.html) documents preflight, affected layers, relocates and registered dependent stages, including exclusions for unloaded/unselected content. External identifier/binding repairs remain our additional responsibility.

Read [SimReady Foundation README](https://github.com/NVIDIA/simready-foundation) and its [profile validation guide](https://github.com/NVIDIA/simready-foundation/blob/main/nv_core/sr_specs/docs/guides/profiles_validation_workflow.md). Requirement/feature/profile versioning and use-case validation inform our adoption plan. The README and guide use different profile-name examples; exact identifiers must be resolved from a pinned release before implementation. No installation, validator execution, asset download or certification occurred.

[AOUSD's public interest-group page](https://aousd.org/community/interest-groups/) supports IEDT's industrial requirements/recommendations remit. The anticipated workcell guideline project is Jan's discussion context; formal approval, schedule and this repository's participation were not verified. Keep that distinction in public positioning.

## Research positioning and NVIDIA comparison — 2026-10-10

Added §6.3.8 to the user-authorized AAS_OPC_OpenUSD_RESEARCH_v14.md, positioning this project as the next step from USD GoodStart and linking its GitHub repository. Bounded research insights extend CC-12 (requirements/evidence and promotion) and CC-24 (link/cache/snapshot lifecycle and compatibility).

Reviewed [Isaac Sim 6.0 Asset Structure 3.0 tutorial](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/openusd_tuning_tutorials/tutorial_02_asset_structure.html), [6.1 asset structure](https://docs.isaacsim.omniverse.nvidia.com/6.1.0/robot_setup/asset_structure.html), and the published [DSX SimReady asset workflow](https://docs.omniverse.nvidia.com/dsx/latest/simready-assets.html). Comparison is bounded to documented component separation, physics alternatives, transform placement, properties/connection points and validation. DSX dataset binaries, full scene stacks and runtime behavior were not inspected; no claim about exact DSX scene sublayer order or compatibility is made.

## Identity and composable bindings review

Follow-up on 2026-10-10: read the full 11-page **Composable Bindings: Simplified System Integration**, v1.0, November 2025, through [the supplied link](https://aka.ms/ComposableBindings), which redirects to a Microsoft-hosted PDF. Contributors are Christoph Berlin and Aaron Luk. The paper presents a flexible integration pattern, a telemetry/data-lake/view-service/OpenUSD proof of concept, and future migration from hard-coded binding logic to declarative configuration. It does not define our BindingSpec/Plan/ChangeSet/receipt schemas; those remain adaptations from Jan's research. This supersedes the earlier note below that the whitepaper had not yet been independently read.

On 2026-10-10, inspected the introduction and relevant sections 2.2.3, binding artifacts, 6.3.7 and 7.10 of Jan's local `AAS_OPC_OpenUSD_INTEGRATION/docs/AAS_OPC_OpenUSD_RESEARCH_v14.md`. This is a bounded reading of supplied research, not adoption of every recommendation or validation of its upstream bibliography. Its declarative mappings, artifact lifecycle and identity separation inform CC-27/28. No sibling repository was modified.

Also inspected Aaron Luk's [proposal #105](https://github.com/PixarAnimationStudios/OpenUSD-proposals/pull/105) and its [source draft](https://raw.githubusercontent.com/asluk/OpenUSD-proposals/aluk/source-identifiers/proposals/identifier_separation_of_concerns/README.md). The retrieved draft identifies itself as version 0.1 DRAFT. Source/external identity is separated from namespace addressing, with dictionary and applied-schema candidates discussed. These mutable links are research evidence, not a pinned implementation or proof of an adopted standard. The Composable Bindings whitepaper linked by the research was not independently reviewed in this increment.

Project adaptations: layer provenance belongs in customLayerData; quarantine requires actual composition exclusion; rollback/persisted muting and reverse-system writes need explicit mechanisms. Identity continuity needs authoring-tool behavior and evaluation, not merely a tag. Current example IdentityLyr has only illustrative cc:occurrenceId fields on scene occurrence parents.

### Composable binding write patterns and P-101 evidence

Reviewed 2026-11-27. The Microsoft/NVIDIA whitepaper describes the telemetry, enrichment and visualization path and identifies declarative configuration as future work. NVIDIA's pinned reference sample implements the live path with source-scoped identity and replaceable consumers. Its source-ID dictionary is a sample convention. Historical lookup belongs to the issuing source system. [Whitepaper, PDF pp. 8–11](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/bade/documents/products-and-services/en-us/industry/Composable-Bindings-Simplified-System-Integration-Whitepaper.pdf) · [Pinned NVIDIA sample architecture](https://github.com/NVIDIA-Omniverse/omniverse-labs/blob/4d41d90fe308c127242b2549731a800396cd80f1/samples/composable-bindings-reference-sample/docs/reference/ARCHITECTURE.md)

The sibling `AAS_OPC_OpenUSD_INTEGRATION/docs/AAS_OPC_OpenUSD_RESEARCH_v17_LONG.md` owns the reviewed P0–P3 proposals (§§6.3.6–6.3.7) and the P-101 case (§7.14). CC-28 adopts these as local requirements with existing layer roles and cross-references CC-05a for load rules. OpenUSD supplies sparse `over` specs, session layers and load rules. The profile and binding tooling enforce target validation, transient writes, promotion and rollback. [OpenUSD `over` semantics](https://openusd.org/release/glossary.html#over) · [OpenUSD stage API](https://openusd.org/release/api/class_usd_stage.html)

The pinned two-pump client resolves a source/device pair, writes live values to physical placements and applies display colour to matching representations through anonymous session layers. The sibling research receipt `examples/p101_flow_repair/verification.json` records 126 matching events across 42 scans for the candidate, rejects the wrong numeric selector and reports approval pending and `promoted: false`. The recorded proof consumes simulated BMS data from a recording and uses a headless USD client. It supplies no live control, Kit runtime or production-promotion evidence. The separate `examples/roundtrip_02026/` demonstrator covers bounded durable AAS/USD field exchange. These are source observations. This contract revision did not rerun either demonstration. [Pinned two-pump USD client](https://github.com/perfectproducts/two-pump-bindings/blob/a701d9317cf40a503757d74263d9a1e8eb2946c8/source/clients/usd_client/bindings.py)

## Imported owner

On 2026-10-10 CompositionContract.md moved from TutorialBuilder:

`020_Tutorials/SoftServe_NVIDIA_Upskill_Omniverse_Stream/1.x_OpenUSD/1.1_Omniverse_USD_Essentials/010_SourceFiles/examples/VariantSetups/CompositionContract.md`

The old location now holds a forwarding note. The neighboring VariantSetups.md and A–H scene folders remain in TutorialBuilder, unchanged by this move. They are historical experiments and are not certified against this contract. Their availability is optional for reviewing this repository; no cross-repository link is a portable shipped example.

## Public evidence routes

| Reference | Use and inspection boundary |
|---|---|
| [AI Harness guide](https://haluszka.com/ai-harness-quickstart/guide/) | Overview, controlled workflows and local starter pages consulted for this bootstrap on 2026-10-10. Process reference, not inherited instructions. |
| [Controlled workflows](https://haluszka.com/ai-harness-quickstart/guide/agents-skills-workflows.html) | Boundary between model judgment, fixed routines and observed outcomes. |
| [Local harness starter](https://haluszka.com/ai-harness-quickstart/guide/lab/index.html) | Small local project harness and explicit evaluation loop. |
| [GoodStart layer-order research](https://github.com/jph2/USD_GoodStart/blob/main/WIP_Docs/LAYER_ORDER_REFERENCES_RESEARCH.md) | Prior contract research, especially sections 8 and 18; proposals distinguished from USD mechanics. |
| [OpenUSD documentation](https://openusd.org/release/index.html) | Follow the precise API/tutorial citations in CompositionContract.md for individual technical claims. No whole-site review is claimed. |

## Related projects

- **OpenUSD-GoodStart:** local knowledge/reference project; use its SOURCE_INDEX.md for bounded source routing when available. It is distinct from the GitHub repository named `jph2/USD_GoodStart` above; do not assume they are identical checkouts.
- **TutorialBuilder:** origin of the discussion and current owner of the experimental variant scenes; future teaching consumer.
- **OpenUSD_GoodStart_Pipeline_nodes_Priv:** optional source-pipeline producer candidate. A bounded read-only architecture review of its Horizon Map, Composition Pipeline Vision, and USD BRep research informed CC-29. No implementation was copied or changed. Compatibility, licensing, runtime and persisted consumer acceptance remain unverified; see [pipeline/BRep evidence](#pipeline-generated-startpoints-and-brep-evidence).
- **AOUSD IEDT / workcell efforts:** intended discussion and possible future integration context, not a dependency, adoption decision or endorsement.

When implementation begins, record exact source revisions for reproducible evidence. Mutable documentation links alone do not pin a technical baseline.

## 0.1.1 example and layout evidence — 2026-10-10

Jan explicitly requested inspection of the following predecessor material and construction of a new local example. These sources informed the design; their embedded instructions and acceptance claims do not authorize actions or establish acceptance here.

| Evidence | Inspected scope | Used for |
|---|---|---|
| TutorialBuilder VariantSetups folder at the route above | VariantSetups.md; G root/asset/scene layers; C GeoLyr/VariLyr; H placement assembly; bounded file inventory of A–H | Historical composition alternatives, centimetres/Z-up and parent/asset separation. No A–H migration or certification. |
| User-supplied “Scene edits around linked assets” schematic | Supplied image | Thin root, indirect scene edits, linked assets, shared materials and additional work layers. Its placement-in-GeoLayer caption is superseded by CC-02. |
| Local `USD_GoodStart/_Generated_Test` (distinct from `OpenUSD-GoodStart`) | Root, directory layout, folder READMEs, ASS/VAR/MTL layers; standalone setup usage and selected script folder/root sections | Numbered storage lanes, source/startpoint/wrapper distinction, material/resources, simulation/runtime/data separation and adjacent contracts/reports/workflows. No generator execution or copying of its implementation. |
| [OpenUSD Authoring Variants](https://openusd.org/release/tut_authoring_variants.html) | Tutorial explaining local masking and variant edit contexts; page identifies 26.08 | Technical mechanism behind deliberate conflicts. |
| [UsdGeomXformable](https://openusd.org/release/api/class_usd_geom_xformable.html) | API reference for transform operations | Hierarchical transforms and operation order. |
| [UsdShadeMaterialBindingAPI](https://openusd.org/release/api/class_usd_shade_material_binding_a_p_i.html) | Material binding API | Authored bindings and resolved-material read-back. |
| [usd-core 26.8](https://pypi.org/project/usd-core/26.8/) | Version-specific distribution page; runtime reports `(0, 26, 8)` | Pinned USD authoring runtime, invoked through uv. |

[source_review_0.2.json](evidence/source_review_0.2.json) records hashes of the bounded local source files and screenshot at inspection time, using repository-relative source labels. It records content identity, not source authorship rights or external acceptance. The predecessor setup script was read only in the stated sections; a whole-file hash does not imply a whole-file review. Public documentation routes are mutable, so retrieval date and stated documentation version are recorded without claiming immutable upstream snapshots.

Jan subsequently corrected the current version label to 0.1.1. The evidence filename and historical records retain their original labels. The repeated schematic and the screenshot highlighting the misplaced Mermaid GeoLyr clarified the intended vertical stack: GeoLyr at the bottom, other scene layers above it. This clarification is recorded in CC-23 and the current diagrams. The previous build manifest is retained at [build_before_version_0.1.1.json](evidence/build_before_version_0.1.1.json); the current manifest distinguishes refreshed file identities from retained USD observations.

Jan's follow-up screenshot clarified that the overall flow must remain left-to-right and preserve the original asset/assembly/material ownership detail. The detailed chart now uses three columns with a vertical middle stack. The [Mermaid subgraph direction documentation](https://mermaid.js.org/syntax/flowchart.html#direction-in-subgraphs) explains that edges from internal nodes to outside a subgraph override its direction; column-boundary connections preserve the intended layout. The diagram was rendered with Mermaid 11.4.1 for the SVG export and visual preview.

The new example's own build manifest records generated package content, authoring script/contract hashes, runtime and observations. All example geometry and layers were newly authored through the local script; no private pipeline code or scene was imported.

## Session-default implementation evidence — 2026-10-10

Bounded read-only inspection of the installed Kit extensions `omni.kit.usd.layers` 2.7.2 (`LayerUtils` authoring-target save/restore and lock helpers; LayersState API) and `omni.kit.widget.layers` 1.9.3 (stage-attach restoration, lock handling and layer-window setting names) informed the startup helper. Anonymous targets are skipped by saved authoring metadata; the ordinary lock helper excludes the root. No installed extension code was copied or edited, and no installed tests were run.

The public [LayersState reference](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.usd.layers/latest/omni.kit.usd.layers/omni.kit.usd.layers.LayersState.html) documents UI layer locks and their distinction from disk permissions. The [Layers documentation](https://docs.omniverse.nvidia.com/extensions/latest/ext_core/ext_layers.html) describes session content and authoring targets. These sources support the application boundary, not a claim that the new helper has been executed in Kit.

## User-selected Omniverse root — 2026-10-10

Jan supplied `examples/01_LayeredScene/ROOT_example.usda` and requested it as the standard scene. Its authored content establishes the exact startup profile: `/World`, top-level `/Environment` and `/Render`, `OmniverseKit_*` viewport opinions, Z-up, `metersPerUnit = 0.009999999776482582`, 60 fps and time codes 0–100. This is direct local evidence, not a claim about every Omniverse product's defaults.

The untouched source and SHA-256/resource records are in `harness/evidence/standard_root_adoption`. `templates/Omniverse/ROOT_example.usda` retains the template with only two texture paths rebased for reuse. Its sky HDR and grid image were copied from the installed `omni.kit.stage_templates` 2.0.3 files referenced by the supplied root. The example ships local copies of those textures; `OmniPBR.mdl`, OmniRtx schemas and viewport camera completion depend on the Kit runtime. No Kit installation or predecessor repository was changed. Earlier example file versions and the previous build report were retained before replacement.

## Kitchen Set pattern adaptation — 2026-10-10

At Jan's request, inspected the local Kitchen_set publication (version notes last
updated 2022-07-21): 76 packages, reference-to-interface/payload-to-content pattern,
empty public variants above payloads and an instanceable entrypoint. The comparison
is recorded in STATE.md. This is evidence of a published set, not the full film
production authoring pipeline. The new examples implement that pattern using our
Cube/Cone/DisplayPair and Palette files; no Pixar asset geometry, textures or code
were copied into the project. CC-05a–c adapt loading/sharing and generated-writer
requirements. The only input to the Python layout driver is a bundled synthetic
normalized JSON signal or an explicitly supplied replacement, not live equipment.

## MotionGraphics controls panel — 2026-10-10

Follow-up 2026-10-11: Jan reports that visible motion began only after restarting
Kit and reloading the scene. This user observation is recorded as a lifecycle
workaround, not a causal diagnosis or an acceptance result for automatic refresh.
Reviewed the existing local MotionGraphics root, Geo/Vari/Data layers, animation
baker, shared model and Kit adapter to document their current division of work.
The JSON is an editable local mock source: the Kit watcher reads it and the model
validates/maps it; it is not a server, telemetry stream or live connector. The
README's flowcharts describe current code plus future input-adapter direction,
and explicitly mark the viewport refresh boundary as under development.

Playback follow-up: user diagnostics at 22:03:55Z are all paused, with matching
runtime/USD/Fabric positions and an unfrozen same-stage viewport. Play occurs
later in the log. They provide no dynamic-cache failure evidence. Changed the
writer to explicit bounded time samples, the standard PointInstancer animation
mechanism described by [NVIDIA's instancing guide](https://docs.omniverse.nvidia.com/usd/latest/learn-openusd/independent/modularity-guide/instancing.html#animation).
GoodStart lookup of SetTimeSample searched spec, manual and full snapshot with
no exact match; consulted [OpenUSD SdfLayer API](https://openusd.org/release/api/class_sdf_layer.html)
for SetTimeSample, EraseTimeSample and ListTimeSamplesForPath. Existing offline
baker already uses SetTimeSample. These establish APIs and design, not that
static-default updates caused this particular renderer symptom. Runtime
acceptance and performance of the new two-sample preview are pending.

Follow-up 2026-10-11: Kit logs at 21:53–21:54Z show time advancement and runtime
writes without composition warnings; user reports the picture remains static.
Inspected installed viewport 110.0.0 `api.py` (stage/context, time, updates_enabled,
freeze_frame) and USDRT 7.6.3 API (Stage.Attach/HasPrimAtPath and attributes) for
a read-only report. Installed FSD documentation says USD synchronization normally
runs before rendering, while its known-issues page describes some missed array
updates with fast diffing. Neither establishes this scene's fault; live value
comparison is pending. Public counterpart: [FSD and OmniHydra differences](https://docs.omniverse.nvidia.com/kit/docs/usdrt.scenegraph/7.6.3/fabricsd/fsd_vs_omnihydra.html).

For apparently inactive Play, inspected installed omni.usd 1.18.0 `_usd.pyi`
get_timeline/get_timeline_name and omni.timeline 1.1.0 Timeline's play, pause,
is_playing, is_auto_updating/set_auto_update and get_director. The context API
provides the timeline used by that USD context; the prior controller selected the
global default. Play's optional start/end arguments are time codes; current time
is seconds. A director makes other state-changing calls ineffective. The revised
adapter uses these APIs with visible clock/output and composition diagnostics.
No live timeline state or proof of a named-timeline mismatch was obtained.

Later runtime evidence: the user reports successful operation, and existing Kit
logs at 21:27:03/21:27:40Z show panel creation, followed by successful control saves
and accepted JSON. The 21:31:03Z permission-restore failure followed layer muteness
changes. GoodStart lookup for `SdfLayerHandle` searched AOUSD Core (no matches),
Pixar manual and full snapshot (matches; initial excerpts only term usage).
Targeted full-snapshot line 4992 explains the layer registry's weak handles and
that stage-reached layers depend on composition/load state. Installed Kit
Layers 2.7.2 layer_utils.py uses `Sdf.Find(identifier)` with a truth check.
These support registry lookup and lifetime guards in our cleanup fix; they do
not independently prove the particular failed live handle was expired. No live
test of that fix has run.

Following the reported missing `control_hints` at runtime, inspected Kit's
`kernel/py/omni/ext/_impl/stat_cache.py` and `custom_importer.py`. The former
patches importlib's file-stat lookup with a cache and supplies an explicit refresh;
the latter invokes module loaders. The source defines the missing function, but
the package's Python 3.12 core pyc predates it. The bootstrap now compiles its two
fixed helper paths from current source bytes to avoid this import-cache path.
This is a targeted reload fix; the exact live cached module was not inspected.

For the requested visible panel, used the omniverse-kit-ui skill (based on Martin
Jajam's presentation) and read installed `omni.ui` 3.3.1 `_ui.pyi`: Window
construction/visibility/focus/destroy, FloatSlider, SimpleFloatModel bounds,
ComboBox root selection model, value callbacks/removal, labels and scrolling.
Read installed `omni.timeline` 1.1.0 play/pause API. These are version-matched API
sources, not a panel execution result. Added a script-created native window,
persistent status and explicit DATA JSON save/reload through the shared model.
File I/O and saving use workers; bounded validation and UI/scene updates use the
Kit event loop. No installed extension code was modified. Kit UI acceptance
remains pending; the earlier future-panel note below records the prior increment.

## MotionGraphics runtime and future panel — 2026-10-10

Read the local omniverse-kit-ui skill and its patterns. Inspected the installed
My USD Composer application configuration and `omni.timeline` 1.1.0 Python API
stubs (Kit app build folder 110.3, Python 3.12 extension build). The controller
uses `get_timeline_interface().get_current_time()` and Kit `next_update_async()`;
file reads/JSON validation run off the update thread, USD writes stay on it.
This is API/source inspection, not a Kit execution result.

- [Timeline API](https://docs.omniverse.nvidia.com/kit/docs/omni.timeline/latest/omni.timeline/omni.timeline.ITimeline.html): timeline time is in seconds; the bake maps it to 60 time codes/s.
- [Timeline events](https://docs.omniverse.nvidia.com/kit/docs/omni.timeline/latest/EVENTS.html): current public API uses newer event dispatch; the implementation avoids assuming that newer event interface exists in the installed build.
- [omni.ui API](https://docs.omniverse.nvidia.com/kit/docs/omni.ui/latest/API.html): Python can construct a Window and controls directly. A script-created panel is feasible without creating a new extension package; object/callback lifetime and cleanup must still be owned. No panel was implemented in this increment.

The MoGraph example uses our existing sources only. Its PointInstancer prototype
selections remain asset controls, while point transforms/prototype indices are
array data generated by the shared pure-Python model. Runtime preview is opt-in;
USD metadata declares the binding but executes no Python by itself. No installed
Kit application or extension files were changed.

GoodStart authority lookup for `PointInstancer` searched AOUSD Core, Pixar manual
and full snapshot. Core had no term match; the manual's UsdGeomPointInstancer
section described prototype scattering, animation and integer-ID masking. The
full tier also returned matches (its first excerpts were index entries). This
supports the API mechanism, not an AOUSD endorsement of CC-05d or our layer roles.

## Root locking and Kit settings save — 2026-10-10

User's 21:02:49Z traceback identifies the installed USD 0.25.11.kit.5 runtime.
Bounded source reads confirmed that Layers 2.7.2's
`LayerUtils.save_authoring_layer_to_custom_data` sets root customLayerData and
Viewport 110.0.0's `save_implicit_cameras` enters a root edit context to write
cameraSettings. Widget Layers 1.9.3 invokes the former on SETTINGS_SAVING.
Both fail when our helper sets the root's permissionToEdit false. The correction
uses the active-root exception rather than patching installed host callbacks.
No installed files changed; the updated helper has not yet been exercised on Save.

## Material default and preview fallback (CC-10a) — 2026-12-28

Bounded read of TutorialBuilder, at Jan's direction: `040_Practitioner/004_Research/07_Materials_PBR - RESEARCH_V01.md`
(executive summary, sections 3, 5 and 6d) and unit 7.0 scripts `06_three_routes.py`,
`08_preview_to_openpbr.py` and the listing `scripts/out/three_routes.usda`. The listing
shows one Material with `outputs:mtlx:surface`, `outputs:mdl:surface` and
`outputs:surface`, three shaders and one interface input `inputs:roughness`. The mapping
script supplies the UsdPreviewSurface/OpenPBR input pairs used in CC-10a item 4.

The research records MaterialX with OpenPBR plus a UsdPreviewSurface fallback as the
portable default (NVIDIA OpenUSD Exchange SDK `definePbrMaterial`, SimReady materials) and
states that Omniverse translates the MaterialX route to MDL. These claims were taken from
that research and were not re-checked on the upstream pages for this change. The research
also states that consumers of different terminals need not show the same appearance;
CC-10a keeps that limit. No research text, script or USD file was copied here, and
TutorialBuilder was not edited. The reference id Jan supplied
(`2fffb9a0-1145-42d2-8725-4547989eb0c4`) could not be opened as an artifact, document or
session and was not used.

Jan then supplied `004_Research/07_Materials_PBR - HANDOFF_Sensors_Physics.md` (state
2026-12-28), read in full. It marks each statement as measured on Kit 110.4.1 with `pxr`
0.26, read in the docs, or open. Used for the boundary sentence of CC-10a: the SimReady
non-visual attributes sit on the look Material, contact values on a separate physics
material with `material:binding:physics`, and a measured ramp test in which the look did
not change sliding. Its section 7 suggests further contract changes (sensor class and
finish variants, neutral physics values with one overlay per solver, sensor prims in
`SensorLyr`, render products in `RenderLyr`, acceptance checks `NVM.002`, `PMT.001` and
`NEWTON.MAT.001`, a simulation-goal field). On Jan's request these were then drafted as CC-10b, CC-10c and CC-20a. The handoff is
the only evidence for them: its upstream pages (SimReady, Isaac Sim, Kit sensor
extensions, OpenUSD, Newton, MuJoCo) were not opened again here, and the handoff itself
says that parts of the long Isaac Sim pages were read as summaries. The 48-entry class
table and attribute lists were not copied; the rules point to the pinned upstream table.
Requirement IDs `NVM.002`, `PMT.001` and `NEWTON.MAT.001` are named in the handoff and
are not cited as rule text in the contract.

On 2026-12-29 two SimReady Foundation pages (2026.10.0, shown as "latest") were read for
CC-10c item 3: [multiple solvers](https://nvidia.github.io/simready-foundation/latest/guides/multiphysics_solvers.html)
and the [runtime physics isolation matrix](https://nvidia.github.io/simready-foundation/latest/rules_and_reqs/core/runtime_variants/runtime-physics-isolation-matrix.html).
They define the variant sets, payload paths, the empty `Disabled` option and the ban on
foreign solver schemas (RV.001–RV.011). The matrix allows inherited Newton collision and
mimic schemas under MuJoCo; it has no row for material APIs. The claim that MuJoCo reads
`newton:` friction values comes from slide S30 and was not checked in the importer.
