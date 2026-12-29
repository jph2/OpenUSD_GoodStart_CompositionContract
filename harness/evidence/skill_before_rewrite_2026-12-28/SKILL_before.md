---
name: openusd-composition-contract
description: Apply the OpenUSD GoodStart Composition Contract when designing, reviewing, authoring or repairing layered USD assets, nested assemblies, digital twins and robotics scenes. Use for layer ownership, variants, transforms, material defaults and fallbacks, sensor classes, physics materials, sensor prims, asset-structure cleanup, shared resources, delivery packaging, reusable interfaces, kind and model hierarchy, semantic labels, ports and class arcs, stable identity, composable bindings and target readiness. Generic Kit UI work does not require this skill.
metadata:
  version: "0.4.1"
  source: "https://github.com/jph2/OpenUSD_GoodStart_CompositionContract"
---

# OpenUSD composition contract

Apply this independent draft proposal to the user's declared project/profile. Its rules describe an ownership and authoring convention built on OpenUSD. NVIDIA alignment supplies supporting evidence; it does not establish upstream endorsement or universal conformance.

The skill version equals the main contract version. [Source metadata](references/source.json) records the source content hash and packaged file hashes. [CompositionContract.md](references/CompositionContract.md) is a generated reference containing the full contract and its evidence links. Read only the relevant sections using the map below. Existing teaching profiles and observations retain their own versions and coverage.

For future publish-workbench tasks, distinguish a composition-preserving asset from a flattened snapshot, and distinguish both from the `.usda`/`.usdc`/`.usd` encoding and immutable-leaf-only `.usdz` delivery packages (`CC-00d`: accepted only for leaf assets certain not to be edited inside themselves during production; zero ZIP compression + 64-byte alignment for `mmap`, while `.usdc`/textures carry compression; active `OVRTX` / editing stays unzipped). Do not equate generic compressed ZIP with USDZ. Recompose a selected prim using a prim-scoped Reference or Payload operation; sublayers compose whole LayerStacks and require a separate full-layer workflow. Resolve the exact source arc or sublayer before opening it in another application, and report the app/build, plugins, resolver context and feature limits. Treat paradigm names as versioned target profiles with explicit recipes and acceptance evidence, not universal schemas or conformance claims. See the planned [CW-02/CW-06 requirements](../../../ROADMAP.md#8-source-editing-and-composition-workbench).

When presenting the CW-06 target registry, use the exact comparison-paper names recorded in the roadmap, including its historical `project/sample set 0.2.0` label; identify the maintained contract's current version separately. Keep `USD WG intent-vfx` marked supplementary and any future gaming paradigm outside the comparison until sourced and defined.

When the source repository is available, its main `CompositionContract.md` owns the rules. Compare its version and UTF-8/LF-normalized content hash with the source metadata before applying it; the source repository's sync helper provides a read-only `--check` operation. Honor an explicitly pinned project revision; disclose a mismatch instead of silently combining revisions. Update this skill in its source repository, following that repository's AGENTS.md. The generated reference and installed copy are derived artifacts.

## Repository platform focus

The source repository primarily targets NVIDIA Omniverse and Kit. Its profiles,
example USD files, definitions and snippets intentionally include RTX render
settings, viewport cameras, environments, Kit authoring metadata and APIs. Preserve
these where selected; document runtime dependencies and version-specific limits.
Distinguish OpenUSD mechanics, project conventions and Omniverse implementation
behavior. Do not strip host-specific settings for presumed portability or claim
cross-application acceptance. When applying the skill elsewhere, honor that user's
declared platform rather than imposing the repository's Omniverse profile.

Treat `upAxis` as a profile requirement, not a universal Omniverse/SimReady value.
The supplied teaching profile is Y-up; NVIDIA's Omniverse stage fallback is Y,
while SimReady asset guidance and some named target requirements specify Z-up.
Changing stage metadata alone does not rotate geometry or placements. Convert
content at an owned package boundary and inspect composed world orientation; do
not claim SimReady readiness without naming and validating the target profile.

## Read draft YAML profiles

The contract repository's `profiles/goodstart-layered-assembly.yaml` illustrates
one static assembly. Check source version and digest, profile revision, role
order, applicable CC IDs and unresolved project inputs against the prose.
Treat null fields in the Section 21 comparisons as unknown. Keep observed
source facts, planned policy and measured outcomes separate. These examples
grant no execution authority and supply no runtime acceptance evidence.

## Read and write asset definitions

An asset definition (`profiles/asset-definition.schema.json` in the contract
repository, draft 0.2) says what one asset is: source, kind, class, interface, goal
and one owner per CC-20 role. Treat it as an input. Once the asset is published, the
USD file is authoritative. Take source IDs, class terms and owners from the asset
owner and never invent them; keep `status` at `trial` until the owner approves.
State `size` and `origin` in metres when they are known: only they reveal a wrong
unit, an unconverted file or a moved asset. State the authority of every source ID;
`project-local` is valid when stated. Name goals by profile ID and version, and
treat a goal as a target, not as evidence. A scene profile as a goal means that the
asset is made to be placed in such a scene; do not name one that excludes what the
asset needs. Check with `python tools/asset_definition.py <definition>`, and add
`--published <asset.usda>` to report differences from the USD file; this refuses
`trial` definitions. Follow the next step of each finding and repair missing files
first. Exit code 2 means the check did not run. When the result says that some files
were not checked, say so and never report them as passed. A pass covers only the fields of the
definition: materials, variants, ports, physics and fitness stay unchecked. Report
drift to the owner; do not change either file to make the check pass.

## Locate the applicable rules

Search the bundled contract for the CC IDs or section headings in this map; read the associated rule text and exceptions before deciding or editing.

| Task | Contract sections and rules |
|---|---|
| Root, authoring target, layer separation | §§2–3, CC-01/02; §20, CC-23 |
| Asset interfaces, payload discovery, native or point instancing | §4, CC-03–05d |
| Placement, selection, scenarios and promotion | §§5–6, CC-06–09 including CC-08a |
| Materials, sensor class, physics materials and nested ownership | §7, CC-10/10a–c; §§11–13, CC-13–16 |
| Presenter, persistence and acceptance | §§8–10, CC-11/12 |
| Opinion inspection and repair | §§14–16, CC-17–19 |
| Rig, animation, physics, data and runtime writers | §§17–20, CC-20–23 |
| Capability groups (visual, physics/perception, system/process, lifecycle/identity, live control/OT) mapped to roles | §17, CC-20 "Capability groups (informative)" |
| NVIDIA/SimReady comparison and industrial acceptance | §21; CC-12/24/25 |
| Naming, portable packages, imported sources, deployment | §22, CC-24–26 and asset-interface checklist |
| Governing-system IDs, publish gate, DPP boundary, and composable bindings | §23, CC-27/28 |
| Pipeline-produced USD startpoints and downstream target layers | §24, CC-29 |
| Behaviour models (FMU/SSP, firmware) and Stage 5 control-loop bindings | §25, CC-30 |
| Asset ontology: kind and model hierarchy, class labels, ports, connections, class arcs and relationships | §26, CC-31–33; identifier storage under CC-27 |

## Establish scope and ownership

Identify whether the task requests explanation, design, inspection, authoring or repair. Use the existing project profile where supplied; otherwise record the proposed purpose, source revisions, consumer/runtime, supported configurations and expected behavior. Applying this skill does not by itself authorize a scene migration or a shared-source edit.

When explaining the composition ontology, trace one concrete occurrence from
its scoped ID to the shared definition and the property in question. Separate
the relationship from the rule for who may edit it and the evidence required
after reopening. Treat the README diagram as an interpretation of CC-13,
CC-20/21 and CC-27/28. It grants no edit authority or validation result.

For each relevant contribution, determine:

- **Owner:** library, source asset, reusable assembly, scene occurrence or installation, with an explicit authority such as PLM/BOM, project requirement or responsible team.
- **Meaning:** geometry, ordinary placement, material, configuration, rig, animation, physics, identity, connection or operational data.
- **Context:** unconditional or exact variant branch; default or time samples; active writer/mode; persistence and permitted downstream overrides.
- **Destination:** package, layer, prim/property and edit context, with a CC rule explaining the choice.

Prim depth, filename, colour and property spelling alone do not determine ownership. Report ambiguity at the affected decision and continue independent work within the authorized scope. Assemblies can own reusable decisions while their children retain intrinsic choices.

## Preserve the composition invariants

- **Opinion naming:** name by owner scope first: `OpinLYR_Scene<SceneName>.usda` for one scene, or `OpinLYR_<Purpose>.usda` for intentionally shared or package-owned Opinion workflows; document consumers and compatibility for shared files. `OpinLYR_default.usda` is an older generic convention, not a new-work default. Author/team identifiers are optional and omitted by default; if requested, use the dot-separated `<base>.name.usda` form (for example `OpinLYR_SceneDefault.jph2.usda`). The identifier marks contributor scope, not permissions. When renaming, update incoming arcs and authoring/lock metadata. Filenames indicate intended ownership, not automatic compatibility.
- **Selection destinations (CC-08/11):** save ordinary scene variant selections in the existing Opinion layer. Accepted selections can remain there; promotion is not mandatory. Session is for transient previews with explicit persistence. Create `020_BASE_LYR/ConfigLyr.usda` or `ConfigLyr_<Purpose>.usda` only for independent reuse, ownership, versioning or switching. ConfigLyr selects existing choices; VariLyr defines variants/scenarios and their conditional contents. Declare strength and disclose Opinion overrides that mask a selected preset. Do not create an extra layer just to store a few choices.

- **Minimum necessary composition (CC-00):** leaves are normal and usually need no transform operations. Keep geometry, materials, variants and any genuinely needed intrinsic transform (for example, an off-origin pivot correction) inline in the leaf; do not add a TransLyr to an ordinary leaf. Ordinary transforms in scenes and composed assets belong in the rightful owner's TransLyr. Every composed-scene/asset starter provides the full folder and role-layer scaffold, whether made by hand, script or skill; the owner tailors it and may remove unused structure from the finished package. Remove dependencies and stale authoring/lock metadata safely. Teaching scenes may retain the folder catalogue. Nested assets do not imply identical final stacks; preserve purposeful payload boundaries.

- **Preview environment (CC-00a):** locally authored or owned-published entrypoints that claim direct-open readiness include basic environment lighting outside the asset's default prim. Default to an inline `/Environment` in the same USD file for simplicity; use a shared external environment only when deliberate reuse across assets justifies the dependency. Do not rewrite opaque imported originals solely to add a preview: use an owned adapter or record the limitation if direct-open readiness is required. Reference/payload only the asset prim in consumers. Preview content must not change asset geometry, intrinsic transforms, material bindings or variants. Verify visual lighting and reference isolation only when evaluation is requested; do not infer acceptance from authored files.
- **Asset grouping (CC-00b):** independent named assets may share a directory. Do not add one-folder-per-asset nesting without a purpose; use team ownership, dependencies, versioning/publication and navigation to choose boundaries. Update relative paths and saved lock/authoring metadata when relocating files.
- **Root and Opinion (CC-01):** use `050_OPINION_LYR` when an Opinion workflow is needed. Simple payload/interface wrappers may omit Opinion; do not recreate a redundant layer during cleanup or regeneration. composed-package roots assemble work layers and stage metadata. Use the declared Opinion layer for experiments; retain saved scene selections there; deliberately promote only contributions whose ownership or independent management requires a move, and retire superseded fields. Preserve the declared Kit root-writability and supplied-template exceptions only in profiles where they apply. Layer/UI locks do not provide field-level protection.
- **Geometry and transforms (CC-02/21), within composed packages:** GeoLyr authors needed hierarchy, typed reference sites and arcs, but no transform values owned by TransLyr or variants and no variant definitions/selections. Keep a transformable `Xform` reference site when the asset interface requires it; `Scope` is only for grouping, not a substitute. After creating references in Kit, inspect authored properties and remove generated identity `xformOp:*`, `xformOpOrder`, reset-stack and `visibility = "invisible"` opinions unless GeoLyr intentionally owns them. Identity opinions can mask variant values at the same property/path. TransLyr may place the reference site when no variant owns those fields; use a distinct adjustment path only when both contributions are needed. Add layers and hierarchy only when needed.
- **Semantic exceptions (CC-21):** variant-dependent transforms stay in their variant branch; authored motion belongs to AnimLyr, skeleton rest/bind data to RigLyr, joint/mass frames to PhysicsLyr, published solver results to SimLyr, and live measurements to the declared runtime mechanism. Keep coherent transform operations and their order together.
- **Reusable controls and fitness (CC-03–05/09/12/14):** define intrinsic choices in the owning asset/assembly and select its public interface from the parent. Declare both positive fitness (what profiles/purposes the asset supports) and negative fitness (what it is explicitly not valid for); never treat attribute-presence checks as type, unit, or runtime proof. Preserve imported internal structure. Loft required discovery information above payloads where used; keep it synchronized with implementation.
- **Placement and scenarios (CC-06–08a):** preserve the reference site's interface type; place its `Xform` in TransLyr when that layer owns placement and no same-path variant conflict exists. Add a separate adjustment path only when independent transform ownership requires it. Keep conditional values in VariLyr. Keep manual selections and scenarios mutually exclusive for the same control. Scenario promotion preserves provenance while excluding only the superseded unconditional opinions. Clearing an authored selection differs from authoring an empty selection that blocks weaker values.
- **Material default and fallback (CC-10a):** author new local materials as OpenPBR in MaterialX on `outputs:mtlx:surface` and always add a `UsdPreviewSurface` on `outputs:surface` of the same Material. Drive both from shared interface inputs on the Material, map values with a recorded table, and record what the fallback cannot show. An explicit MDL terminal uses OpenPBR in MDL where the pinned Kit provides it; OmniPBR or another MDL material needs a stated profile reason. Leave imported and supplied template materials as delivered and add a missing route only in an owned adapter layer. Terminal presence is not a visual match; report renderer comparison as separate evidence.
- **Sensor class and physics material (CC-10b/10c):** apply only when the profile includes non-visual sensors or physics. Put `omni:simready:nonvisual:*` on the look Material and keep it with that material's owner; never derive it from the shader, and change it in the same variant branch as the paint or coat. Check tokens against the pinned SimReady table yourself, because USD accepts any word. Put contact values on a separate physics material bound with `material:binding:physics`; keep the four `physics:*` values solver-neutral and give each solver one declared contribution. A physics binding is not fitness: use the CC-04 fitness declaration.
- **Sensor prims (CC-20a):** a sensor prim with its configuration belongs to the SensorLyr of the owning scope, its render product and render variables to RenderLyr, live readings to the runtime mechanism. Pin the sensor extension version; plain `usd-core` does not know these types. Report a composed sensor prim and a running scan as different evidence.
- **Materials (CC-10/15):** preserve asset finish controls, shared-library dependencies and variant-owned bindings. Resolve the actual material binding; a shader colour alone does not identify an engineering material or prove a binding result. Record library revision/adoption policy.
- **Instancing (CC-05a–d):** declare load states, instanceable sites and required editable descendants. References alone do not establish native instancing; configuration differences can create more prototypes. Respect instance-proxy editing limits. PointInstancer IDs and prototype indices have their declared topology/scope; they are not automatically physical IDs or variant selections.
- **Ontology (CC-31–33):** a leaf root is `component` (so is an interface wrapper that brings one leaf onto its own prim), a composed asset or assembly root holding other models `assembly`, the top-level scene prim `assembly` (or `group` for a never-published working scene), and every grouping, occurrence and adjustment parent between them `group`, so model traversal reaches each referenced component; author kind above a payload, never override a referenced asset's kind. Classification is asset-owned through `SemanticsLabelsAPI:<taxonomy>` (`token[] semantics:labels:<taxonomy>`; teaching taxonomy `class`); the profile declares taxonomies, and labels never come from colour or filenames. Ports are asset-owned public paths; connections belong to the composing scope and link public ports only. The scope that authors an `inherits` arc owns its class; a consumer's class opinion is a declared, reviewed broadcast override. Relationships follow their prim's owner and target public paths. PointInstancer prototypes stay outside the model hierarchy. Keep kind, class label, identity key and prim path apart. The maintained examples were brought in line by `tools/adopt_ontology_fields.py` (dry run by default, archive before `--apply`); the generators do not author these fields yet.
- **Capability groups (CC-20, informative):** map a capability group to its roles and owning scopes using the CC-20 table; never invent a capability layer type or a new role. A group may span several roles and scopes. If a project cuts its groups differently, use its written profile; do not assume a grouping that is not recorded.
- **Strength and writers (CC-22/23):** GeoLyr is the weakest work sublayer in the adopted authoring profile; explicitly declare the rest of the stack and any overlapping fields. Role names do not change USD strength. Define active writers and handoff between authored playback, simulation and live modes, including external runtime writers.

## Establish digital-twin identity at intake

Apply CC-27 when an entity first enters the pipeline or is first authored, before dependent publication or binding activation. Preserve existing ERP, PLM, CAD/BIM, equipment-registry or equivalent IDs verbatim with authority, kind, uniqueness scope and provenance. The provisional project storage is `assetInfo` `sourceId` (with `sourceAuthority`, `sourceIdKind`, `sourceIdScope`, `sourceRevision` or the package profile) on the asset root, `cc:occurrenceId` on occurrence parents in the owning IdentityLyr, and `cc:physicalInstanceId` only once the real object is known; these are project fields, not a standard. Keep revision/configuration context explicit. Enforce the publish gate: keep internal PDM/CAD keys in the source system and ship only declared outward keys (such as product URI, `globalAssetId`, plant location, or BMS key); keep regulatory passports (EU DPP / ESPR) external and linked via outward IDs, never embedded as a USD layer.

Under CC-30, keep executable behaviour and control-loop bindings decoupled from geometry prims by ownership scope: type-level behaviour (`.fmu` / firmware model) at the asset/type boundary, instance-level parameter sets (`.ssv` / I/O maps) at the occurrence/installation boundary, and system wiring (`.ssd` / fieldbus / VRC) at the assembly/scene boundary, mapping ports to `PortsLyr` and outputs to declared `SimLyr`/`RuntimeLyr` targets under CC-23.

Distinguish shared part/type identity, assembly/scene occurrence identity and the identity of an actual physical object. Allocate occurrence identity at creation; assign a physical identity when the real object is known. Repeating an assembly requires scoped child IDs qualified by stable parent identity or an installation mapping. Renaming or reparenting the same entity preserves its identity; duplication and replacement follow separate policies.

If authoritative identity is absent, a designated owner may allocate a durable local key with explicit status and a reconciliation policy. Preserve its mapping when an external identifier arrives. Never replace an available governing ID with an untracked importer UUID or infer equivalence from similar strings.

For source-pipeline integration, follow CC-29: keep original source evidence immutable, identify the pipeline-owned generated startpoint and its revisions/dependencies, and compose it through the declared layer or public asset interface. Preserve downstream Omniverse/consumer-authored layers during regeneration; compare outputs and report conflicts before any mapping, namespace, identity or binding change. The node graph is a replaceable producer, not the composition contract or proof of consumer correctness. Do not force every asset into sublayers: use sublayers for declared peer contributions and references/payloads for reusable asset entrypoints. Treat NVIDIA USD BRep/NURBS as an optional plugin/profile-dependent representation; keep its schema/runtime and derived mesh delivery distinct, and do not claim universal OpenUSD consumer support.

Under CC-28, bindings resolve these identities to the current stage/profile revision and the rightful property/layer/variant context. Record units, conversions, time, permitted writers and lifecycle. Reject ambiguous targets or unintended collisions; declare fan-out when one type maps to several occurrences. Invalidate/re-resolve mappings after relevant changes. BindingSpec, BindingPlan, BindingChangeSet and provenance receipts are project design requirements; USD composition alone does not execute an integration engine.

Keep binding declarations and execution records beside the USD package. Route results to existing roles at the owning scope. P0 writes live data transiently and requires a separate snapshot operation for persistence. P1 writes approved sparse overlays in the declared role, checks the target independently of the overlay, and records owner, binding ID and plan hash in `customLayerData`. P2 isolates proposed opinions in review composition, promotes the exact approved output and restores both the prior output and its composition on rollback. Keep conditional opinions in their variant branch. For P3, apply CC-05a and declare which identity and targets are available under each load state.

Use P-101 as the CC-28 acceptance example. Resolve the source device, check the distinction between physical placement and schematic symbol, and compare the value, unit and observation time. The recorded wrong-selector case reproduced the alarms but failed the flow check. Treat the replay as evidence of candidate verification. Its production approval remains pending in the recorded receipt.

## Inspect and change through evidence

For inspection, use available USD/Sdf-aware tooling to examine authored specs and composed results: source layer/spec, owner, fields, variant context, strength, transform order, bindings, relationships, samples and dependencies. Include inactive branches and unloaded content in the coverage statement; unavailable data remains unassessed. Read-only inspection is not permission to repair.

For the precise ontology and naming rules, run the repository's read-only checker first: `python tools/contract_check.py <package> --json <report> --csv <report>`. It checks default prim, `metersPerUnit`/`upAxis` against the profile, kind and a contiguous model hierarchy (CC-31), role layer names (CC-20), entrypoint names (CC-26), class labels (CC-32) and the `assetInfo` source ID (CC-27). Each finding names rule, CC IDs, prim and layer. `reject` needs the owner's decision; `fix` carries a dry-run edit and is not applied; `advice` never fails. Exit 0 pass, 1 findings, 2 run failed. Repair CCK-01 findings about missing or unreadable files first; a file on a server that is not reached is never a pass. It evaluates saved variant selections only and covers no ports (CC-33), transform ownership or Kit behaviour, so a pass is not conformance. "Scene root not `/World`" is a profile convention (`contract_check.scene_root_policy`), not a contract rule.

For an authorized repair, follow CC-18/19: capture revisions and relevant unsaved state, make a field-level plan, preserve conditional context and relative-path meaning, and consider destination authoring together with removal/exclusion of the source opinions. Keep unrelated fields and recoverable source evidence. Use revision/conflict checks and rollback information. Distinguish a behavior-preserving move from an intentional correction. Run tests or runtime evaluation only when requested; missing required acceptance remains pending and cannot become a conformance claim.

For new packages, follow the selected maintained-authoring conventions: `SceneROOT_<Purpose>.usda` for scenes, direct asset names such as `Cube.usda` or `Cone.usda` for self-contained leaves, with descriptive suffixes for separate configurations. Reserve `AssetROOT_<Name>.usda` only for composed reusable assets/assemblies. Use singular `_LYR` and the owner-scoped Opinion names in §22. Every composed-scene/asset starter provides the full numbered folder and role-layer scaffold; the owner then tailors the finished structure. Active role layers are composed only when needed, and unused categories do not require empty USD layers. Preserve third-party packaging behind its declared interface; target deployment outputs may use a different explicitly declared layout under CC-24/25/26.

## Clean up asset structures and resource ownership

Apply CC-00–00d and CC-18/19 when the user requests simplification, regrouping, deduplication or packaging. This is a workflow for using available USD-aware tools, not a claim that a general cleanup executable exists.

For explicitly self-contained leaf deliverables, include all required asset and preview content inside the file/package. Default to inline preview environment/light content in the same USD file, outside the asset default prim, for simplicity. Use a shared external environment only when deliberate reuse across several assets justifies that dependency. For dependency-free procedural delivery, use inline materials and texture-free preview lighting when no specific preview has been selected; do not introduce shared MatLib/Envs dependencies. For the Essentials minimal Omniverse profile, preserve the supplied `geoANDenvEXAMPLE.usda` Environment/Render/viewport-camera baseline inline outside `/Asset`, with the four leaf files directly in `010_ASS_USD`. Its declared Kit HDR/grid and OmniPBR dependencies are permitted for that runtime profile; do not replace its appearance with a generic preview or call it dependency-free. See the contract’s “Minimal Omniverse setup” section. Do not rewrite an opaque imported original solely to add a preview; use an owned adapter or record the limitation when direct-open readiness is required. Shared-resource authoring remains an option only for a declared dependent asset/library workflow, not a claim of an independently self-contained leaf.

### Resource roles for clean leaves

These are ownership roles, not mandatory files, layers or extra folders. Follow the team's existing names; create a shared directory only when it has content.

| Role | Responsibility | Typical location |
|---|---|---|
| Leaf asset | Geometry, public variants, asset-owned bindings and intrinsic transforms only when needed | Directly named files such as `Cube.usda` |
| Shared material library | Reusable material/shader definitions with explicit revision ownership | `MatLib/` or the team's material library folder |
| Shared texture resources | Common image files, preserving texture interpretation and usage metadata | `tex/` or `textures/` |
| Private resources | Dependencies whose ownership or release lifecycle is specific to one asset | An asset-specific folder only when useful |
| Preview environment | Direct-open lighting outside the default asset prim; inline in its entrypoint by default, shared only for deliberate reuse | Inline sibling `/Environment`; optional shared `Envs/` when justified |
| Delivery package | Optional contained distribution with all required dependencies accounted for | Explicitly selected delivery location |

For new leaves, first look for suitable existing material/texture resources in the authorized library scope. Reuse compatible governed resources, introduce private resources when justified, and keep bindings/variants owned by the leaf. A shared material library owns shader definitions; the asset still owns its material choices. Sharing image bytes does not require sharing material parameters. Never merge material identities just because their current colors or texture files match.

For maintenance, use the following workflow to simplify existing layouts. It applies to cleanup requests and to the bounded files created during an authorized authoring task; it does not authorize unsolicited library-wide reorganizations.

1. **Discover:** identify exact packages, owners, public entrypoints and consumers; inventory sublayers, references, payloads, variant branches, textures, material networks, preview environments and resolver/runtime dependencies. Include unloaded/inactive content; record inaccessible consumers and unsaved edits.
2. **Classify:** choose self-contained leaf versus composed asset, shared library versus private resources, editable source versus delivery artifact. Assets may sit side by side; `MatLib`, `tex`/`textures` and equivalent team conventions are valid shared folders. A leaf may reference shared resources without needing a Geo/Trans/Mat/Variant stack.
3. **Plan:** enumerate old/new paths and exact removals, incoming arcs, shader asset paths and authoring/lock/profile metadata affected. Deduplicate only after comparing content plus semantics (color space, shader settings, intended usage, owner and revision policy). A hash match alone does not prove two independently governed resources should be coupled. Preserve stable interfaces or explicitly migrate consumers.
4. **Execute within authorization:** preserve recoverable originals and current edits, use USD/Sdf-aware operations, re-anchor relative dependencies from each authoring layer, and preserve variant contexts and bindings. Remove only proven-unused files in the bounded scope; inactive variants and unloaded payloads are not evidence of disuse. Do not recreate empty leaf folder stacks.
5. **Package only for immutable leaves when requested (CC-00d):** accept **USDZ** packaging **only for leaf assets** where the team is confident those assets will not be edited inside themselves during production (e.g. Apple Safari / AR Quick Look or frozen library leaves), and only after confirming required file dependencies are contained across supported configurations and compatible with the declared consumer. The `.usdz` extension alone proves nothing; retain editable sources separately. Ordinary compressed `.zip` is transport with unpacking (never relabel `.zip` as `.usdz`), whereas USDZ is an **uncompressed (`STORE`), 64-byte-aligned** runtime container enabling direct memory-mapping (`mmap`) and byte-range reads while internal `.usdc` layers and textures carry compression. Keep active multi-team editing, `OVRTX` streaming, and `OmniPBR`/MDL workflows as unzipped folder packages (do not assume HDR/OmniPBR is portable inside USDZ). Use USD-aware packaging, preserve editable sources and variants, account for private/shared textures and previews, and measure performance rather than inferring speed from the extension.
6. **Report:** give the changed interfaces/dependencies, backup/rollback location, unresolved consumers and actual inspection coverage. Run tests or performance benchmarks only when requested. Separate packaging success, composition evidence and visual/runtime acceptance; never infer speed from the extension.

### Skill decisions and deterministic scripts

Use the skill to choose scope, owners, grouping and the intended dependency graph; use bounded USD-aware scripts for repeatable inventory, path rewriting, resource comparisons and migration. Separate discovery/planning from mutation. A reusable helper should accept explicit entrypoints and an allowed root, produce a dry-run old-to-new path map and dependency report, and apply only the planned changes with revision checks and recoverable originals. Its stopping condition is the requested layout with accounted-for dependencies and no unexplained changes, not the smallest possible file count. Report unresolved edges; never compensate by deleting more content or flattening away authored choices.

The current skill supplies this procedure; general-purpose cleanup and opinion-routing tools are not implemented. Asset cleanup is tracked in **CW-04a**; the integrated opinion inspector, routing and migration workflow is **CW-03**. The intended user interaction is a natural-language request or future Omniverse workbench action; CLI/IDE access should call the same deterministic core. Do not imply automatic background maintenance, a scheduled service or runtime verification. When building a helper is requested, implement only the bounded operation needed and document its actual supported scope.

For opinion routing, distinguish authored property category from rightful ownership and destination; a transform label alone does not determine whether it belongs in TransLyr or a variant branch. Opinion remains a valid home for deliberate scene selections and experiments; do not clear it automatically. In Kit, show and verify the active edit target. Layer locks are UI guardrails, not file-system access control. GeoLyr cleanup must be opt-in and previewed: remove only confirmed accidental neutral transform opinions on reference sites, preserve the required Xform type and intentional values, and route non-neutral placement through an ownership plan instead of deleting it.

## Evaluate the declared use

Use CC-12 and the asset-interface checklist for purpose, coordinates, public controls, identity, dependencies, load/instancing behavior, writer policy, publication and evidence. Pin applicable external profiles/features/requirements together with validators and runtimes before making readiness claims. Recheck affected requirements after overrides or dependency changes.

For robotics, include attachment frames, articulation, joints, collision, units/mass/inertia, backend isolation, sensors and writer-mode transitions. Industrial properties and ports require actual domain schemas and consumer behavior. Assess individual assets and their assembled use separately.

Nesting is normal. Treat performance as measured layer/dependency/loading/instancing/configuration behavior. A generated deployment package needs source/output identity and interface mappings, supported states, declared reductions, behavioral acceptance and measured budgets. Preserve the maintained authoring source.

Report the contract/profile revision, applicable CC IDs, evidence locations, actual coverage, findings and unresolved ownership. Use pass, fail, permitted not-applicable with reason, or not evaluated. Keep static observations, runtime acceptance and performance results distinct. This skill provides guidance and the contract reference; it supplies no general USD validator, repair engine, binding engine or deployment generator.
