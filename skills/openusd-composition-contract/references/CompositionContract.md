> Generated reference for contract **0.4.1**. Edit the source repository's
> `CompositionContract.md`, then run `tools/sync_composition_skill.py`.
> Companion-file links point to the repository's mutable main branch for navigation;
> they may differ from this snapshot or await publication. The bundled text and
> `source.json` identify this skill's baseline. No scene fixtures are bundled.

# Scene composition contracts

> **Principle: use only the structure you need.**
> Keep leaf assets self-contained, with geometry, materials and variants inline when no independent composition boundary is needed; author an intrinsic transform inline only when the asset needs one.
> Use the conventional folders and role layers for scenes and composed assets only where ownership, reuse, editing or loading requires them, at every level of nesting.
> Provide the full conventional scaffold as the starting point for every composed scene or asset. Then keep only the structure that serves its purpose; our teaching scenes retain the folder catalogue to show the available structure.

**Primary platform: NVIDIA Omniverse.** This repository develops practical OpenUSD composition conventions for NVIDIA Omniverse and Omniverse Kit. Its definitions, rules, example files and code snippets intentionally include Omniverse-specific behavior: RTX render settings, viewport cameras, environment setup, Kit layer/authoring metadata, materials and extension APIs. These application details are part of the intended workflow; keep their required runtime dependencies explicit. Distinguish general OpenUSD composition mechanics, this project's conventions and Omniverse implementation details; portability to another application requires a separate assessment, and this independent proposal does not imply NVIDIA or AOUSD endorsement.

**Status:** version 0.4.1, independent work-in-progress proposal, 2026-12-28. This is the author's working baseline for collaborative review, not an AOUSD standard or group-approved specification. A local [reference example](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/examples/01_LayeredScene/README.md) and [project layout](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/PROJECT_STRUCTURE.md) now exist; full conformance and application acceptance remain pending. Automated enforcement covers only a first read-only checker, `tools/contract_check.py` 0.1.0, for selected CC-04, CC-20, CC-26, CC-27, CC-31 and CC-32 rules ([tooling requirements](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/TOOLING_REQUIREMENTS.md#contract-checker-010)); general enforcement is not implemented. Moved from TutorialBuilder on 2026-10-10; this project now owns the contract. It supersedes conflicting conventions in the earlier VariantSetups exploration; those A–H folders remain experimental evidence in TutorialBuilder. See [provenance and source routes](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md).

**Revision scope:** 0.4.1 adds CC-10a: OpenPBR in MaterialX is the default surface for locally authored materials, and every such material carries a matching UsdPreviewSurface fallback. CC-10b puts the non-visual sensor class on the look material, CC-10c separates the physics material into a solver-neutral base and one switchable contribution per solver, with at most one solver active, and CC-20a assigns sensor prims to SensorLyr and their outputs to RenderLyr. The examples' own materials follow CC-10a since 2026-12-29; the examples contain nothing for the other three. Version 0.4.0 reads the contract as an asset ontology (§26): CC-31 maps our roles to USD kind and requires a contiguous model hierarchy, CC-32 makes classification by semantic labels asset-owned, and CC-33 governs ports, connections, class arcs and relationships. CC-27 gains a provisional identifier storage, CC-04 and the asset-interface checklist gain the ontology fields, and CC-13 separates owner, role and layer. `tools/adopt_ontology_fields.py` brought both examples in line with CC-31, CC-32 and the CC-27 storage; ports remain open (§21). An informative [capability-group mapping](#capability-groups-informative) at CC-20 (2026-12-22) maps teaching groups to roles and adds no requirement. Version 0.3.1 extended CC-28 with requirements for transient binding outputs, durable overlays and review-to-approved promotion. It adds P-101 as a worked acceptance example. Version 0.3.0 introduced Stages of Readiness, positive and negative fitness declarations (CC-04/12), the outward-key publish gate (CC-27) and the behaviour-model ownership seam (CC-30).

## 1. Purpose and scope

Our approach is **layered USD scene assembly with published asset interfaces**. A scene root assembles layers with explicit responsibilities. Geometry enters through references to reusable assets. Asset-specific alternatives remain defined within those assets; the scene stores selections and scene-specific adjustments.

**Horizontal composition governance vs. vertical domain blueprints.** This contract is a *horizontal* ownership and lifecycle governance layer across the recursive ladder (`Leaf → Asset → Assembly → Workcell → Line → Facility / Scene`). *Vertical* domain blueprints — such as Isaac Sim Asset Structure 3.0, NVIDIA DSX SimReady, Pixar Kitchen Set, or ASWF `intent-vfx` — define domain schemas, conversion presets, and target package layouts; imported packages retain their internal structure behind `CC-25` while target publication adapts outputs through pinned profiles (§21).

**Stages of Readiness (not an onion).** Asset readiness follows a shared OpenUSD core that branches by declared goal rather than nesting into one monolithic stack:
- **Stages 1–2 (Shared Core & Look, `CC-00`–`CC-15`, `CC-27`, `CC-31`/`CC-32`):** `defaultPrim`, `kind` with a contiguous model hierarchy, class labels, `@./...` relative paths, lofted `payload`, clean transform ownership, outward identity slot, and independent material/sensor layers.
- **Stage 3 (Goal Branches):** Visual/SDG/Games, Physical AI/Robotics, Industrial Twin + Behaviour (`AAS`/`FMU`), or external Lifecycle/DPP links.
- **Stage 4 (Package & Prove, `CC-00d`, `CC-12`, §21):** target packaging and static-plus-runtime validation.
- **Stages 5–6 (Reserved Seams, `CC-28`, `CC-30`):** mechatronic/control-loop bindings (ECAD I/O, PLC/fieldbus, OEM VRC, firmware, `GenICam`) and rule-driven/generative engineering (`CC-18`) bind declaratively through `PortsLyr`/`ConnectionsLyr`/`IdentityLyr`/`RuntimeLyr` without bloating geometry prims.

Broad applicability means that common ownership and interface rules support explicitly declared domain profiles, from reusable equipment to workcells, lines and facilities. Each profile supplies its content, runtime and evaluation requirements. Architectural alignment with NVIDIA guidance supports this direction; simulation readiness and performance require evidence for the selected configurations and consumers.

**Stable identity starts with the first import or authoring step.** For digital-twin profiles, carry the identifiers already governed by ERP, PLM or equivalent authoritative systems into the composition, with explicit authority and uniqueness scope. Preserve type, occurrence and physical-instance identity through assembly and change. [CC-27/28](#23-identity-and-composable-bindings) make this the basis for composable bindings and traceable integration throughout the twin's lifecycle.

### Composition memory chart

Read **left to right: root → scene layer stack → reusable source packages**. Inside the middle column, layers are stacked vertically, with **GeoLyr at the bottom** and the other scene contributions above it. The diagram includes the asset, assembly, material and authoring responsibilities so the composition boundaries remain visible.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 380, "nodeSpacing": 22, "rankSpacing": 28}}}%%
flowchart LR
    accTitle: OpenUSD GoodStart Composition Contract 0.4.1 - Root, scene stack and reusable sources
    accDescr: Left to right, the root assembles a vertical scene layer stack with GeoLyr at the bottom. Reusable assets, assemblies and materials retain their own implementation and variant context.
    %% Connect the column subgraphs, keeping their internal TB layout intact.
    subgraph ENTRY["ROOT + AUTHORING · 0.4.1"]
        direction TB
        Session["Opinion Layer<br/>Default editable target<br/>Work/source layers start locked"]
        R["SceneROOT_Example.usda<br/>Stage metadata and sublayer assembly<br/>SceneROOT_Manual is an independent manual root"]
        Startup["Supplied Omniverse teaching profile in the root<br/>Environment · Render · viewport cameras<br/>Y-up · centimetres · identity World · 60 fps"]
        Session ~~~ R
        R ~~~ Startup
        Review["Optional OPINION · 050_OPINION_LYR<br/>ReviewLyr · explicit experiments above the base stack<br/>Declare owner, purpose and removal route"]
        Startup ~~~ Review
    end

    subgraph STACK["SCENE LAYER CLASSES"]
        direction TB
        RT["RUNTIME LAYER · 035_RUNTIME_LYR<br/>RuntimeLyr · deliberate operational snapshots<br/>Live values may remain in session / external storage<br/>Declare writer authority and persistence"]
        S["SIM LAYER · 030_SIM_LYR<br/>SimLyr · published solver results<br/>Record scenario, solver, time and provenance"]
        D["DATA LAYERS · 040_DATA_LYR<br/>DataLyr · project identity and context<br/>IdentityLyr · scoped occurrence / external IDs<br/>ContextLyr · installation context<br/>Bindings resolve identities to explicit targets<br/>UNSMappingLyr · optional integration mappings"]
        BASE["BASE LAYER · 020_BASE_LYR<br/>MatLyr · scene resources and assignments; respect asset Finish<br/>TransLyr · ordinary placement on occurrence parents<br/>Opinion · saved selections<br/>ConfigLyr · optional managed selections<br/>VariLyr · Layout scenario definitions<br/>Relative adjustments stay in their scenario branch<br/>Optional: EnvLyr · LightLyr · CamLyr · RenderLyr<br/>AnimLyr · PhysicsLyr · RigLyr as the profile requires<br/>GeoLyr · hierarchy and asset references · BOTTOM / WEAKEST<br/>Linked packages retain their own implementation"]
        RT ~~~ S
        S ~~~ D
        D ~~~ BASE
    end

    subgraph SRC["ASSET USD · 010_ASS_USD"]
        direction TB
        B["Nested assembly interface · DisplayPair<br/>Own GeoLyr + TransLyr + VariLyr<br/>Palette variants coordinate child Finish selections<br/>Scene selects the assembly's public interface"]
        A["Published leaf asset interfaces · Cube and Cone<br/>Own geometry and reusable Size / Finish variants<br/>Intrinsic transforms only when needed<br/>Source identity belongs at the asset/component scope<br/>Material choices remain asset-owned; dependencies are declared"]
        Library["Shared material library · Palette_v001<br/>Reusable material definitions and shader values<br/>Asset MatLyr references the required materials<br/>Library revisions are adopted deliberately"]
        Context["Preserve owner and variant context<br/>Asset / assembly changes belong in that package<br/>Variant-dependent values stay in their owning branch<br/>Scene choices do not duplicate asset implementations"]
        B -->|"assembly GeoLyr references Cube and Cone"| A
        A -->|"asset MatLyr references shared definitions"| Library
        Library ~~~ Context
    end

    ENTRY -->|"Root composes sibling sublayers"| STACK
    STACK -->|"GeoLyr references assets and assemblies"| SRC
    STACK -.->|"Opinion / optional ConfigLyr selects published controls"| SRC
    STACK -.->|"Scene MatLyr links materials when needed"| SRC

    classDef root fill:#fde8df,stroke:#d99b84,color:#17212b,stroke-width:2px
    classDef layer fill:#dceef9,stroke:#91bfd8,color:#17212b,stroke-width:1.5px
    classDef optional fill:#f4f9fc,stroke:#91bfd8,color:#334155,stroke-width:1.5px,stroke-dasharray:6 4
    classDef base fill:#dceef9,stroke:#1685bd,color:#17212b,stroke-width:3px
    classDef asset fill:#ffffff,stroke:#9db9c8,color:#17212b,stroke-width:1.5px
    classDef note fill:#f5f8fa,stroke:#cbd6dc,color:#334155
    class R root
    class D layer
    class RT,S,Review optional
    class BASE base
    class B,A,Library asset
    class Session,Startup,Context note
    style STACK fill:#f8fcff,stroke:#84c83d,stroke-width:3px
```

**Reading the chart:** four boxes group layer types by class; they are not four additional USD aggregate layers. Runtime and simulation are optional, with their actual strength declared by the profile. The baseline sibling sublayers remain **DataLyr → TransLyr → VariLyr → GeoLyr**, strongest first. GeoLyr is at the bottom of BASE and the scene stack. Optional ReviewLyr sits above the baseline work layers.

The labeled arrows between columns identify the responsible layer: GeoLyr references asset/assembly entrypoints, Opinion or optional ConfigLyr selects their public controls, and a scene MatLyr can link materials for scene-owned assignments. These connections attach to the column boundaries so the middle stack remains vertical. Source packages retain their own owners; only composed packages need internal layer stacks.

- **Scene placement:** TransLyr places occurrence parents. Opinion stores manual selections; optional ConfigLyr stores independently managed presets; VariLyr defines scene scenarios, including relative adjustments inside the scenario branch. It preserves the reusable asset's implementation.
- **Assembly decisions:** DisplayPair owns its child placement and Palette variants. Its GeoLyr references Cube and Cone; its VariLyr coordinates their Finish selections. The scene selects Palette on the public assembly interface.
- **Asset decisions:** Cube and Cone own their geometry, intrinsic transforms, material bindings and reusable Size/Finish definitions. A value that depends on a variant stays in its owning variant branch (CC-21).
- **Shared materials:** the material library owns reusable shader definitions; each asset's MatLyr imports the materials it needs. Scene material overrides require an explicit responsibility and must respect asset-controlled Finish choices.
- **Authoring and persistence:** Opinion is the default editable target; persistent work/source layers are locked. Promote accepted edits to the rightful owner and variant branch, then retire superseded experimental opinions.

The supplied Omniverse environment, render and viewport-camera specs remain in the root under the CC-01 template exception. The dashed scene roles remain available for additional work without duplicating that startup content.

These are project authoring conventions built on OpenUSD, not additional USD composition rules or a universal Pixar/NVIDIA standard. Requirements below define the intended harness; documentation alone does not enforce them.

### Essentials teaching profile

The [Essentials package](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/examples/02_USDEssentials_Minimal/README.md) applies the numbered role folders, SceneROOT naming, direct sibling scene-layer stacks and Opinion-authoring policy to its scene roots. Its locally authored Cube/Cone leaves use direct asset filenames and inline content without a work-layer stack or Opinion layer. Both scene roots use Y-up, centimetres and 60 fps. Unused SIM, RUNTIME and DATA categories may remain as scaffold folders, not mandatory empty USD layers.

The fixed-material lesson assigns bindings in scene MatLyr. The [Color lesson](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/examples/02_USDEssentials_Minimal/README_ColorVariants.md) instead defines binding alternatives in asset VariLyr and selects them in scene VariLyr; it excludes the fixed scene MatLyr to avoid masking those branches. Geometry, intrinsic transforms and palette definitions remain shared. The machine-readable profile declares ownership and exact stack order. Minimal refers to the visible content and learning scope, not an exception to ownership conventions.

## 2. Why local opinions do not prevent this design

Distinguish three different authored contributions:

| Contribution | Example | Intended result |
|---|---|---|
| Variant selection metadata | Scene chooses `Finish = "Red"` on an asset instance | Overrides the asset's default selection and activates its Red branch. |
| Attribute or relationship opinion | Scene authors a colour or binding on a prim controlled by Finish | May mask the selected branch; prohibited unless it is an explicit override. |
| Transform on a separate scene parent | Scene places an instance at `(100, 200, 0)` | Contributes through transform hierarchy without competing with asset-internal properties. |

“Local wins” concerns competing opinions for particular data. It does not mean a local variant selection suppresses all content of that variant. Selection chooses a branch; the branch's properties then participate in composition. [OpenUSD variant selection API](https://openusd.org/release/api/class_usd_variant_set.html)

For example, the scene Opinion (or an optional ConfigLyr) can contain this selection without copying the asset's variant implementation:

```usda
#usda 1.0
over "World"
{
    over "Cube01"
    {
        over "Adjustment"
        {
            over "Asset" (
                variants = { string Finish = "Red" }
            )
            {
            }
        }
    }
}
```

If another scene opinion directly forces the controlled material or colour, the selection can still read Red while the visible result differs. The harness must inspect both selection and resolved effect. The same issue can arise inside an asset if its own unconditional opinions mask its variants. [Authoring Variants](https://openusd.org/release/tut_authoring_variants.html)

## 3. File ownership contract

**CC-00 — Minimum necessary composition.** Use the simplest structure that serves actual ownership, reuse, collaboration, independent editing/revision or loading needs. A **leaf asset** is an endpoint of the chosen composition: it may contain detailed geometry, materials and variants together in one self-contained file. Do not author transform operations on a leaf by default. Add an intrinsic transform only when the asset needs one, for example to correct geometry whose pivot/origin is not at the intended asset-local origin. Keep that needed transform inline in the leaf; a leaf does not need a separate TransLyr. A cube or a finished plant can be a leaf. Visual complexity and variant count alone do not require a role stack. A **composed asset** assembles independently managed contributions or child assets; it can itself be referenced into another composition. At each scope, introduce only the boundaries that have a concrete purpose and stop at self-contained leaves. Ownership remains explicit even when several responsibilities share one file.

**CC-00a — Direct-open preview environment.** Every locally authored or owned-published asset entrypoint that claims direct-open readiness must load a basic preview environment and lighting setup. For simplicity, the default is to author this environment inline in the same USD file as the asset, but outside its default prim (for example, `/Environment` beside `/Asset`). Consumers reference or payload only the declared asset prim so preview lights, ground and cameras do not enter the consuming scene. A shared external environment layer is an optional dependency when several assets deliberately reuse the same environment and that reuse justifies the extra boundary; declare it and keep its resource paths resolvable. Do not modify opaque imported originals merely to add a preview. If direct-open readiness is required for an imported package, provide it through an owned adapter or record the limitation/exception in the package profile. The preview must not author asset geometry, intrinsic transforms, material bindings or variant selections. A consuming scene owns its own lighting. Evaluate direct-open lighting and reference isolation separately; file presence alone is not visual acceptance.

### Minimal Omniverse setup — selected preview baseline

For `examples/02_USDEssentials_Minimal`, the user-supplied
`010_ASS_USD/geoANDenvEXAMPLE.usda` is the selected preview reference. Each of the
four Cube/Cone leaf entrypoints authors its geometry, optional Color materials
and variants, plus the reference's Environment, Render and OmniverseKit viewport
camera setup directly in the same USDA file. Preserve the reference's lighting,
grid ground, viewing and renderer settings; do not substitute a generic or
texture-free preview without a corresponding request.

Keep `/Asset` as the leaf's default prim, with `/Environment`, `/Render` and
`/OmniverseKit_*` as siblings outside it. Consumers reference the asset prim only.
Store the four leaf files beside one another directly in `010_ASS_USD`; this
minimal setup requires no leaf work-layer stack, Opinion layer, MatLib or Envs
folder. The reference demonstrates the preview arrangement; its `/World` name
and particular mesh do not replace each leaf's established interface or geometry.

This is a declared **Omniverse runtime profile**: the preview depends on the Kit
HDR/grid resources and `OmniPBR` shader used by the supplied reference. Record and
resolve those dependencies; inline USD content is not proof of portable,
dependency-free delivery. CC-00c/00d still require dependency-complete packaging
before a self-contained delivery claim. The profile-specific preview takes
precedence over generic texture-free suggestions. Visual matching in Kit is a
separate evaluation and must not be claimed from copying the authored settings.

**CC-00b — Asset grouping is a team decision.** Clearly distinguishable assets may be stored side by side in one directory; neither an asset identity nor an entrypoint requires its own folder. Use descriptive unique filenames and portable dependency paths. Introduce separate folders when asset-specific resources, independent ownership/versioning/publication, access boundaries or navigation make them useful. Teams choose and document the boundary; there is no universal file-count, geometry-size or hierarchy-depth threshold. The Essentials example puts its four plain/variant shape entrypoints directly in `010_ASS_USD`; complex assembly and payload examples may retain named packages. This is our project convention, consistent with NVIDIA's guidance that asset structure depends on usage and team needs, not a mandated OpenUSD disk layout. See [Why Is an Asset Structure Necessary?](https://docs.nvidia.com/learn-openusd/latest/asset-structure/asset-structure-principles/why-necessary.html).

**CC-00c — Shared resources and cleanup.** **Containment takes precedence for leaf delivery:** a leaf described as self-contained must include its required geometry, materials, textures and preview content in its file/package. Simple procedural leaves keep preview lights and materials inline and need no MatLib or Envs folders. Shared-resource authoring below describes dependent assets/library workflows; it is not independent leaf containment. Leaf simplicity does not require duplicating common resources. Assets may share a containing folder and common `MatLib`, `tex`/`textures` or other team-named resource folders. Share only resources whose identity, shader/network semantics, color-space interpretation, intended usage and revision policy are compatible; equal filenames or similar appearance are insufficient. Asset-owned resources may remain private. A shared-resource library is an explicit dependency, not a reason to introduce a full asset role stack. “Self-contained asset content” means a simple owned implementation; “self-contained delivery package” additionally requires its transitive dependencies to be included or explicitly supplied by the declared runtime.

Cleanup is an authorized, bounded migration: inventory all configured variants, payloads and resource dependencies; identify ownership and consumers; propose exact moves/merges/deletions; retain recoverable originals; then update arcs, shader asset paths, authoring metadata and dependency records coherently. Resolve relative paths from their authoring layers. Do not delete a file merely because the currently selected variant or loaded stage does not use it. Preserve variant contexts, material bindings and public entrypoints, or explicitly migrate their consumers. Report unassessed external consumers and runtime behavior. Perform tests only when requested.

**CC-00d — Optional delivery archives (immutable leaves only).** **Accepted-leaf delivery rule:** USDZ packaging is an accepted optional workflow **only for leaf assets** when the team is confident that those leaf assets **will not be modified inside themselves during production** (self-contained, read-only leaf deliverables — for example, Apple Safari / AR Quick Look publishing or frozen vendor/library leaf props whose dependencies are fully contained and supported by the declared consumer). Do **not** package scenes, composed assemblies, or assets undergoing active multi-team editing as USDZ. Retain editable sources separately; confirm dependency completeness across supported configurations before labeling any package self-contained (the `.usdz` extension alone is not proof). This remains optional for immutable leaves, not a requirement for every asset.

**Why USDZ uses zero ZIP compression (and why active Omniverse / `OVRTX` assets stay unzipped).** Per the [OpenUSD USDZ specification](https://openusd.org/release/spec_usdz.html) (AOUSD Core §16.4.1), USDZ is stored **uncompressed (`STORE`) and aligned to 64-byte block boundaries** (with no multi-disk or trailing comment padding) so consumers can memory-map (`mmap`) or slice byte ranges directly off disk or across high-latency networks **without decompressing a ZIP stream in RAM**. Standard compressed `.zip` files defeat direct `mmap`/byte-range access and are suitable only for transport/archive with an explicit unpack-before-use workflow — never rename `.zip` to `.usdz` or treat compressed `.zip` as a live USD dependency. Inside a valid `.usdz`, size reduction comes from the **`.usdc` (Crate)** binary layer and compressed textures (`.png`, `.jpg`, `.avif`, `.exr`), not from ZIP compression. Conversely, per NVIDIA's [OpenUSD Cheatsheet](https://docs.nvidia.com/learn-openusd/latest/openusd-cheatsheet.html), keep assets as **unzipped folder packages** (`asset.usda` + `payload.usdc` + textures) whenever active multi-team layer editing, incremental sublayer overrides, heavy **Omniverse RTX (`OVRTX`)** streaming, or **`OmniPBR` / MDL** shaders are required (`.usdz` is read-only at runtime, cannot accept internal sublayer edits, and cannot self-contain `OmniPBR`/MDL without falling back to `UsdPreviewSurface` or MaterialX). Use USD-aware packaging, inspect transitive dependencies across variants/payloads and previews, do not silently flatten variants, and measure performance against a declared workload rather than inferring speed from the archive extension.

**Scaffold versus active composition.** The numbered folders and named role layers below are the convention whenever their categories are used. Every composed-scene or composed-asset starter must provide the full conventional folder/work-layer scaffold so available responsibilities are discoverable; a script or skill may generate it. This is the starting template, not a requirement to keep every category in the finished package. The owner decides which boundaries serve the intended use, then removes unused folders/layers and their incoming sublayer/reference/payload dependencies and stale authoring/lock metadata safely. Empty template slots need not be composed. Teaching examples may retain the full category-folder scaffold at scene scope to demonstrate the catalogue, with only needed USD contributions active. A self-contained leaf starts directly without this composed-package scaffold. A nested composed asset uses the scaffold as its starter and is then tailored to its own needs; it need not retain every ancestor's folders.

The role-separation, Root and Opinion requirements below govern composed packages. They do not require a leaf to externalize its geometry, transforms, materials, variants or authoring target. A standalone leaf is edited in its own file. An intentional payload wrapper remains appropriate for a loading/lofting requirement even when its source geometry is simple.


**CC-01 — Root assembly and default Opinion authoring.** Opinion is an editing workflow, not a mandatory layer for every asset interface. A simple lofted wrapper such as CubeLofted may omit it; edit the interface directly when appropriate. Where Opinion is used, its canonical folder is `050_OPINION_LYR`. The root establishes stage metadata and includes scene sublayers. Select the scene’s declared Opinion file as the default editable authoring target; protect the other persistent work layers and referenced assets. Opinion is the default persistent home for scene selections and ordinary working overrides. It may start empty, but saved selections are intentional scene state and need not be promoted merely because they are accepted. Declare its owner and sharing scope. Move contributions only when ownership, reuse or configuration management requires it; retire only the superseded opinions. Keep routine edits out of the root. Session remains available for transient previews and can mask Opinion; it is no longer the default target.

**Opinion filename scope.** The first rule is ownership scope: name a scene-specific Opinion layer `OpinLYR_Scene<SceneName>.usda`, using the owning scene's recognizable name, such as `OpinLYR_SceneDefault.usda` or `OpinLYR_SceneColorVariants.usda`. For an intentionally shared Opinion layer, use `OpinLYR_<Purpose>.usda` and document its purpose and consumers because edits affect every consumer; absence of the `Scene` marker expresses intended shared scope, not compatibility with every scene. Use a purpose-scoped name for an asset/assembly-owned Opinion workflow. The older generic `OpinLYR_default.usda` convention is superseded for new work; it may remain in historical examples or imported packages, but is not the scaffold default. Author/team identifiers are optional and omitted by default. When needed, append a dot-separated identifier before lowercase `.usda`: `<base>.name.usda`, for example `OpinLYR_SceneDefault.jph2.usda`. The identifier marks a contributor or working stream, not access control or asset identity. Do not invent an identifier. Use additional scene identity when short names would collide. Update composition arcs and authoring/lock metadata whenever a file is renamed.

**Kit root exception:** the active root remains API-writable because this Kit build saves camera settings and the authoring-layer identifier in root metadata. Hard-locking it prevents these host operations. USD layer edit permission does not restrict individual metadata fields, so this exception also leaves the root technically editable; selecting Opinion and disabling automatic authoring protects the normal workflow, not every possible root edit. Referenced asset roots remain protected. The helper never saves USD files, but Kit's explicit save operations may persist its root settings. Other applications must declare their own host requirements rather than assume this exception is universal.

This default is an application behavior. Roots declare `cc:defaultAuthoring = "opinion"` and a relative `cc:opinionLayer` path. Kit also receives the relative path in `omni_layer.authoring_layer` for restoration on direct open. The helper selects that target through the Kit API and protects persistent work/source layers; use the launcher for the full protection policy. Older session-policy roots remain supported. No automatic promotion or saving is implemented. A shared Opinion file affects every scene composing it; independent projects need their own copy.

**Application-template baseline exception.** Jan's supplied `SceneROOT_Example.usda` is the standard starting scene for this project's Omniverse profile. Preserve its stage metrics, identity `/World`, top-level `/Environment` and `/Render`, and `OmniverseKit_*` viewport camera opinions. Those supplied application startup specs may remain in the root, including their transforms and material/light settings. New asset occurrences and project edits still follow the layer ownership rules. Record this exception and the template revision in the profile; do not duplicate the startup environment in new scene layers or insert coordinate corrections without evidence. This selects a concrete project baseline, not one universal startup scene for every Omniverse application/version.

| Owner | Allowed responsibility | Excluded from normal authoring |
|---|---|---|
| `GeoLyr.usda` | Define needed instance hierarchy, reference published asset entrypoints with their required prim type (including transformable `Xform` sites), author `group` kind on the hierarchy prims it defines (CC-31), and own only explicitly assigned properties | Overrides of a referenced asset's kind; transform values owned by TransLyr or variants; accidental host-generated identity transform/visibility opinions; variant definitions/selections; copied asset geometry in scene layers |
| `TransLyr.usda` at the owning scope | Ordinary transforms: scene placement, assembly placement or asset-internal transforms according to ownership | Transforms owned by another package; variant definitions; conditional transform values extracted from variants |
| `OpinLYR_Scene<SceneName>.usda` | Default saved scene selections and working overrides | Accidental masking of scenario-controlled choices |
| `ConfigLyr.usda` / `ConfigLyr_<Purpose>.usda` | Optional independently managed selections of existing variants | Mandatory storage for every selection; duplicated asset variant implementations |
| `VariLyr.usda` | Variant definitions and scene scenario contents; conditional selections/adjustments inside those branches | Duplicated asset variant implementations; arbitrary edits to private asset properties |
| `MatLyr.usda`, when needed | Scene material resources and explicitly assigned scene material responsibilities | Unconditional binding or shader overrides that silently defeat asset finish variants |
| Asset package | Geometry, intrinsic transforms, materials, reusable variants and their public interface, generally loaded as Payload/Reference                | Placement of a particular instance in a particular scene |

**CC-02 — Minimal hierarchy and transform ownership in composed packages.** GeoLyr defines only needed hierarchy and composition arcs, using the prim type required by the published interface. A transformable `Xform` reference site is valid and often needed; `Scope` is for grouping-only organization, not a substitute for an asset's transformable reference site. GeoLyr must not author transform values owned by TransLyr or by variant branches, nor variant definitions/selections. After creating a reference through Kit, inspect the authored properties. Remove automatically generated identity `xformOp:*` values, `xformOpOrder`, reset-stack tokens and `visibility = "invisible"` opinions unless GeoLyr intentionally owns them. Identity values are real local opinions and can mask stronger-intent variant values when they target the same property on the same prim path. An `Xform` type with no authored operations is not itself a transform opinion. Ordinary placement belongs in the rightful TransLyr; it may target the reference-site path when no variant owns the same properties. If a variant controls that same transform on that path, keep its conditional values in the variant branch and use a distinct adjustment/placement parent or child path as needed to preserve both contributions. Do not add `Scope`, `Xform`, layers or properties without a purpose. Variant-dependent transforms remain in their rightful variant context under CC-07/09. File names are conventions; inspect authored content. See Pixar's [`UsdGeomXformable`](https://openusd.org/release/api/class_usd_geom_xformable.html) and [variant strength example](https://openusd.org/release/tut_authoring_variants.html).

## 4. Asset interface and lofting contract

**CC-03 — Asset-owned alternatives.** A choice meaningful independently of a particular scene belongs in the asset: finish, detail, configuration or intrinsic articulation. Define it once in the asset package's variant layer at the hierarchy level that owns the choice. Assemblies are assets too: a robot-wide finish can belong to the robot assembly, while its hand or screw has separate intrinsic defaults. The scene selects a published choice rather than copying its implementation. Apply role separation within composed asset and assembly packages where needed (CC-00); leaves keep their alternatives inline.

**CC-04 — Public interface.** Publish stable entrypoint paths, variant-set names, available choices, defaults, supported parameters, units, up-axis and origin/pivot conventions, together with **explicit positive and negative fitness declarations** (what target profiles or simulation purposes the asset *is* fit for — e.g. `SimReady` / `UsdProfiles` / `IDTA 02026` `PosModelPurpose` — and what it is *explicitly not* fit for, e.g. `NegModelPurpose` such as visual-and-ports-only with no PhysX colliders or thermal FMU). `upAxis` declares the stage coordinate convention; changing it does not rotate existing geometry or authored transforms. When source and target axes differ, author and validate an explicit coordinate conversion at the owned package boundary. Identify private implementation paths. The interface also declares what the asset is and how it connects: the root prim's type, its kind and the applied API schemas consumers may rely on (CC-31), its class labels and their taxonomy (CC-32), its source identity (CC-27), and its public ports and any class prims consumers may override (CC-33). An asset's default values must not accidentally mask its own variants. Interface changes require an explicit compatibility decision.

**CC-05 — Lofting location.** Keep lofted information in the asset interface, above a payload when a payload is used. This can advertise lightweight variant information while heavy implementation remains behind the payload. A separate asset-owned interface/loft layer is optional. No scene LoftLyr is required merely to discover referenced variants.

Lofting is a publishing pattern, not a new composition arc and not automatic promotion to `/World`. A scene-parent control driving several asset choices must be authored explicitly as a scene scenario. Lofted declarations must stay synchronized with the published asset. Small assets may expose their interface directly without a payload. [NVIDIA asset interfaces and lofting](https://docs.omniverse.nvidia.com/usd/latest/learn-openusd/independent/asset-structure-principles.html#reference-payload-pattern)

**CC-05a — Loading boundary and evidence.** Publish the names/defaults needed for discovery outside the payload; keep variant-dependent values in their implementation branches. Empty variant declarations may advertise the interface without duplicating geometry or bindings. An optional `ContentsLyr` aggregates the asset's role files behind the payload and owns no ordinary transforms. Define what remains discoverable under LoadNone, after loading an assembly only, and after loading its children. An unloaded assembly need not expose its private child hierarchy. Check interface/implementation agreement across supported choices after changes. Cached bounds, thumbnails and other lightweight metadata are optional and require their own update policy. Seeing variants in a UI alone does not demonstrate lofting.

**CC-05b — Native instancing boundary.** Declare which prims may be instanceable and which descendants consumers must edit independently. Put ordinary occurrence placement outside the shared shape, retain public selections at the asset root, and leave required control hierarchies editable. GeoLyr may declare `instanceable` at reference sites; it must still leave transforms and selections to their owning roles. Compatible compositions can share prototypes; different variants or composition inputs may produce additional prototypes. Do not assume one prototype per source asset or equate references with native instancing. A descendant of an instance must not be independently overridden through an instance proxy: change the source, select a supported configuration, or deliberately remove instanceability for that occurrence. Robot physics, joints and sensors require a consumer-specific boundary and acceptance; visual sharing does not certify simulation support.

**CC-05c — Input-driven instance arrangement.** A profile declares input identity/schema, normalization, occurrence mapping, permitted outputs and writer authority. Generated ordinary placement goes to TransLyr; generated public variant selections go to VariLyr. Source geometry and variant implementations remain shared. Reject ambiguous or invalid input rather than infer ownership; show the intended destinations before applying and retain input provenance and recoverable prior outputs. Offline snapshots are distinct from live telemetry or animation. Sustained live operation additionally requires time, freshness, conflict and persistence rules under CC-21/28. More varied configurations may reduce prototype sharing; evaluate performance separately from correctness.

**CC-05d — Animated point instancing and live controls.** A PointInstancer profile may replace individual occurrence prims with stable IDs and prototype-indexed arrays. Declare prototype order, ID scope/topology, units and time basis; IDs are not automatically physical-instance identities. GeoLyr owns topology, IDs and prototype references; Opinion / optional ConfigLyr selects published controls on prototype sites. Ordinary whole-cloner placement remains in TransLyr. Authored time-varying point transforms and prototype indices belong in AnimLyr under CC-21, including their derived bounds. A point's prototype index is not a variant selection or an independently editable prim.

DATA declares the input and allowed target. An explicitly activated runtime adapter validates input and writes only its declared outputs into an owned temporary contribution. Define its strength against the baked animation, rejection/staleness behavior, lifecycle cleanup and persistence route. Keep the user's authoring target independent of the runtime writer. Disable/removal must expose the saved animation without changing asset sources or unrelated Session content; saving a new clip is an explicit bake with input provenance and prior-output recovery. Profiles must distinguish source variant choices from point-level scale/motion so conditional asset behavior is not moved or masked accidentally.

`SceneROOT_MotionGraphics.usda` implements a bounded visual profile: 1,024 fixed IDs, six Cube/Cone colour prototypes, DATA-routed JSON, an eight-second AnimLyr clip and optional anonymous RUNTIME sublayer under Session. Invalid edits retain the last valid controls; no valid input leaves the bake visible. Runtime arrays deliberately override the bake and Opinion on those fields; direct Session opinions can still mask the preview. This is an example adapter for CC-28, not a general composable-binding engine, physical simulation or performance certification. See `_contracts/motion_graphics.json` and the scene README for operation and pending acceptance.

The local Lofted and Instanced examples combine the Kitchen Set's interface/payload and optional instancing patterns with our work-layer ownership. They use this project's Cube/Cone/DisplayPair and Palette sources. Instanced_Wave, Instanced_Spiral and Instanced_Rings demonstrate static JSON-driven snapshots; physics readiness, performance and host acceptance remain unestablished. Their bounded profile is `_contracts/scalability.json` in the example package.

## 5. Transform contract

**CC-06 — Separate base placement, scene adjustment and asset internals.** Preserve the asset entrypoint's required reference-site type. A reference may be hosted directly on its `Xform` site; do not add a second transform parent unless independent placement or variant ownership requires it. Use the following paths only when the responsibilities need distinct owners:

```text
/World/Cube01                    Xform reference site; GeoLyr owns arc and required type
    /Adjustment                  optional transform parent/child for an independent contribution
        /Asset                   optional child reference site when same-path opinions would conflict
            ...                  referenced asset retains its interface and variant context
```

GeoLyr may define the reference-site `Xform` and arc without transform values. TransLyr may author placement at that same path when no variant controls those same properties. When the referenced variant owns the same transform fields, keep that variant contribution in its branch and add a distinct adjustment path only if both contributions are needed. Omit unused grouping, transform parents and layers. Intrinsic asset transforms remain asset-owned. This is a proposed baseline for new samples, not a description of every existing A–H scene.

**CC-07 — Relative adjustment semantics.** Scene adjustments combine with placement. Translation is an offset in the placement parent's coordinate frame, rotation is relative, and scale is multiplicative. Define the adjustment pivot at the agreed instance origin, rotation order XYZ, and the operation list `[translate, rotateXYZ, scale]`. Neutral values are translation zero, rotation zero and scale one. Do not use a reset transform stack in this baseline profile.

A placement translation `(100, 200, 0)` and adjustment `(0, 0, 10)` yield `(100, 200, 10)` when placement rotation and scale are identity. A rotated or scaled placement also rotates or scales that offset. A world-space offset is a different profile and must be labelled explicitly.

Normal and other scene adjustment presets must supply their intended adjustment operations, values and order inside the scenario context. Do not create an unconditional competing adjustment value elsewhere in the scene stack. When no scenario contributes an adjustment, an empty adjustment transform is neutral. [OpenUSD transform operations](https://openusd.org/release/api/class_usd_geom_xformable.html)

## 6. Selection and scenario contract

**CC-08 — Two explicit authoring modes.**

- **Manual configuration:** store scene selections in the existing Opinion layer by default. Selecting Finish=Red writes selection metadata on the referenced asset instance, not a copy of Red's material values. Session is for transient previews; persistence from Session is explicit.
- **Independent configuration:** introduce `ConfigLyr.usda` only when selections need independent reuse, ownership, versioning or switching. Use `ConfigLyr_<Purpose>.usda` for multiple named configurations. Store it under `020_BASE_LYR` when using the conventional folder layout; compose it only where needed and declare its strength. A ConfigLyr selects existing variants and does not require a new variant set. Opinion may deliberately override a configuration; expose those overrides when switching presets.
- **Scene scenario:** VariLyr defines a scene-level variant whose contents select asset configurations and supply relative adjustments. The child selections belong inside that scenario's edit context.

Do not leave a direct local selection on a child while expecting a scene scenario to control the same selection. Such a selection can mask the scenario's nested choice. Clear the competing selection opinion from its actual owning layer; do not equate clearing with writing an empty-string selection, which can block weaker selections. [UsdVariantSet selection and blocking](https://openusd.org/release/api/class_usd_variant_set.html)

**CC-08a — Promote placement into scenarios deliberately.** When an interactively authored layout in `TransLyr` becomes scenario-controlled, preserve the original layer as provenance, then author the complete initial layout in the default scenario variant and each alternative layout in its own variant context. Exclude the superseded unconditional placement opinions from the active composition; do not leave them active beneath the scenario opinions, where they can mask or constrain the result. Preserve unrelated `TransLyr` contributions. Record the source layer, destination variant(s), affected prims/properties and exclusion mechanism in a note or report. Evaluate every promoted variant after reopening the stage, including the original layout.

This rule is property- and prim-specific. For example, a scene `MatLyr` may keep `/World/Cube` bound to Blue while `/World/Cone` becomes scenario-controlled:

```text
MatLyr                         Cone VariLyr
  Cube  -> Blue                  Blue  -> Blue material
  Cone  -> retained provenance    Red   -> Red material
                                 Green -> Green material
```

The active unconditional Cone binding must be cleared, excluded or split out of `MatLyr`; the Cube binding remains. The same pattern applies when only the Cone's transform becomes scenario-controlled: migrate or isolate that transform while leaving unrelated transforms in `TransLyr`. Disabling a complete layer is appropriate only when all of its relevant opinions have been superseded. A retained source or note is evidence of provenance, not an active competing opinion.

**CC-09 — Ownership of deltas.** A variant dropdown change normally creates selection metadata. Editing the contents of a variant is a different operation. Asset-specific variant-content changes require an asset-authoring workflow and versioned publication. A scene-specific extension must be explicitly classified and authored under scene ownership, rather than silently rewriting or duplicating an asset alternative.

Independent scene variant sets should control disjoint properties. Coordinating overlapping choices requires an explicit scenario owner and precedence rule.

## 7. Material contract

**CC-10 — Asset finish ownership.** Asset finish variants own their documented material changes or bindings at the hierarchy level with rightful ownership. That level's MatLyr owns fixed material assignments, material resources and non-variant material work. Variant-dependent bindings, selections or shader opinions belong inside that level's VariLyr context. Scene MatLyr may supply unrelated scene materials and resources. It must not write competing values on finish-controlled targets as a routine default.

A deliberate scene material override is a separate, labelled mode. State which finish behavior it supersedes and how to remove it. Material binding has its own resolution rules, including hierarchy and binding strength; evaluate the resolved material, not only the layer list. A material change may select a binding or change shader inputs, depending on the asset interface. Neither is automatically an additive blend. [Material binding API](https://openusd.org/release/api/class_usd_shade_material_binding_a_p_i.html)

**CC-10a — Portable material default with a preview fallback.** A locally authored material uses **OpenPBR Surface in MaterialX** as its default surface and always carries a **UsdPreviewSurface** fallback on the same Material prim.

1. **Default route.** Author the surface as an OpenPBR shader node (`info:id = "ND_open_pbr_surface_surfaceshader"`) and connect it to the material's MaterialX terminal, `outputs:mtlx:surface`. This applies to inline leaf materials, an asset's MatLyr and shared libraries (CC-15).
2. **Fallback route, always authored.** The same Material prim also holds a `UsdPreviewSurface` shader connected to the universal terminal, `outputs:surface`. It is part of the material definition, so it travels through references, variants, payloads and packaging. A consumer that reads no MaterialX still shows the material. A material with only the fallback is a declared exception, not the default.
3. **One set of values.** Derive the fallback from the OpenPBR values; do not tune it as a separate look. Publish each shared value once as an interface input on the Material (`inputs:<name>`) and connect every shader to it, so one edit or one variant opinion reaches every route. A finish variant (CC-10) changes interface inputs or the binding; it must not change one route only.
4. **Match as closely as the fallback allows.** Use a recorded mapping, with the table kept apart from the code that applies it. The baseline is `base_color` → `diffuseColor`, `base_metalness` → `metallic`, `specular_roughness` → `roughness`, `specular_ior` → `ior`, `coat_weight` → `clearcoat`, `coat_roughness` → `clearcoatRoughness`, `emission_color` → `emissiveColor`, `geometry_opacity` → `opacity`, plus the normal map. Both routes read the same texture files with the same colour-space intent. A value that needs a conversion gets a recorded conversion, not a copied number. OpenPBR features the fallback cannot express (for example fuzz, thin film, subsurface, coloured or dispersive transmission, anisotropy) are approximated, and the difference is recorded with the material. The fallback is a declared approximation; this rule does not claim equal appearance across renderers.
5. **MDL stays OpenPBR.** Omniverse RTX renders the MaterialX route by translating it to MDL, so a separate `outputs:mdl:surface` terminal is not required. Where a profile needs an explicit MDL terminal, it uses the OpenPBR model in MDL where the pinned Kit version provides one, driven by the same interface inputs. Another MDL material (OmniPBR, OmniGlass, a vendor library) is a profile exception with a stated reason, for example a feature the pinned renderer lacks on the MaterialX route.
6. **One binding.** Geometry binds the Material once; the consumer selects the terminal for its render context. Do not author per-renderer bindings or duplicate materials to offer the routes.
7. **Boundaries.** Imported packages keep their materials (CC-25), and the supplied Omniverse template content keeps its OmniPBR ground under the CC-01 template exception. When an imported material needs the missing route, add it in an owned adapter layer and leave the original unchanged. This rule covers the visual surface only. Contact values belong to a separate physics material bound with `material:binding:physics`. The non-visual sensor class (`omni:simready:nonvisual:*`) is authored on the same Material prim as the look and follows that material's owner, but it is a separate set of values that the surface shaders do not supply; a finish variant that changes paint or coating may need to change the sensor coating with it. CC-10b and CC-10c govern them.
8. **Evidence (CC-12).** Record per material that the `mtlx` terminal resolves to the OpenPBR node and the universal terminal to `UsdPreviewSurface`, which inputs are shared, the mapping revision and the known differences. A side-by-side view in the target renderer and in a preview-only consumer is separate evidence. Terminal presence does not establish a visual match.

Render-context terminals and `UsdPreviewSurface` are OpenUSD mechanisms; MaterialX and OpenPBR are ASWF standards; the translation to MDL is Omniverse behaviour that depends on the Kit version; choosing OpenPBR as the default and requiring the fallback is this project's convention. [UsdShadeMaterial](https://openusd.org/release/api/class_usd_shade_material.html) · [UsdPreviewSurface specification](https://openusd.org/release/spec_usdpreviewsurface.html) · [OpenPBR Surface](https://academysoftwarefoundation.github.io/OpenPBR/)

**Adopted state (0.4.1, 2026-12-29).** The 16 locally authored materials of both examples carry both routes with shared interface inputs, written by `tools/adopt_openpbr_materials.py`; their fallback values are unchanged. The baseline mapping is [profiles/openpbr-preview-mapping.json](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/profiles/openpbr-preview-mapping.json), revision 1, and each material names it. The supplied template ground keeps OmniPBR. `tools/contract_check.py` checks the terminals and the shared values (CCK-60). The older example generators still write only the fallback. No Kit or renderer comparison was run, and the OpenPBR node was not validated against a MaterialX library here.

**CC-10b — Sensor class on the look material.** Applies when the declared profile includes non-visual sensors (lidar, radar, acoustic or ultrasonic).

1. **Where it sits.** Author the sensor class on the same Material prim as the look: `omni:simready:nonvisual:base` (required), `omni:simready:nonvisual:coating` and `omni:simready:nonvisual:attributes`. It follows that material's owner (inline leaf, asset MatLyr or shared library). Do not create a second material or a second binding for it.
2. **A separate set of values.** The class is not derived from the surface shaders, and the sensors do not read the visual look by default. Decide it from the engineering material and surface treatment (CC-15), and record who decided.
3. **The material stays complete.** A material with a sensor class still carries its surface routes (CC-10a). The sensor attributes alone do not define a material.
4. **Variants.** A finish variant that changes the base material, the paint or the coat authors the matching sensor tokens in the same branch (CC-10), or the asset interface states that the class does not change with that variant.
5. **The check is ours.** OpenUSD accepts any word in these tokens. Check them against the table of the pinned SimReady revision, including its exact spelling. A missing `base` or the value `none` reads as unlabeled; it is a finding where the profile requires a class.
6. **Boundaries.** Add a missing class to an imported material in an owned adapter layer (CC-25). A profile without non-visual sensors records this rule as not applicable (CC-12) and says so in its negative fitness (CC-04).

**CC-10c — Physics material: neutral base, one contribution per solver.** Applies when the declared profile includes physics.

1. **A separate material.** Contact values sit on a physics material with `UsdPhysicsMaterialAPI` (`physics:staticFriction`, `physics:dynamicFriction`, `physics:restitution`, `physics:density`), bound on each collider with `material:binding:physics`. They are not shader inputs, and a change of the look does not change contact behaviour. The owner is the asset's PhysicsLyr for intrinsic values, or the leaf itself when it is self-contained (CC-00).
2. **Solver-neutral base.** The four `physics:*` values form the base and stay free of solver-specific opinions. The base is complete and valid with no solver selected.
3. **One switchable contribution per solver.** Solver schemas and attributes (for example PhysX, Newton or MuJoCo material APIs) go into one contribution per solver, declared in the profile and written as opinions on the same physics material prim.
   - **Storage.** Each solver has its own variant set on the asset's default prim, named after the solver (`PhysX`, `Newton`, `MuJoCo`), with the options `Disabled` and `Enabled`. `Disabled` is empty. `Enabled` holds only a payload to one file with that solver's opinions, for example `runnables/physics/physx.usd`. The variant sets belong to the asset's VariLyr, or to the leaf itself. The payload files are part of the PhysicsLyr responsibility. Always-loaded sublayers, one per solver, do not meet this rule.
   - **One active solver.** The published default is `Disabled` for every solver. The scene or the simulation profile selects at most one. Do not rely on a solver to ignore foreign values: some read names from another solver's schema.
   - **Declared exception.** A leaf made for exactly one solver, outside a SimReady profile, may keep the opinions inline in the `Enabled` option and may publish `Enabled` as its default. The profile names the solver and the reason. The values still stay out of the base.
   - **Record per solver** which base values it reads and ignores, and which names it reads from another solver's schema. A payload carries such foreign names only where the pinned schema or isolation policy allows them.
4. **Units.** Density is mass per cubed stage unit. State the stage units with the value, and check it again after a unit conversion (§21). An explicit mass wins over density.
5. **Not material properties.** Break force and break torque belong to the joint in PhysicsLyr. Hardness, toughness and soft-body parameters have no standard OpenUSD place; a project attribute or a pinned solver schema carries them and is labelled as such.
6. **Fitness is declared.** A physics binding does not make an asset fit for a simulation. The asset states the goal it is ready for through the positive and negative fitness of CC-04, naming the profile and its version.

**Evidence for CC-10b and CC-10c (CC-12).** Static checks can establish that the class tokens exist and are in the pinned table, that the material has a surface, that every collider has a physics binding, that the base holds no solver values and that each solver selection composes only its own contribution. Check every selection, not only the saved one. Sensor returns and contact behaviour are runtime acceptance with a pinned runtime, scenario and tolerance.

The `omni:simready:nonvisual:*` attributes are NVIDIA SimReady requirements read by Omniverse RTX sensors; `UsdPhysicsMaterialAPI` and the `physics` material purpose are OpenUSD mechanisms; the solver schemas belong to their vendors. The variant sets, the payload per solver and the isolation of solvers follow NVIDIA's SimReady rules RV.001–RV.011 (Foundation 2026.10.0). The SimReady metadata for these variants is required only where the profile targets SimReady. The other ownership and separation rules are this project's convention. [SimReady multiple solvers](https://nvidia.github.io/simready-foundation/latest/guides/multiphysics_solvers.html) · [SimReady isolation matrix](https://nvidia.github.io/simready-foundation/latest/rules_and_reqs/core/runtime_variants/runtime-physics-isolation-matrix.html) · [SimReady non-visual material requirements](https://nvidia.github.io/simready-foundation/latest/rules_and_reqs/nonvisual_sensors/nonvisual_materials/requirements.html) · [UsdPhysicsMaterialAPI](https://openusd.org/release/api/class_usd_physics_material_a_p_i.html) · [sources and their status](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md#material-default-and-preview-fallback-cc-10a--2026-12-28)

**Adopted state (0.4.1), CC-10b and CC-10c.** No example authors a sensor class or a physics material; the examples exclude physics, and their colliders carry no physics binding. `tools/contract_check.py` has static checks for both (CCK-61, CCK-62), tested on small synthetic files only. CCK-62 checks the variant sets, their default, the isolation of solver values on physics materials and that only one solver is active. The isolation matrix has no row for solver material APIs, so whether a MuJoCo payload may carry `newton:` material values is open.

## 8. Presenter and persistence contract

**CC-11 — Discovery is separate from authoring destination.** Variant Presenter can list sets on referenced prims, display selections and provide controls. It does not enforce our role-based file ownership merely because a file is called VariLyr. [Variant Presenter](https://docs.omniverse.nvidia.com/extensions/latest/ext_variant-presenter.html)

Required tool behavior:

1. Identify whether the user is changing a direct asset selection, a scenario selection, or scenario contents.
2. Route ordinary saved selections to the scene Opinion; use ConfigLyr only for an explicitly managed configuration. Edit scenario contents in the owning variant branch, normally in VariLyr for composed packages.
3. Preserve asset files and unrelated scene layers.
4. Save the selected destination deliberately and report unsaved/session-only state.
5. Flag a stronger opinion that masks the intended configuration.

CC-01 retains Session for transient previews; Opinion is the default persistent selection target. Do not silently merge the whole session into Opinion or ConfigLyr. Persist only the intended fields.

USD's selection API writes to the stage's current edit target. For a manual workflow, select the intended scene authoring layer and confirm the actual authored destination in the installed application. Guaranteed automatic routing requires a configured tool or adapter and acceptance evidence. The stock Presenter's precise write behavior in this installed Kit build has not been inspected here. No automatic routing or autosave is claimed as implemented.

## 9. Harness and sample acceptance

**CC-12 — Evidence before best-practice status.** Each approved sample must identify its contract/profile, supported controls, expected results, source versions and application observations. Keep API composition checks separate from viewport/UI observations. **Attribute presence checks do not establish type, engineering-unit, semantic, or runtime validity;** keep pass, warning, permitted not-applicable, and not-evaluated results distinct across static validation and live runtime acceptance.

Maintain a compact requirement-to-evidence record: requirement → CC rule/profile revision → fixture/configuration → expected result → observed result or pending status. Promotion from experiment to approved scene contribution or asset publication requires the declared evidence and an impact review of affected consumers; a successful default-stage open alone is insufficient.

For automated evaluation, materialize this record in a versioned profile and result schema: contract revision and CC IDs; upstream profile, feature and requirement versions; asset/dependency revisions or hashes; runtime/validator versions; selected variants, load states and time range; expected outcomes and tolerances; per-requirement status and evidence. Keep static findings, runtime observations and performance measurements distinguishable. A result applies to the evaluated configuration and revision; changes invalidate affected results. The shared schema and validator integration remain planned. See [simulation readiness](#simulation-readiness-and-upstream-adoption).

Planned acceptance criteria:

- Layer responsibilities match CC-01/02; geometry remains referenced.
- Asset variants and public interface conform to CC-03/04/05.
- Two references to the same asset support different scene selections without changing the source asset.
- Placement changes preserve the intended asset configuration; relative offsets obey CC-06/07.
- Manual selection and scenario mode behave as CC-08 specifies, including the conflict case.
- Material selections resolve as CC-10 specifies.
- Presenter changes persist to the intended scene layer and survive reopening; source assets remain unchanged.
- Relative dependencies resolve after relocating a complete sample folder.
- For a payload profile, published controls remain discoverable while the payload is unloaded.
- Model traversal from the stage root reaches every referenced component in each supported load state (CC-31).
- Each published asset carries its declared class labels in the declared taxonomy; no label is inferred from appearance or filename (CC-32).
- Connections and relationship targets resolve to public interface paths in every supported configuration (CC-33).

### Asset and assembly acceptance

For publication or adoption under CC-25, evaluate the [asset-interface checklist](#asset-interface-checklist) against the declared use. Record the following outcomes separately:

1. **Asset boundary:** the published entrypoint resolves the declared prim and dependencies at the recorded revision. Units, axis and placement frame match the declaration. Any conversion is explicit and owned.
2. **Independent reuse:** two occurrences can be placed and configured through supported controls without changing the source or each other. Intrinsic transforms, material bindings and variant-dependent behavior remain intact.
3. **Configuration readiness:** each claimed simulation/backend configuration meets its applicable, versioned requirements in the declared consumer. Record selected variants, payload coverage, time range and validator/runtime versions. Unsupported combinations are rejected or use an explicitly permitted fallback.
4. **Assembly readiness:** evaluate placement, attachment frames, collisions, articulation boundaries and interfaces relevant to the intended workcell use. Passing constituent assets alone cannot satisfy this criterion; record application observations where static checks are insufficient.
5. **Change impact:** after an override, dependency revision, attachment or configuration change, repeat affected checks and identify evidence that remains applicable. Keep source results and composed-instance results distinct.
6. **Identity and bindings:** for digital-twin profiles, confirm authoritative IDs were retained at intake or first authoring, occurrence identities are unique within their declared scopes, and physical-instance assignments are explicit. Evaluate identity continuity and binding resolution through repeated assembly, rename/reparent, source updates and publication under CC-27/28. Unresolved identity cannot pass the affected integration criterion.

Use pass, fail, permitted not-applicable (with reason), or not evaluated for each requirement. Missing evidence cannot count as a pass. Non-simulation profiles explicitly mark simulation criteria not applicable; no empty physics layers or artificial backend alternatives are required.

These are requirements for future checks, not tests added or run by this document.

## 10. First local example and acceptance progression

The [LayeredScene example](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/examples/01_LayeredScene/README.md), profile CC-EXAMPLE-01/0.1.1, supplies a cube with Finish and Size controls, two independently configured references, a cone, a reusable DisplayPair assembly and shared materials. Scene GeoLyr references packages, TransLyr places occurrences, and mutually exclusive manual/scenario VariLyr contributions configure them. Separate review entrypoints reproduce a masked scale and a masked nested selection. Its read-back evidence covers default entrypoints; the broader CC-12 acceptance criteria remain pending.

Evaluate selection, persistence and the declared load/instancing behavior for each profile in its target application. The scalability samples are authored extensions with acceptance pending. Extend to animation and simulation with explicit profiles rather than treating the visual examples as universal.

The old A–H examples remain useful mechanism experiments. G is closest to asset-owned variant selection; C illustrates transform separation. B and F place scene variant definitions in GeoLyr and therefore violate CC-02. None is automatically certified against this new contract. Future revisions should preserve those experiments and clearly identify new conforming samples.

## 11. Rightful ownership across nested assets

**CC-13 — Determine owner before destination layer.** Every adjustment has two independent classifications: its semantic owner (library, part, subassembly, product, or scene occurrence) and its technical role (geometry, transform, material, variant, or another explicit domain). Project requirements and the responsible team define ownership. Prim depth, file name, current selection, and current edit target are not sufficient evidence of ownership.

The routing question is first “whose decision is this?” and then “which layer and authoring context does that owner use?” A product-level material choice belongs to the product's MatLyr or VariLyr, not automatically the scene's similarly named file.

**Owner, role and layer are three things.** An owner decides; a role names the kind of contribution (geometry, transform, material, identity and so on); a layer stores it. They need not coincide: one owner may author several roles, one role may be split into bounded sublayers with named owners, and a leaf keeps several roles in one file (CC-00, CC-20). Shorthand such as “one layer per owner” or “a thin root” simplifies this; the Kit root keeps its supplied startup specs under the CC-01 exception.

| Decision | Candidate rightful owner, subject to project requirements | Destination |
|---|---|---|
| Shared definition of stainless steel appearance | Material-library maintainer | Versioned library material definition |
| A screw's standard material/grade | Screw part definition | Screw asset's material configuration and product metadata |
| Screw options: black steel, stainless steel, copper | Screw family if reusable; otherwise the assembly configuration selecting the screw | Owning asset's variants or assembly selections |
| White glossy finish across robot body panels | Humanoid product assembly | Assembly MatLyr if fixed; assembly VariLyr if selectable |
| A reusable anodized finish on an aluminium component | Component family or product assembly, according to the finish specification | Owning level's material/variant configuration |
| Placement of the left hand within an arm assembly | Arm assembly | Arm assembly TransLyr |
| Placement of robot instance 17 in a factory | Factory scene occurrence | Scene TransLyr |

**CC-14 — Assemblies coordinate through declared interfaces.** A humanoid may reference torso, hips, legs, arms and hands, each containing further assets. Its product finish should target declared finish controls or named surface groups, rather than arbitrary private mesh paths. Options include selecting published child finish variants, driving a documented material parameter, or applying a governed binding to an advertised collection. Record which mechanism is chosen and why.

For example, a BodyFinish choice may apply to the white exterior panels while leaving stainless fasteners and copper conductors unchanged. Do not infer membership from current colour. Declare stable roles or collections such as body panels and fasteners. A parent binding does not automatically defeat every child binding; account for binding inheritance, collection membership, purpose and strength, and inspect the resolved result. [USD material binding](https://openusd.org/release/api/class_usd_shade_material_binding_a_p_i.html)

An assembly selection does not rewrite the referenced component's source defaults. Persistent component changes are published by the component owner. A documented assembly override is not automatically a misplaced opinion merely because it affects a descendant.

## 12. Shared material libraries and controlled propagation

**CC-15 — Share definitions, record dependencies.** Reuse governed material definitions through compositional links or an agreed library interface. Do not duplicate shader values merely to distribute a common appearance. A derived finish should preserve its relationship to the base material and identify its intentional differences. USD references and, where appropriate, material specialization can support this; the chosen profile must define the actual pattern. [OpenUSD specializes example](https://openusd.org/release/glossary.html#usdglossary-specializes)

A library change reaches consumers only when they resolve to the changed dependency and do not mask the changed properties with stronger opinions. A copied material, a pinned older version or a local override can retain an older result. “Change steel once and everything updates” is therefore a dependency/version policy, not an unconditional USD guarantee.

Choose and record whether a project follows an approved evolving library revision or pins a released revision. Publish library updates with affected-consumer information and a controlled adoption process. Do not overwrite all historical products to force a new appearance.

Distinguish engineering material identity, surface treatment and render appearance. Changing a shader to look like copper does not update a part's engineering specification, mass properties or bill of materials. Those mappings require explicit authoritative data.

## 13. Project, team and PLM authority

**CC-16 — Record the ownership decision.** Maintain an ownership register with at least:

- Stable asset/product/material identifier and revision; occurrence identifier when instance-specific.
- Semantic owner, responsible team and scope of the decision.
- Source requirement, specification, BOM/PLM record or team decision establishing that ownership.
- Public prim/parameter/variant interface and affected property or surface group.
- Destination package, layer role and conditional authoring context.
- Permitted downstream overrides and their precedence; material/dependency version policy.

PLM, manufacturing and order/configuration systems may provide the authoritative product structure, permitted finishes and defaults. USD is their mapped scene representation, not automatically their replacement. Connector/resolver mappings, stable IDs and synchronization behavior must be specified. Changes with missing or conflicting authority are reported for resolution rather than assigned an owner from visual appearance or an LLM guess.

## 14. Inspect authored opinions, not only visual delta markers

**CC-17 — Structured opinion inventory.** The future harness must report actual authored fields and their composition context. A generic UI delta marker is not enough. Inspect both layer specifications and the composed stage; include inactive variant branches and report unavailable or unloaded dependencies explicitly.

Each record should show source layer, authored spec path, composed prim path where available, variant context, field/property, default/time-sample/relationship/list-edit type, owning package, intended owner, strength/contributing opinions, and proposed disposition. Surface material bindings, shader inputs, asset links, selection metadata and transform operations as distinct categories.

“Variant” and “transform” are not mutually exclusive delta types: a scale opinion can be authored inside a variant. Likewise, selecting a variant and editing its contents are different records. Preserve both the property's role and its conditional context.

This requirement addresses the user's reported difficulty understanding deltas in the Omniverse UI. It is not a claim that every Kit version lacks property inspection or movement tools.

## 15. Deterministic repair with AI assistance

**CC-18 — Separate discovery, decision and execution.** Use a deterministic USD-aware inspector and policy engine for classification and moves where ownership is explicit. An LLM may explain conflicts, interpret project requirements and propose mappings. It must not silently invent an owner, infer material identity from colour, or promote a scene-specific change into a shared asset or library. MCP can expose these capabilities; it is a tool interface, not the ownership policy itself.

An automatic mode may execute a specifically authorized policy for unambiguous repairs. Ambiguous ownership, destination conflicts and intentional behavior changes require a reviewable decision. Prevent wrong-layer writes through edit routing where possible; cleanup is the recovery path.

**CC-19 — Preserve authored meaning during repair.** A layer move can change strength, asset-path anchoring, variant context and resulting behavior. Distinguish a behavior-preserving relocation from a correction intended to change the result; record the expected difference for the latter.

Required repair sequence:

1. Snapshot the source revision, relevant layer content and in-memory/session state. Detect concurrent edits before applying a patch.
2. Produce a field-level move plan: contract rule, rightful owner, source/destination/context, dependency changes, conflicts and expected behavior.
3. Create the rightful owner's TransLyr if needed, and explicitly register its sublayer position. Do not choose the scene package when the assembly or asset owns the change.
4. Use USD-aware edits, preserving defaults, time samples, variant paths, connections, relationships, list operations, metadata, relative asset paths and required ancestor specs. Move related transform operations and their order coherently.
5. Evaluate the proposed destination changes and removal of source opinions together on an isolated candidate. A copied destination opinion alone can appear ineffective while the stronger source still exists.
6. Compare the declared behavior across affected variants, instances, time samples and load contexts. Check transforms, resolved materials and dependencies as applicable; incomplete coverage is reported, not called equivalent.
7. Apply the planned change transactionally with revision/conflict checks and rollback information. Remove only the source fields covered by the accepted plan; do not delete unrelated prim content or overwrite existing destination opinions silently.
8. Record an audit report containing changes, ownership authority, before/after results and unresolved issues. Repeating a completed cleanup should propose no additional changes unless inputs changed.

Do not flatten the stage as a cleanup shortcut: the authoring structure and its ownership must survive. Do not save an asset-source edit merely because its reference is visible in a scene. [USD edit-target mapping](https://openusd.org/release/api/class_usd_edit_target.html)

## 16. Next harness increments

1. Establish the ownership register and recursive layer-role rules, including TransLyr for ordinary transforms in composed packages; keep a leaf's needed intrinsic transform inline.
2. Build a read-only opinion report that explains category, owner and context.
3. Add dry-run repair proposals for misplaced ordinary transforms; include missing TransLyr creation.
4. Add candidate comparison, audit and rollback before enabling automatic repair.
5. Extend to material bindings, asset selections, nested assembly ownership and PLM-driven defaults.
6. Add LLM/MCP assistance for interpreting and reviewing difficult cases, with the same deterministic execution and evidence requirements.

These inspection and repair capabilities remain planned. The local example authoring script creates a new package using USD APIs; it does not implement generic inspection, cleanup or PLM integration. Historical examples have not been migrated.

## 17. Layer-role catalogue

**CC-20 — Define roles, instantiate only required contributions.** The following catalogue extends our agreed paradigm. Roles apply recursively to scenes and composed assets/assemblies at their rightful ownership level. A role is not necessarily one file: a team may split a contribution into bounded sublayers with named owners. Create active role layers when their responsibilities are needed, rather than composing every possible empty layer. In a composed package, ordinary transforms require the owning TransLyr. A self-contained leaf has no TransLyr by default; author a needed intrinsic transform inline in that leaf (CC-00).

This table defines responsibilities, **not strongest-to-weakest order**. Proposed filenames are project conventions, not registered USD layer types.

| Role / proposed filename | Owns | Boundary |
|---|---|---|
| Root / package interface | Stage/package metadata, composition entrypoints and sublayer assembly; published asset interface | Routine authoring stays in the relevant contribution; lightweight lofted declarations are allowed at the asset interface. |
| Geometry — `GeoLyr.usda` | Scene hierarchy, typed reference sites and arcs to public asset interfaces; native geometry inside its owning asset | Transform values owned by TransLyr or variant branches; accidental Kit-generated transform/visibility opinions; variant definitions or selections. |
| Transforms — `TransLyr.usda` | Ordinary base placement, alignment, pivots and transform operation order at the rightful scope | Conditional, animated and simulation-controlled contributions follow CC-21. |
| Materials — `MatLyr.usda` | Shading networks/resources and bindings owned at this scope | Shared definitions come from material libraries; variant-dependent bindings stay in their variant context. Physical friction/restitution belong to physics, even when represented through a material prim. |
| Variants — `VariLyr.usda` | Owned alternatives, scene scenarios and selections of published asset choices | Asset-specific definitions remain asset-owned; scene selections do not copy their contents. |
| Rig — `RigLyr.usda` | Skeleton structure, rest/bind data and skinning bindings; declared rig interfaces | No assumption that USD contains an executable DCC control rig. Robot physics joints and articulations follow Physics. |
| Animation — `AnimLyr.usda` | Authored motion, animation bindings/clips and intended time-varying property animation | Separate from rig structure, solver predictions and live measured state. |
| Environment — `EnvLyr.usda` | Environment assembly, backdrop/ground resources and environment-specific settings | Reference reusable environment assets; separate light definitions, material work and ordinary placement into their roles. |
| Cameras — `CamLyr.usda` | Camera prim definitions, optics and camera-specific settings | Base pose uses TransLyr; authored camera motion uses AnimLyr. Render-camera selection belongs to Render. |
| Lighting — `LightLyr.usda` | Light prim definitions, intensity, colour, light linking and light-specific resources | Base pose uses TransLyr; animated values use AnimLyr. A dome light, including its environment texture, belongs here. |
| Physics — `PhysicsLyr.usda` | Bodies, collision, mass/inertia, joints, limits, drives, physics materials and simulation setup | Intrinsic setup stays in the asset; scene integration stays in the scene. Solver outputs are separate. Backend-specific contributions need explicit profiles. |
| Behavior — `BehaviorLyr.usda` | Declared controller/behavior connections and application graph configuration | Action graphs are one implementation. Execution needs a compatible runtime; layer composition alone does not execute logic. |
| Simulation results — `SimLyr.usda` | Deliberately published solver results and result overlays | Record scenario, solver/configuration, time and provenance. Large/transient results may remain external. |
| Project data — `DataLyr.usda` | Project/occurrence IDs, integration mappings and stable or slowly changing contextual facts | No second owner for intrinsic product facts; no telemetry history by default. May aggregate project-specific sublayers. |
| Runtime snapshot — `RuntimeLyr.usda` | Explicitly persisted operational snapshots | Live state may stay in external/runtime/session storage. Never silently save it into asset source or base transforms. |
| Properties / semantics — `PropertiesLyr.usda` | Intrinsic product facts, classifications and supported capabilities at their owning package | Project mappings belong in Data. Schema and source authority must be declared. |
| Connection interfaces — `PortsLyr.usda` | Reusable asset-owned ports, attachment interfaces and their semantic definitions | Ordinary port placement follows TransLyr; schema-specific frame data follows its declared semantic owner. |
| Assembly topology — `ConnectionsLyr.usda` | Connections between public ports of composed instances | Does not duplicate ports; physics constraints belong to Physics. Declare which representation owns each relationship. |
| Render / presentation — `RenderLyr.usda` | Render settings, products/outputs and active camera relationships | Renderer/application-specific settings need a supported profile. Does not own light or camera pose. |
| Sensors — `SensorLyr.usda`, optional | Sensor definitions, calibration parameters and sensor-specific configuration | Useful for commissioning/robotics; camera optics can remain Cam-owned. Explicitly assign overlapping fields; live readings belong to runtime/data services. |
| Review overrides — `ReviewLyr.usda`, optional | Explicit, temporary review exceptions with owner, reason and disposition | Never a permanent catch-all or a hidden replacement for VariLyr/TransLyr/MatLyr. |

The additional roles most relevant beyond the user's initial list are **physics, behavior, simulation results, runtime snapshots, intrinsic properties, connection interfaces/topology and render settings**. Sensors and review overrides are optional project capabilities.

### Capability groups (informative)

This subsection adds no requirement. It maps five capability groups, as a reusable-asset course teaches them, onto the roles above. Each contribution keeps one role and one owner; a group may span several roles and scopes.

| Capability group | Roles in this contract | Owning scope |
|---|---|---|
| Visual & appearance | `MatLyr` | Asset for its own materials and bindings; shared definitions come from material libraries (CC-10, CC-15). Variant-dependent bindings stay in their variant context. |
| Physics & perception | `PhysicsLyr`; optional `SensorLyr` | Asset for intrinsic setup, scene for integration. Backend-specific contributions need explicit profiles: one switchable contribution per solver and at most one active (CC-10c, CC-21). Solver results go to `SimLyr`. Perception needs no layer of its own where sensors read visual or collision geometry; the sensor class sits on the look material (CC-10b), physics materials follow CC-10c, sensor prims and their outputs follow CC-20a, and camera optics can stay in `CamLyr`. |
| System & process | `PortsLyr`, `BehaviorLyr`; `ConnectionsLyr` | Ports: asset (CC-33). Behaviour: declared connections in `BehaviorLyr`; executable models such as FMUs bound per CC-30, the type-level model at the asset, instance parameter sets and I/O maps at the occurrence in DATA, system wiring at the assembly or scene. Connections between instances: `ConnectionsLyr` at the composing scope (CC-33). |
| Lifecycle & identity | `PropertiesLyr`; `IdentityLyr` under `DataLyr` | Asset for intrinsic facts and classifications (CC-32) and its outward source identity on the asset root (CC-27 storage). Assembly for its child occurrence IDs; scene or installation DATA for occurrence and physical-instance IDs. The records stay in their authoritative systems (PLM, ERP, AAS); passports such as the EU DPP stay external, linked via outward IDs (CC-27). |
| Live control & OT | `DataLyr` integration mappings; `ConnectionsLyr`; `RuntimeLyr` | Scene or installation. Mappings in DATA (CC-22); fieldbus and controller wiring at the assembly or scene (CC-30). Binding declarations and execution records sit beside the package, not in a layer (CC-28). Live values stay in runtime, session or external storage (CC-28 P0); `RuntimeLyr` holds only deliberate snapshots. Nothing live ships with the asset. |

Root, GeoLyr, TransLyr and VariLyr carry every group. RigLyr, AnimLyr, ReviewLyr and the scene presentation roles (EnvLyr, CamLyr, LightLyr, RenderLyr) sit outside these five groups. The "supported capabilities" in PropertiesLyr are product facts of one asset, not these groups.

A capability group is a teaching grouping. It is not a USD layer type and not a new role; the unit of this contract stays the role at its owning scope. The word follows NVIDIA SimReady: "SimReady assets are defined by their capabilities" ([SimReady specification](https://docs.omniverse.nvidia.com/simready/latest/overview/simready-spec.html)). NVIDIA Learn OpenUSD calls such layers workstreams: "assets should model workstreams into layers" ([Modeling Workstreams](https://docs.nvidia.com/learn-openusd/latest/asset-structure/workstreams/modeling-workstreams.html)). The ASWF USD Working Group guidelines divide layers "by department/work/contribution/content" ([Guidelines for Structuring USD Assets](https://lf-aswf.atlassian.net/wiki/spaces/WGUSD/pages/11273723/Guidelines+for+Structuring+USD+Assets)). All three were opened on 2026-12-22 ([sources](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md#capability-group-terminology--2026-12-22)). Another ontology may cut the groups differently. A team agrees on its cut at the start; an agent knows it only when it is written down, for example in the profile, and checked.

**CC-20a — Sensor prims and their outputs.** Applies when the declared profile includes sensors.

1. **The sensor is a prim.** A lidar, radar or acoustic sensor is a typed prim with its API schema and configuration values. It belongs to the SensorLyr of the owning scope: the asset when the sensor is part of the product, the scene when it is part of the installation.
2. **Placement and optics.** The sensor's pose is ordinary placement and follows CC-21. Camera optics can stay in CamLyr; assign overlapping fields explicitly.
3. **What it does not own.** The class of the scanned parts stays with their materials (CC-10b). SensorLyr never writes onto other assets' materials.
4. **Outputs.** The render product that names the sensor and its render variables belong to RenderLyr, together with renderer settings the sensor needs. Live readings belong to the declared runtime mechanism (CC-23), not to SensorLyr.
5. **Schema dependency.** Sensor prim types and their attributes come from application extensions. Pin the extension and its version in the profile. A plain OpenUSD runtime stores such a prim without knowing its type, so a static check there cannot validate it.
6. **Sensor family.** State whether a sensor is computed by the renderer (reads geometry and the sensor class) or by the physics engine (reads collision shapes and body motion). A physics raycast is not a lidar and returns no material information.
7. **Evidence.** A composed sensor prim with its render product is a static result. That a scan runs and returns the expected classes is runtime acceptance (CC-12).

The sensor schemas and their behaviour are Omniverse and Isaac Sim product behaviour that depends on the version; the split between SensorLyr, RenderLyr and the material is this project's convention. No example contains a sensor prim, and no scan was run (0.4.1).

## 18. Rig, animation and transform ownership

**CC-21 — Route by meaning and context, not property spelling alone.** CC-02 prohibits GeoLyr from taking transform values owned elsewhere, rather than banning every authored transform property there. Route each contribution by its declared owner; not every matrix or time sample belongs in TransLyr.

| Contribution | Destination |
|---|---|
| Ordinary asset/assembly/scene placement | Rightful owner's TransLyr; create it if absent. |
| Variant-dependent transform alternative | Rightful owner's VariLyr, inside its branch. |
| Authored moving-camera path or object motion | AnimLyr, with declared operation and time ownership. |
| Skeleton rest/bind transforms and skinning data | RigLyr. |
| Physics joint frames, mass-frame data and constraints | PhysicsLyr. |
| Published solver pose/result | SimLyr. |
| Current measured pose | Declared runtime mechanism; RuntimeLyr only for deliberate persistence. |

**Differentiate rig and animation.** Rig describes the structure and binding that can be animated; animation supplies motion. OpenUSD distinguishes skeleton/binding data and skeletal animation. It does not make every DCC rig portable as executable controls. A mechanical robot may instead use rigid-body articulation and controller configuration, so do not require a skeletal RigLyr for every robot. See [UsdSkel](https://openusd.org/release/api/usd_skel_page_front.html) and [UsdPhysics](https://openusd.org/release/api/usd_physics_page_front.html).

For ordinary placement plus animation, prefer separately owned parent/child transforms or explicitly named operations with one declared owner for the complete operation order. If animation replaces a base pose on the same property, declare that competition and its intended strength. A stronger default can mask weaker animation; splitting values into differently named files does not solve it.

Conditional content remains conditional: a variant choosing an animation, physics backend or rig configuration lives in VariLyr and can reference the appropriate contribution. Cleanup must preserve that context rather than making the selected contribution unconditional.

## 19. Project data and runtime integration

**CC-22 — Data aggregation with bounded responsibilities.** Use DataLyr as a thin project-data aggregate when several sources or owners justify subdivision. A possible commissioning profile is:

```text
DataLyr.usda                 # composes project-data contributions
  Data/IdentityLyr.usda      # occurrence IDs and system-to-USD mappings
  Data/UNSMappingLyr.usda    # namespace/tag -> target property contract
  Data/ContextLyr.usda       # approved installation/project context
```

These are sublayers, not child prims or external message queues. Nested sublayers remain in the same local layer stack. Their order resolves conflicts only where authored fields overlap; ideally their contracted ownership is disjoint. Relative paths are anchored to the layer containing them.

OPC UA and MQTT are integration mechanisms, not ownership levels. A project may split mappings by connector or domain when different teams maintain them, but each target property still needs one authority. UNS mappings should identify source identity, target prim/property, units/conversion, coordinate frame, timestamps/time basis, quality/staleness handling, update policy, permitted writer and persistence policy. Keep credentials and transport execution outside authored scene data.

Separate three lifecycles:

1. **Configuration:** which source supplies which property — DataLyr and external connector configuration.
2. **Live state:** incoming measurements — runtime/session/external storage as the application requires.
3. **Published evidence:** a deliberate snapshot or solver result — RuntimeLyr or SimLyr with provenance and time semantics.

Variants express discrete supported configurations; they are not a high-frequency telemetry mechanism. Selecting a commissioning scenario may choose mappings/controllers, but does not subscribe to MQTT or run a controller by itself.

The user's “Fabric Azure” integration needs its project-specific service contract recorded before implementation. Microsoft Fabric/Azure services and NVIDIA Omniverse Fabric must not be treated as interchangeable. This catalogue does not select or implement either integration.

## 20. Strength, operating modes and contract profiles

**CC-23 — Explicit conflict and writer policy per profile.** In this project's scene paradigm, GeoLyr is the bottom (weakest) scene sublayer; the other scene contributions are stacked above it. Each scene/package profile must state its actual sublayer order, including the relative order of the layers above GeoLyr, allowed overlapping fields and reasons for those overlaps. This is a project convention; layer names do not impose strength in USD. Ordinary local property opinions can still mask variants; moving them to TransLyr or MatLyr does not weaken them automatically.

The promotion rule in CC-08a is a lifecycle transition, not a requirement to mute every `TransLyr`. A profile may use layer exclusion, a declared persistent muting mechanism, or a split layer, but it must make the inactive state explicit and recoverable. Muting or disabling a layer is not evidence that all relevant opinions were migrated; the evaluation must check completeness and preserve unrelated placement work.

For competing animation, simulation and live updates, define a mode such as authored playback, simulation or live commissioning. Specify which writer owns each controlled property in that mode, how other writers are disabled and how state is restored when leaving it. Do not allow three independent writers to race and rely on whichever layer happens to be strongest. Runtime data outside USD composition requires runtime authority controls as well.

Each role declaration needs: owning scope/team; source authority; allowed prims/fields; unconditional or variant context; edit target; persistence and update frequency; dependencies; allowed overrides; conflict policy; lifecycle; and planned acceptance evidence. Contracts/validation reports belong alongside the package, not in a fictional validation layer expected to enforce itself.

## 21. NVIDIA alignment and readiness requirements

### Comparison with NVIDIA asset and scene approaches

The core architecture is consistent with the NVIDIA guidance reviewed: recursive assets and assemblies, explicit ownership, stable public interfaces, separate contributions and preserved reusable packages. NVIDIA's [VFI factory structuring guide](https://docs.omniverse.nvidia.com/vfi/latest/guide/factory-level-structuring.html) explicitly supports equipment aggregated into workcells, production lines and facilities, with aggregates becoming reusable assets. It presents recommendations whose application depends on project constraints. This is evidence for our architectural direction; it does not establish NVIDIA endorsement or universal conformance.

NVIDIA's [Isaac Sim Asset Structure 3.0](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/robot_setup/asset_structure.html) and [asset structure tutorial](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/openusd_tuning_tutorials/tutorial_02_asset_structure.html) describe reusable robot packaging. A complete robot can enter our scene GeoLyr through its published entrypoint. Preserve its internal geometry, materials, transforms and physics configurations under CC-25. Scene TransLyr places the occurrence parent; scene VariLyr selects supported public controls. Its base file and our BASE class have different scopes. Placement and configuration still require acceptance in the composed workcell.

The [DSX SimReady asset workflow](https://docs.omniverse.nvidia.com/dsx/latest/simready-assets.html) and public [Generic CDU interface](https://github.com/NVIDIA-Omniverse/aif-pipeline-samples/blob/main/assets/Generic_CDU/Generic_CDU.usda) show intrinsic properties and connection-point contributions alongside geometry payloads. These support our PropertiesLyr/PortsLyr roles. The actual schemas, units and connection semantics belong in the domain profile; role filenames alone do not provide them.

| Design concern | Contract basis | Assessment and remaining evidence |
|---|---|---|
| Recursive equipment, workcells and facilities | CC-03/04/13/14/25 | Aligned architectural model; demonstrate independent configuration and nested reuse with industrial assets. |
| Incoming robot packages | CC-05/21/25 | Preserve supported package internals; evaluate the interface and composed use in the chosen runtime. |
| Industrial properties and connections | CC-20/22/25 | Appropriate ownership roles; select and validate domain schemas and connection behavior. |
| Animation, solver and live writers | CC-21/23/28 | Explicit policy basis; demonstrate mode transitions and runtime enforcement. |
| Asset and assembly readiness | CC-12/24/25 | Required in the contract; general automated validation and industrial acceptance remain pending. |

### Ownership, authoring and publication

A profile declares three related contracts:

| Contract | Responsibility |
|---|---|
| Composition ownership | Who owns a decision, its public interface, conditional context, permitted overrides and evidence. These obligations apply across representations. |
| Maintained authoring layout | Our recursive roles, TransLyr separation, root and folder conventions, and explicit stack order under CC-01/02/23/26. |
| Target publication and deployment | Required file layout, encodings, schemas, resources, runtime features and measured limits for a particular consumer. Generated outputs retain a traceable relationship to the authoring source. |

Incoming packages retain their published organization under CC-25. Outgoing packages must meet the selected target's requirements: SimReady [NP.002 naming guidance](https://nvidia.github.io/simready-foundation/2026.08.0/capabilities/core/naming_paths/requirements/file-naming-convention.html), [NP.003 directory organization](https://nvidia.github.io/simready-foundation/2026.08.0/capabilities/core/naming_paths/requirements/directory-structure.html) and [NP.005 asset folder layout](https://nvidia.github.io/simready-foundation/2026.08.0/capabilities/core/naming_paths/requirements/asset-folder-structure.html) illustrate packaging obligations. Where selected, [ISA.001](https://nvidia.github.io/simready-foundation/2026.08.0/capabilities/isaac_sim/composition/requirements/composition.html) requires a supported layout and a reference or payload from the entry default prim to its base layer. Our role stack does not automatically satisfy these obligations.

Resolve differences through an explicit publication profile and generated representation under CC-24/25. Record how source owners, interfaces, identities and conditional behavior map to the output. A required upstream rule cannot be silently waived by our authoring convention. Preserve source evidence and evaluate any intended hierarchy, unit or representation change; unsupported targets remain unassessed or rejected.

### Simulation readiness and upstream adoption

For a simulation-facing profile, record the selected [SimReady Foundation](https://github.com/NVIDIA/simready-foundation) profile/version, required and selected optional features, target runtime and source revision alongside our CC requirements. SimReady supplies requirements, capabilities, features and profiles for declared uses; its [2026.08.0 documentation](https://nvidia.github.io/simready-foundation/2026.08.0/) is the baseline for the comparisons here. Keep upstream requirement IDs and results traceable through the CC-12 evidence record. The [validation workflow](https://github.com/NVIDIA/simready-foundation/blob/main/nv_core/sr_specs/docs/guides/validate_workflow.md) provides a source for integration and result reporting.

Pin manifests, validators and runtime dependencies together. If documentation and validator behavior disagree, record the discrepancy and resolve the accepted baseline before declaring conformance. The [Robot-Body guide](https://nvidia.github.io/simready-foundation/2026.08.0/profiles/robot-body.html) itself flags a composition naming discrepancy; a mutable documentation URL alone is insufficient as an execution contract.

Re-evaluate affected requirements after scene overrides, assembly changes or dependency updates. A valid individual robot does not establish valid combined collision, articulation, placement or operational behavior. Keep pass, fail, permitted not-applicable and not-evaluated results distinct. These requirements extend CC-12/24/25; the current example has no SimReady conformance result.

Upstream adoption must specify the supported USD/Kit/consumer versions and evaluation scope. Namespace changes preserve identity and account for dependent paths (CC-27/28); LOD changes declare visual versus physics fidelity and fallback; authored spline animation follows AnimLyr ownership while simulation results and live values remain SIM/RUNTIME (CC-21). Preserve variant context in all cases. The [roadmap](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/ROADMAP.md#upstream-integration-priorities) records candidate mechanisms and the evidence needed before enabling them.

### Current example and conformance gaps

The [2026-10-11 bounded USD inventory](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/evidence/nvidia_alignment_inventory_2026-10-11.json) records Cube, Cone and SceneROOT_Example opened with USD 26.08, LoadNone and saved defaults. All three reported zero composition errors and approximately `metersPerUnit = 0.01`; the two assets use native Cube/Cone geometry. SimReady [FET_001_STANDARD 1.0.1](https://nvidia.github.io/simready-foundation/2026.08.0/features/FET_001_STANDARD.html) includes metre units ([UN.007](https://nvidia.github.io/simready-foundation/2026.08.0/capabilities/core/units/requirements/meters-per-unit-1.html)) and mesh geometry (`VG.MESH.001`). These examples therefore need deliberate conversion before meeting those selected requirements. Their teaching profile remains useful for composition; it is not a simulation acceptance fixture.

A conversion profile must preserve intended physical dimensions and account for dimensional data, including mass, inertia, joint frames and time where applicable. Changing `metersPerUnit` alone changes the interpretation of existing values. Declare source and target metrics, conversion ownership and expected results under CC-21/25; the [SimReady units requirements](https://nvidia.github.io/simready-foundation/2026.08.0/capabilities/core/units/requirements.html) provide the upstream context.

**Ontology rules (0.4.0).** `tools/adopt_ontology_fields.py` brought both maintained examples in line with CC-31, CC-32 and the CC-27 storage on 2026-12-22. Every scene top-level prim is `assembly`; occurrence, adjustment and DisplayPair part parents are `group` in their defining GeoLyr; the Essentials leaves gained their missing `component`. Each published asset root carries `SemanticsLabelsAPI:class` with one term and a project-local `sourceId` with authority, kind and scope. The USD read-back of all 18 scene and asset roots found every placed model reached by model traversal, MotionGraphics prototypes excluded, and all 30 example stages open without composition errors. Prior files are kept in `harness/evidence/before_ontology_fields/`. No example contains ports or connections yet (CC-33), and the generators (`build_example.py`, `build_essentials.py`, `add_scalable_examples.py`) do not author these fields, so a regeneration needs the adoption step again. Kit observation is pending.

The existing example profile excludes physics and general conformance. PhysicsLyr_Starter is an empty authoring slot, and the general inspector and SimReady integration remain planned. The inventory establishes only the recorded composition observations: it is not a variant sweep, renderer check, physics run, persistence test or performance benchmark. Profile adoption must pin a contract revision and explicit rule coverage; the older profile's CC-01–26 label does not cover CC-27/28 automatically.

### Robotics and physical AI acceptance

Under CC-05b/12/21/23/25, a robotics profile must specify and evaluate the following for every supported configuration:

- Placement and attachment frames, permitted scale and coordinate conversions, articulation-root placement, joint frames, limits, drives, mass/inertia and collision behavior.
- Editable control and sensor hierarchies, shared geometry boundaries and the runtime's permitted instancing pattern. Accept the CC-06 placement hierarchy only after confirming the robot's frame and articulation behavior within it.
- Backend isolation and supported combinations. SimReady [RV.011](https://nvidia.github.io/simready-foundation/2026.08.0/capabilities/core/runtime_variants/requirements/runtime-physics-isolation.html) supplies a concrete rule for foreign-runtime physics opinions in a selected configuration.
- Applicable sensor calibration, timing, semantic labels and sensor-facing material properties. Select requirements such as [semantic labels](https://nvidia.github.io/simready-foundation/2026.08.0/features/FET_011_STANDARD.html) and [non-visual materials](https://nvidia.github.io/simready-foundation/2026.08.0/features/FET_007_STANDARD.html) when the use case needs them, with explicit ownership under CC-20/21. Visible appearance alone does not establish sensor response.
- Operating-mode transitions between authored playback, simulation and live state, including writer handoff, reset, stale-input behavior and persistence.

Separate static validation from runtime acceptance. For example, the [Robot-Body profile](https://nvidia.github.io/simready-foundation/2026.08.0/profiles/robot-body.html) describes an initial collider-overlap criterion evaluated through PhysX contacts. A valid USD composition or correctly named physics layer cannot establish that result. Define tolerances, initial state and expected runtime behavior before evaluation.

### Industrial semantics and identity continuity

PropertiesLyr, PortsLyr and ConnectionsLyr declare responsibility; each industrial profile must select the property definitions, units, port representation, connection compatibility and consuming solver/service. The [AIF-Entity profile](https://nvidia.github.io/simready-foundation/2026.08.0/profiles/aif-entity.html) illustrates why versions matter: its 0.1.0 and 0.2.0 connection-point rules use different representations and must not be combined into one assumed contract. Evaluate the final composed equipment and its assembly connections under CC-12.

CC-27/28 acceptance starts with retention of governing ERP/PLM or equivalent IDs at intake, then covers repeated assemblies with distinct occurrence identities, rename/reparent, source revision replacement and invalidation of resolved bindings. Verify that the intended entity and writer destination remain correct after each change. The illustrative occurrence IDs and mock MoGraph input adapter establish no cross-system industrial integration result; the general binding engine and round-trip evidence remain planned.

### Proposed industrial acceptance pilot

Use one pinned robot with gripper, sensor and fixture; place two independently configured occurrences; publish a reusable workcell and repeat it in a production line. Add a small DSX/AIF equipment case to exercise another domain. Pin the applicable profiles, feature versions and target runtimes, and establish governing identities at intake before assembly or integration.

Record asset requirements and composed assembly behavior separately. Include configuration changes, payload coverage, identity/binding continuity, source updates and a generated deployment comparison under CC-24. Define dimensional tolerances, nesting/asset counts, memory budgets, cold/warm load limits and runtime throughput targets in advance. This pilot remains planned; current sample counts do not establish facility-scale performance.

### Research basis and implementation boundary

The [GoodStart layer-order research](https://github.com/jph2/USD_GoodStart/blob/main/WIP_Docs/LAYER_ORDER_REFERENCES_RESEARCH.md) supplied the comparison route, initially sections 8 and 18, then the executive summary and its NVIDIA links on 2026-10-11. It distinguishes the historic layer-order proposal from this contract. Related local GoodStart references previously consulted are `docs/best-practices/layer-stacking-workstreams.md`, `docs/learning-path/07-layer-profiles-project-structure/layer-lanes-write-targets.md` and `docs/learning-path/05-layering-asset-structure/layer-order-research-breakout.md`. This repository owns the adopted CC rules; TutorialBuilder retains the earlier experiments.

The assessment supports retaining the core architecture while developing explicit publication profiles and acceptance evidence. A future Omniverse interface or MCP adapter must use the same independent policy/inspection core. General inspection, repair, target publication and factory-scale deployment tooling remain planned. See [source review and limitations](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md#nvidia-alignment-and-readiness-review--2026-10-11).

## 22. Project storage and source boundaries

### Naming and classification

**CC-26 — Scene and composed-package entrypoint naming.** All maintained authoring scene entrypoint files in this repository use exactly `SceneROOT_<Purpose>.usda`, with a descriptive purpose such as Example, Manual, Scenarios, MaskedSize or MaskedSelection. The prefix and casing are fixed. Each entrypoint directly assembles its scene work layers; naming must not introduce a wrapper root. A self-contained leaf is named directly for the asset, such as `Cube.usda` or `Cone.usda`; distinguish a separate authored configuration with a descriptive suffix such as `Cube_ColorVariants.usda`. Do not add `Asset` or `ROOT` to a simple leaf filename. Reserve `AssetROOT_<Name>.usda` for a composed reusable asset or assembly entrypoint that assembles child assets or independently managed contributions, such as `AssetROOT_DisplayPair.usda` or `AssetROOT_CubeLofted.usda`. Here `ROOT` signals a composition boundary, not the generic fact that a file contains an asset. Apply these conventions to new examples, generators, launchers, profiles and documentation. Internal role layers retain names such as `GeoLyr.usda`. Imported package entrypoints and standalone resource libraries may retain their published names under CC-25. The `/World` prim name is independent of the filename. Retained external templates and historical evidence keep their original names and provenance. A maintained authoring scene is the composed result opened through its SceneROOT entrypoint.

These naming and folder rules govern maintained authoring packages and their distributed authoring starters. A separately generated publication or deployment package may use the selected target's names, encodings and layout under the explicit [CC-24 deployment profile](#deployment-packaging-and-performance). Record its source mapping and acceptance evidence; it does not replace the maintained authoring source or acquire conformance merely through renaming.

**Folder naming under CC-26.** Whenever a maintained package uses one of the class directories below, use its exact name throughout scenes, locally authored assets and assemblies, generators, launchers, profiles, diagrams and distributed starter packages. Layer-class directories use a three-digit prefix, uppercase words separated by underscores, and the singular suffix `_LYR`: `020_BASE_LYR`, `030_SIM_LYR`, `035_RUNTIME_LYR`, `040_DATA_LYR`, `050_OPINION_LYR`. Use `000_SOURCE` when source inputs are retained and `010_ASS_USD` when a package needs a reusable-USD storage lane; neither is mandatory for every leaf or project.

`040_DATA_LYR` is the canonical DATA directory and `050_OPINION_LYR` is the canonical OPINION directory, even when they contain multiple layers. When these directories are used, apply their names recursively inside locally authored asset and assembly packages. Update relative paths and authoring-target metadata together when renaming a directory. Imported packages and immutable historical evidence retain their published/original names under CC-25.

Classify contributions by lifecycle/container and technical role separately. Individual role files retain their established casing, such as `GeoLyr.usda`, `TransLyr.usda`, `VariLyr.usda`, `DataLyr.usda`, `OpinLYR_Scene<SceneName>.usda` and `OpinLYR_<Purpose>.usda`. `OpinLYR_default.usda` is an older generic convention, not the name to use for new scene-owned work. The folder suffix does not rename role files. Numeric prefixes classify storage; composition strength comes from the root's explicit `subLayers` order.

| Class | Storage | Meaning / example roles |
|---|---|---|
| ASSET USD | `010_ASS_USD` | Reusable asset, assembly and material packages; each retains its own internal roles. This is the source-package class, not an extra scene layer. |
| BASE | `020_BASE_LYR` | Authored scene setup: GeoLyr, TransLyr, VariLyr, and needed material, lighting, camera, animation or physics-setup roles. |
| SIM | `030_SIM_LYR` | Published simulation results, such as SimLyr; distinguish results from BASE physics configuration. |
| RUNTIME | `035_RUNTIME_LYR` | Live/runtime contributions and deliberately retained snapshots, under declared writer authority. |
| DATA | `040_DATA_LYR` | Identity and context contributions: DataLyr, IdentityLyr, ContextLyr. |
| OPINION | `050_OPINION_LYR` | Explicit experiments and conflict demonstrations: scene-specific or purpose-scoped Opinion layers and ReviewLyr. |

The diagrams group layer types inside four class boxes while retaining the root–stack–sources layout. Class boxes do not add aggregate layers. Classification does not determine composition strength: GeoLyr remains the weakest scene sublayer; profiles declare the order and overlap of all other contributions. Retained `000_SOURCE` inputs and `_contracts`, `_pipeline_reports`, `_workflows` are supporting storage, not additional composed layer classes. Ownership and variant context remain separate from both class and role.

**CC-24 — Declare the portable package and storage lifecycles.** A project profile identifies the directory that can travel with its dependencies, its scene entrypoints, authored asset/assembly packages, retained source inputs, material resources, scene work layers, project data, published results, runtime snapshots, review exceptions, contracts and evidence. Use relative dependencies inside a portable example. Production resolver or external library dependencies must have an explicit resolution and revision policy.

For external data, declare whether it is a live link, pinned revision, cache or retained snapshot, including authority, freshness, refresh policy and behavior when unavailable. Preserve snapshot provenance and history. Before interface or mapping changes, identify affected consumers and the compatibility/migration policy. These bounded lifecycle requirements adapt the v14 research's links-versus-snapshots and controlled-change guidance.

Folder names and numeric prefixes organize storage; only composition arcs and authored opinions determine USD composition. A reserved directory does not require an empty USD layer. Contracts, reports and workflow definitions stay outside the composed layer stack. Record actual sublayer lists and their strongest-to-weakest order per profile. Keep manual-selection and scenario contributions mutually exclusive where they would control the same selections. Temporary review entrypoints must identify the exception's owner, purpose, affected fields and removal route.

The [project layout](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/PROJECT_STRUCTURE.md) retains the generated GoodStart example's 000_SOURCE, 010_ASS_USD, 020_BASE_LYR, 030_SIM_LYR, 035_RUNTIME_LYR and 040_DATA_LYR storage lanes, adds 050_OPINION_LYR, and generalizes workflow storage. These are this project's adopted conventions; a folder prefix is not a registered USD role or universal stack order.

### Deployment packaging and performance

Under CC-24, a profile may publish a generated representation for a declared consumer while retaining the modular authoring source. Nesting assets and assemblies is normal in this architecture. Performance depends on layer count, dependency resolution, loading boundaries, instancing and configuration diversity, as well as the runtime and storage environment. NVIDIA's [VFI deployment guidance](https://docs.omniverse.nvidia.com/vfi/latest/guide/asset-structure-optimizations-and-tradeoffs.html) supports reducing runtime overhead through packaging that preserves appropriate reuse and instancing.

The deployment profile records:

- **Reproducible inputs:** authoring and dependency revisions, selected configurations, build tool/settings, target consumer and required schemas/features. Store generated outputs separately and declare how they are regenerated or restored.
- **Traceable interfaces:** source-to-output ownership, identity, prim/interface and resource mappings; supported public controls, variant choices and payload/load behavior. Any intentional loss of editability, alternate configurations or other capabilities is declared and accepted for that target.
- **Behavioral acceptance:** compare the supported states before and after packaging, including placement, materials, physics, ports and external bindings where applicable. Declare tolerances and intentional conversions or reductions. Re-evaluate affected CC and upstream readiness requirements on the actual output.
- **Measured performance:** define budgets and record cold/warm open and dependency-resolution time, peak CPU/GPU memory and relevant rendering or simulation throughput. Record hardware, runtime, resolver, cache/network conditions, workload, layer/dependency counts, nesting, configuration diversity and instance/prototype counts. Existing occurrence counts and external benchmark results do not establish our performance.

Flattening or other consolidation needs an explicit preservation policy; removing layer boundaries can also remove authored alternatives or future override behavior. A generated package's readiness and performance results apply to its recorded target and supported states. A general deployment generator and these benchmarks remain planned.

### Imported sources and owned publication

**CC-25 — Preserve imported evidence and publish an owned interface.** Retain external CAD/DCC originals and imported USD as source evidence with provenance and revision. Publish an asset entrypoint or, when adaptation is needed, an owned wrapper that declares the intended public interface, units, up-axis, origin, dependencies and supported controls. A metadata-only `upAxis` change does not convert content; use an explicit, owned transform or a USD-aware geometry conversion and check composed world orientation. New contributions follow ownership rules at every scope; role layers are introduced only for composed packages that need them (CC-00). An imported package may retain its documented internal organization behind the declared boundary; importing it does not require an extra wrapper or certify its internals against our role conventions.

Maintained adaptation layers follow the authoring layout. A derived target package follows its declared CC-24 publication profile, preserves source provenance and carries the source-to-output mappings and acceptance results. Publication does not authorize rewriting retained originals or silently changing the supported interface.

### Recursive package layout

Every composed-asset and scene starter provides the full creation scaffold: `000_SOURCE`, `010_ASS_USD`, `020_BASE_LYR`, `030_SIM_LYR`, `035_RUNTIME_LYR`, `040_DATA_LYR`, `050_OPINION_LYR`, with `_contracts` for its interface. These are available starting folders; source/package lanes are retained only when they serve the project, and unused categories may be removed after the owner tailors the starter (CC-00). Active role layers live inside the appropriate class; GeoLyr is the weakest work sublayer. A composed package using an Opinion workflow uses a scene-scoped `OpinLYR_Scene<SceneName>.usda` or purpose-scoped `OpinLYR_<Purpose>.usda` as its default editable target. The older generic `OpinLYR_default.usda` is not the new scaffold default. Self-contained leaves use no Opinion layer. When referenced into a scene, a package is a protected dependency; edits there affect every consumer, while scene-specific experiments belong to the scene Opinion.

Names describe composition roles, not object taxonomy. A self-contained robot, building component or other leaf uses its direct asset name; a composed reusable robot, building, workcell or city uses `AssetROOT_<Name>.usda` because it assembles child assets or independently managed contributions. A working scene assembling them uses `SceneROOT_<Purpose>.usda`. A building does not require a new BuildingROOT convention. Publishing a working scene as an asset requires an explicit public interface, dependency boundary and review; changing the filename alone does not make it reusable. No extra root-within-root wrapper is implied.

Imported USD is retained in the source/import lane or an explicitly declared external package. An owned adapter can use this recursive layout around its public interface; CC-25 still permits the original internal organization. Do not rewrite third-party robot packaging merely to match our folders. Shared material/resource libraries retain their own declared format and entrypoint.

### Asset-interface checklist

Every asset or assembly published or adopted under CC-25 records the following in its accompanying contract/profile. This checklist adapts the asset-boundary ideas of [Asset Structure 3.0](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/openusd_tuning_tutorials/tutorial_02_asset_structure.html) and the purpose-specific evaluation of [SimReady Foundation](https://github.com/NVIDIA/simready-foundation); it is our requirement, not a claim of upstream conformance.

| Declare | Required information |
|---|---|
| Purpose and readiness | Intended uses, excluded uses and target consumers. For simulation claims, identify the applicable SimReady profile/version and required features, or explicitly record that no upstream profile has yet been selected and readiness remains unassessed. |
| Entry and provenance | Published file/resolver identifier, default prim or explicit reference prim path, source revision, package owner and imported versus locally authored scope. Preserve source/type identity separately from occurrence and physical-instance identity (CC-27). |
| Authoritative identity | For digital-twin profiles, retain governing ERP/PLM or equivalent IDs from intake/first authoring, including authority, kind, verbatim value, scope and provenance. Declare occurrence allocation, physical-instance assignment, cross-system mappings and any provisional local identity. Evaluate uniqueness and continuity before dependent publication or binding activation (CC-27/28). |
| Ontology | Root prim type, kind and the applied API schemas consumers may rely on (CC-31); class labels with their taxonomy and its revision (CC-32); where the source identity is stored (CC-27); public ports, connection rules and any class prims consumers may override (CC-33). |
| Coordinates and placement | Units, up-axis, origin and public placement/attachment frames. Identify the occurrence parent for scene placement and any explicit conversion. Preserve asset-owned intrinsic transforms. |
| Dependencies | Required resources, resolution/revision policy, payload boundaries and which public controls remain available without loading heavy content (CC-24). |
| Public controls | Supported variant sets/selections, defaults, legal combinations, attachment interfaces and permitted overrides. Record which owner and variant branch implement each control; consumers must not duplicate internal implementations. |
| Loading and sharing | Public metadata available unloaded, supported payload load combinations, instanceable sites, required editable descendants, and any consumer-specific restrictions (CC-05a/b). Performance benefits require measured evidence. |
| Publication and deployment | Distinguish the maintained authoring source from each target representation. Declare required naming/layout/encoding and runtime features, source-to-output mappings, supported states and allowed reductions, regeneration policy, behavioral acceptance and performance budgets/results under CC-24. |
| Simulation alternatives, when needed | Supported physics/backend configurations, their dependencies and consumer versions, selection mechanism and unsupported combinations. Backend-specific values stay in the asset's owning configuration; scene VariLyr selects the published interface. No universal variant-set name is prescribed. |
| Writer and lifecycle | Ordinary placement belongs to the rightful TransLyr; physics setup to the owning asset or scene BASE role; authored animation to AnimLyr; published simulation results to SIM; live state to RUNTIME. Declare overlapping writer authority, retained snapshots and branch context under CC-21. |
| Evidence and limitations | Link CC-12 asset and assembly acceptance results to the exact configuration/revision. Record exceptions, missing checks and consumer limitations; describe the impact of interface changes. |

This adds no mandatory folders or layers. Keep the checklist beside the package/profile using existing contract storage; its machine-readable schema remains to be defined. Apply the same boundary recursively when a workcell is published as an asset for a larger scene.

### Imported implementation boundary

Imported content can already contain transforms, materials or variants. Referencing it does not certify that content against this contract, strip those opinions or automatically convert units and axes. Record it as imported content with an explicit inspection boundary and known conflicts. Do not relabel an opaque import as a conforming GeoLyr. Normalization is a separately scoped, USD-aware transformation with retained source evidence and expected behavior. When imports mask an intended wrapper variant, resolve that conflict explicitly rather than assuming a wrapper name changes composition strength.

Procedurally authored examples may place native geometry directly in their owned asset GeoLyr and leave the import slots unused. The local Cube and Cone use this route. Payload publication, conversion, source normalization and generic import validation are not implemented by the example generator.

## 23. Identity and composable bindings


**CC-27 — Separate namespace, source identity and occurrence identity.** IdentityLyr is our contribution for identity records at the rightful owning scope. It can author IDs on existing prims through `over` specs; it need not define geometry or stamp every mesh. A prim path is a composition address. A source ID identifies an external entity; an occurrence ID identifies a particular placement, and a physical-instance ID identifies a particular real object. These can differ even when they initially look similar. A display label is not an identity key. **Publish gate & external passport boundary:** internal PDM/CAD keys (such as internal item or unit numbers) remain in the source system and are stripped or blocked at publish; only declared **outward keys** (such as a resolvable product/type URI, AAS `globalAssetId`, plant location, or BMS device key) ship on published prims. Regulatory passports such as the EU Digital Product Passport (ESPR / `IDTA 02099-1`) remain external authoritative records linked via outward IDs, never embedded as a USD layer.

This separation follows Aaron Luk's [Separation of Concerns for Identifiers in USD, proposal #105](https://github.com/PixarAnimationStudios/OpenUSD-proposals/pull/105) and its [source draft](https://raw.githubusercontent.com/asluk/OpenUSD-proposals/aluk/source-identifiers/proposals/identifier_separation_of_concerns/README.md). The inspected version 0.1 draft separates external identity from USD namespace addresses and considers structured `assetInfo` and applied-schema approaches. We adopt the separation principle as a project rule, without declaring either candidate an accepted OpenUSD standard or implemented dependency.

### Introduce authoritative identity at intake

**A digital twin must establish stable, scoped unique identity as early as possible.** Under this project's CC-27 policy, import existing IDs at the first ingestion step or establish them when an entity is first authored, before publishing it for reuse or activating dependent bindings. Allocate occurrence identity when an occurrence is created. Assign physical-instance identity when a real object is known; a design-only occurrence must not invent a serial number. Retrofitting identity after extensive assembly or integration requires explicit reconciliation and evidence.

The governing system remains authoritative for its identifiers. Use ERP, PLM, CAD/BIM, equipment registries or comparable records according to the identity they actually govern. Preserve the original value, including punctuation, case and leading zeroes; a sanitized prim name is only a namespace representation. The identity profile records authority/system namespace, identifier kind, value, uniqueness scope, revision/configuration context where required, and provenance. Uniqueness applies to the qualified identity in that scope, not to a bare string across all systems.

Apply these lifecycle rules:

- **Reuse existing authority:** retain authoritative source IDs through import, conversion and source updates. New import runs must reconcile the same entities to their established IDs. A converter-generated UUID may serve as a declared local key with a persistent mapping; it must not replace or obscure an available governing-system identifier.
- **Keep related identities explicit:** ERP and PLM may identify the same entity differently or describe different levels such as a material type, BOM occurrence and serialized equipment. Preserve those identifiers and record the governed relationship. Similar text alone does not establish equivalence.
- **Handle missing authority:** if no governing identifier exists, the designated project owner may allocate a durable local identifier under a declared namespace. Record its status, provenance and future reconciliation policy. Preserve its mapping when an external ID becomes available; never fabricate an external ID or silently remap live bindings.
- **Preserve continuity:** rename/reparent and republishing retain identity when the entity is unchanged. Duplication, physical replacement, retirement and revision changes follow separate declared policies. Repeated assemblies qualify child occurrences through stable parent-occurrence identity or an explicit installation mapping, so copied local IDs cannot collide across installations. Never assign one physical serial identity to all references of a reusable type.

### Identity ownership and scope

| Identity / mapping | Authoring owner and level | Guidance |
|---|---|---|
| Source part/type identity and source revision | Asset-owned identity contribution on the public asset root, or the identified component prim | Repeated references may share a source ID. Preserve the external value and authority; store revision separately. |
| Child occurrence within a reusable assembly | Assembly-owned identity contribution on its child occurrence parent | Scope the occurrence to that assembly. Repeating the assembly does not make this ID globally unique. |
| Installed occurrence or physical serial identity | Scene/installation DATA IdentityLyr on the occurrence parent | Allocate or import identity under the declared authority. Do not bake one installation's serial number into a reusable type asset. |
| CAD feature / geometry-element identity | Source-owned component or geometry mapping, only when required | Define remeshing, topology-change and one-to-many mapping behavior. No blanket per-face/vertex ID requirement. |
| External-system connection or telemetry target | Declarative binding configuration, with DATA mappings where useful | Identity locates the entity; the binding defines which property/context may be read or written. |

For this example, `040_DATA_LYR/Data/IdentityLyr.usda` currently authors `cc:occurrenceId` on `/World/Cube01`, `/World/Cube02`, `/World/Cone01` and `/World/Pair01`. These are illustrative project fields, not a standard identifier schema. The IDs happen to resemble their original paths: a rename must not regenerate them from the new path. Both cube occurrences share one asset source ID while retaining distinct occurrence IDs. Since 0.4.0 the asset packages carry provisional project-local source IDs, such as `cc-example-01/Cube`, in the storage below.

**Provisional identifier storage (project choice, 0.4.0).** Until an upstream identifier schema is accepted (proposal #105 considers structured `assetInfo` and applied-schema approaches), this project stores identity as follows:

| Identity | Stored as | Where |
|---|---|---|
| Source identity | `assetInfo` key `string sourceId` with the verbatim value; authority, identifier kind, scope and source revision in the keys `sourceAuthority`, `sourceIdKind`, `sourceIdScope`, `sourceRevision`, or in the package profile under `_contracts` | Asset root (default prim), authored by the asset owner |
| Occurrence identity | `custom string cc:occurrenceId` | Occurrence parent, in the owning scope's identity contribution: scene `040_DATA_LYR` IdentityLyr, or the assembly's own for child occurrences |
| Physical-instance identity | `custom string cc:physicalInstanceId`, only once the real object is known | Occurrence parent, in the installation's IdentityLyr |

These are project field names, not a standard. `assetInfo` is metadata, so some property panels do not show it; read it by script. A later move to an accepted upstream schema preserves the values and records the mapping. The publish gate above still decides which source keys may ship.

An identity profile must define system/authority, identifier kind, verbatim value, scope, optional revision and provenance; uniqueness is checked within the declared scope. Preserve identity through rename/reparent when it is still the same entity. Define duplication, replacement and versioning separately: a new placement needs a new occurrence identity, while a renamed placement retains its identity. Namespace edits must also update affected identity specs and binding targets; external IDs alone do not make USD retarget opinions automatically. Missing or ambiguous matches become findings, not invented IDs or guessed targets. Do not identify a physical instance solely by a shared type ID.

### Composable bindings depend on stable identity

**CC-28 — Composable bindings declare integration and controlled authoring.** The Microsoft/NVIDIA [Composable Bindings: Simplified System Integration whitepaper](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/bade/documents/products-and-services/en-us/industry/Composable-Bindings-Simplified-System-Integration-Whitepaper.pdf), v1.0, November 2025, with contributors Christoph Berlin and Aaron Luk, describes adaptable integration and an object-identified telemetry-to-OpenUSD example. It identifies declarative binding configuration as further work. The execution artifacts and write rules here are project requirements informed by that pattern and the [v17 research and demonstrators](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md#composable-binding-write-patterns-and-p-101-evidence).

Here, a composable binding is a versioned, declarative mapping connecting source data to target data under specified conditions, transformations and conflict rules. It can serve ERP, AAS, PLM, OPC UA or other systems. It is distinct from a USD material binding and from a composition arc. An external binding engine resolves and executes it; merely composing a layer does not subscribe to telemetry or run integration logic.

**Resolve bindings through the governed identities established under CC-27.** Before activation, verify that each target is unambiguous at the required type, occurrence or physical-instance level. Resolve the current USD path from that identity and retain the mapping's revision. A rename or assembly change requires resolution/update of dependent targets while preserving the entity's identity. Missing required identity, unintended collisions or conflicting identity records block the affected binding until reconciled. This is how early identity supports integration that survives structural change.

Each binding must declare source authority and identifier scope; target owner, prim/property and layer role; time and variant context; units/types and conversions; update mode; allowed writers and conflict policy; missing/duplicate-target behavior; persistence and recovery. Resolve IDs to paths for a declared stage/profile revision. Record the resolved mapping and invalidate it when relevant composition or identity changes. A shared source ID may resolve to several occurrences; require explicit fan-out or occurrence selection.

Keep the binding declarations and execution records beside the USD package. The **BindingSpec** declares intent. The **BindingPlan** records resolved operations and dependencies. The **BindingChangeSet** describes proposed changes. A **provenance receipt** records execution inputs, plan identity and outcomes. A profile may use directories such as `_contracts/bindings`, `_workflows` and `_pipeline_reports`. The binding engine reads these artifacts outside USD composition. AI may propose mappings. Deterministic inspection, execution and decision checkpoints govern application under CC-18/19.

#### Binding outputs and promotion

Use the existing layer roles at the rightful owning scope. Route stable identity and context to DATA, published solver results to SIM, live state and operational snapshots to the declared RUNTIME destination, and approved ordinary authoring to its BASE or asset role. For example, the installation owns a pump serial number in `IdentityLyr` and commissioning state in `ContextLyr`. Conditional values stay in their owning variant branch. Multiple writers of the same property require the profile's CC-23 mode and strength policy.

- **P0 · Live state.** Write telemetry and derived display state to the profile's transient mechanism, such as Fabric/USDRT in a supported Kit profile or an anonymous USD session sublayer. Durable output requires a separate, explicit snapshot operation with an observation time and provenance receipt. Keep telemetry history in its declared external store.
- **P1 · Durable overlays.** Persist approved fields through sparse `over` specs in the generated layer for the declared role. Validate the target against the declared composition and load state independently of the overlay. Check the resolved identity, prim, permitted fields and authoring context before writing. Creating prim definitions, classes or composition arcs requires a separately declared authoring operation. Generated overlay `customLayerData` records the owner, binding ID and BindingPlan content hash. Prim data uses the profile's chosen metadata or schema.
- **P2 · Review and promotion.** Compose proposed generated opinions in a declared review configuration. Exclude them from production until approval. Verify the candidate's composed result and promote the exact approved output revision with its ChangeSet, plan hash and receipt. Quarantine by excluding the invalid contribution from the affected active composition. Rollback restores both the previous authored output revision and its active composition. Approval state is controlled through layer inclusion. Product and scene variants retain their normal role under CC-08/09. Reverse writes require a separate direction and authority contract with its own recovery policy.
- **P3 · Payload and load profiles.** Apply CC-05a. Declare which identity and interface data must resolve before payload load, which targets require loaded content, and which load rules the profile uses to evaluate them.

The profile selects the concrete schema, filenames, runtime mechanism and review entrypoint. CC-27 governs outward identity and external passport references.

#### P-101 acceptance example

Resolve P-101 by the source system and its device ID. Check that the physical placement receives `aif:runtime:flow` and that the pump body and P&ID symbol both receive the trip colour while representing one installed pump. At 180.52 s the recorded flow is approximately 328.8 L/min. A valid numeric selector for P-102 must fail acceptance: it reproduced the alarm transitions but yielded 0 L/min at the P-101 trip. Compare the selected source, target role, value, unit and observation time before promotion. The research replay verified a candidate repair in isolation. Approval and promotion were pending in the recorded receipt. See the [P-101 evidence and scope](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md#composable-binding-write-patterns-and-p-101-evidence).

**Planned evaluation:** preserve authoritative ERP/PLM IDs verbatim across initial and repeated intake; reconcile a provisional local ID without losing existing mappings; rename/reparent an occurrence without losing identity; duplicate an asset with shared source ID and distinct occurrence IDs; repeat a nested assembly without accidental identity collisions; distinguish a physical replacement from a rename; reject unresolved/ambiguous bindings; preview and apply a bounded binding change to the correct layer/variant; preserve unrelated opinions; evaluate units, time, competing writers, reopen and rollback. A provisional identifier storage is selected under CC-27; an accepted upstream identifier schema, the binding engine and cross-system round trips remain unimplemented. See the [source review](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md#identity-and-composable-bindings-review).

## 24. Pipeline-generated startpoints and target authoring

The GoodStart toolset separates three responsibilities:

1. **Source pipeline:** ingest or generate from CAD, DCC, BIM, PLM/ERP and other source systems; preserve source evidence; create deterministic, versioned USD startpoints and reports.
2. **Composition Contract:** define the public asset interfaces, layer/arc ownership, identity continuity, target profile, and acceptance conditions for composing those outputs.
3. **Target application:** Omniverse/Kit or another declared USD consumer composes the same USD startpoints and authors purpose-specific work in separately owned USD layers.

The [OpenUSD_GoodStart_Pipeline_nodes_Priv](https://github.com/jph2/OpenUSD_GoodStart_CompositionContract/blob/main/harness/SOURCES.md#pipeline-generated-startpoints-and-brep-evidence) project is the current optional pipeline implementation candidate. Its visible graph/runtime and its own lifecycle remain owned by that repository. This contract defines the handoff and required evidence; it does not import the node implementation, require ComfyUI, or treat node execution as proof of valid USD composition. A project may use another pipeline that satisfies the same declared handoff.

**CC-29 — Preserve the pipeline/startpoint boundary and downstream contributions.** A project profile that uses generated USD startpoints must declare their owning pipeline or process, source and output revisions, identifier authority/mappings, representation and dependency closure, units/up-axis, target profile, output layer/package roles, and update policy. Keep original source evidence immutable. Keep pipeline-owned generated startpoints separate from Omniverse- or other application-authored contributions. A regeneration may replace only the explicitly owned generated outputs after comparing revisions and reporting changed, missing, conflicting or unresolved mappings; it must not overwrite downstream authored layers or silently mutate retained source files. Reconcile source updates by governing identity (CC-27), not by filenames or USD paths alone.

The composition profile declares how each startpoint enters the stage and the exact layer strength/ownership policy. Use sublayers for ordered peer contributions to a layer stack. Bring reusable asset/assembly entrypoints into owned geometry/assembly reference sites through Reference or Payload arcs; do not encode every imported asset as an arbitrary sublayer. A generated root may assemble its declared layers, but remains thin and must not contain routine asset/scene opinions. Omniverse-authored deltas remain in their owned roles, and their precedence over generated inputs is explicit and checked for conflicts. There is no universal rule that every application-authored layer must be stronger than every pipeline output.

Source-pipeline conversion, USD composition, and target-application acceptance are separate stages. A correct pipeline graph does not by itself establish a valid layer stack, resolved dependencies, stable identities, correct composed result or runtime behavior. Reopen and inspect the persisted generated USD, then evaluate the composed result against the target profile. A renderer delegate or DCC may support only part of the stage's schemas, materials, arcs or application metadata; record those limits and validate each target separately. Alternate consumers can use the same source package with a different, explicitly declared overlay/profile without changing source ownership.

### BRep and analytic geometry as a pipeline capability

NVIDIA's [USD BRep project](https://github.com/NVIDIA-Omniverse/usd-brep) provides an optional NURBS-based boundary-representation geometry path and USD interchange through the `omniSolid` BrepArray schema plugin. This is a plugin-defined schema/runtime dependency, not a built-in universal OpenUSD geometry schema; consumers need the compatible plugin to read or operate on those prims. A tessellated `UsdGeomMesh` delivery is a distinct derived representation with its own tolerances, identity mapping and validation.

The pipeline repository's bounded research proposes starting with a focused **BRep Tessellate** operation, then considering separate **BRep Primitive** and **BRep Boolean** operations after acceptance evidence. The composition contract treats these as source-pipeline capabilities, not layer roles or composition arcs. Retain the authoritative source/solid representation as required by the project, publish mesh or other target-specific forms as derived outputs, and record schema/kernel versions, parameters, units, provenance and independent geometry/consumer validation. Do not assume that a BRep/USD round trip is supported by every DCC or renderer, or that a geometry-generation node changes scene ownership rules.

**Planned evaluation:** regenerate a known source into a disposable target, confirm source hashes and Omniverse layers remain unchanged, compare stable identity/mappings and generated stack, reopen all published entrypoints, then verify intended Omniverse overlays and conflict reports. For BRep, additionally test the pinned schema plugin/runtime, solid-to-mesh output at declared tolerances, exact units/material/prim mappings, and a consumer without the plugin. Current pipeline research and WP-E108 remain proposals with runtime/acceptance deferred; no cross-repository implementation or BRep acceptance is claimed.

## 25. Behaviour and control-loop binding seam

**CC-30 — Separate behaviour models, parameter sets, ports and runtime outputs.** Executable behaviour models (such as FMI/FMU co-simulation models referenced via `IDTA 02005`, vendor firmware models, or Stage 5 control-loop interfaces) are bound declaratively by ownership scope rather than baked into geometry prims:
- **Type-level behaviour model** (one `.fmu` or firmware model per product type) stays at the type/asset boundary, never carrying installation-specific serial parameters.
- **Instance-level parameter sets and I/O maps** (such as `.ssv` per serial number or ECAD/PLC I/O address bindings) belong at the occurrence/installation boundary (`DATA` / `IdentityLyr`-resolved bindings under `CC-27`/`CC-28`).
- **System-level wiring and fieldbus coupling** (such as `.ssd` / SSP topology, `OPC UA`/`MQTT`, `Profinet`/`EtherCAT`, or OEM robot controller links) belong at the assembly/scene boundary.
- **Ports and runtime outputs:** behaviour-model ports map explicitly to declared connection points (`PortsLyr` / `ConnectionsLyr`), and solver/controller outputs write only to declared `SimLyr` or `RuntimeLyr` targets under `CC-23` writer precedence. Concrete USD attribute schemas (such as `UsdFMU`, `sim:*`, or `GenICam`) belong in pinned domain profiles rather than being hardcoded into this contract.

## 26. Asset ontology: kind, class, identity and relations

We read the contract as an ontology: agreed names, owners and relations, written into the asset, so that people, validators and agents read an asset the same way. It answers six questions. The table routes each question to its rules; the sixth is validation.

| Question | Where it lives in OpenUSD | Rules |
|---|---|---|
| What a thing is | Prim type, kind and the model hierarchy; declared applied API schemas | CC-31, CC-04 |
| What class it is | Semantic labels (`UsdSemanticsLabelsAPI`) | CC-32 |
| Which record it is | Source ID on the asset; occurrence and physical-instance IDs in DATA | CC-27/28 |
| Who owns which part | Owner, role and layer | CC-01/02, CC-13, CC-16, CC-20, CC-23 |
| How parts relate | Composition arcs, ports and connections, class arcs, relationships | CC-02, CC-05, CC-29, CC-33 |
| What must hold | Validators and acceptance evidence | CC-12, §21 |

Keep the answers apart: a kind is not a class, a class label is not an identity key, and a prim path is none of them (CC-27).

**CC-31 — Kind and a contiguous model hierarchy.** Map our composition roles to USD kinds:

| Our role | Kind | Authored by |
|---|---|---|
| Self-contained leaf root, the default prim of `Cube.usda` | `component` | Leaf owner, on the default prim |
| Composed asset or assembly root that holds other models, such as the default prim of `AssetROOT_DisplayPair.usda` | `assembly` | Package owner, on the default prim |
| Interface wrapper that brings one leaf onto its own prim through a payload or reference, such as `AssetROOT_CubeLofted.usda` | `component`, the leaf's kind, authored above the payload | Package owner, on the default prim |
| Top-level scene prim (`/World` or a scene-named prim) | `assembly`, or `group` for a working scene that is never published as an asset | Scene, with its hierarchy: GeoLyr, or the root template where it defines that prim (CC-01 exception) |
| Every grouping, occurrence and adjustment parent between a model and the top-level prim, such as `Cube01`, `Adjustment` or `CubePart` | `group` | The GeoLyr of the scope that defines the parent |
| A part inside a component that consumers address | `subcomponent`, only when needed | Leaf owner |

A prim belongs to the model hierarchy only when every ancestor up to the top-level prim is a group-kind model (`group` or `assembly`). A component below a parent without kind is skipped by model traversal, so every parent that leads to a referenced model carries `group` or `assembly`. A referenced asset's kind arrives through its reference; the consumer does not repeat or override it. With a payload, author the kind on the interface above the payload (CC-05) so the model hierarchy stays readable while the payload is unloaded. A component contains no further models; a leaf that comes to hold other published assets becomes a composed asset with kind `assembly`. Prims outside the model hierarchy, such as `/Environment`, `/Render` and the Kit viewport cameras, are unaffected. Prototypes beneath a `PointInstancer` are not occurrences: the instancer and its prototype scope stay without kind, so model traversal does not count the prototypes as placed things (CC-05d).

What a thing is also includes its root prim type and the applied API schemas a consumer may rely on; CC-04 declares them. Other applied schemas remain implementation detail. Kind says where a prim sits in the model hierarchy, not what class it belongs to; that is CC-32.

**CC-32 — Classification by semantic labels.** What class a thing is belongs to the owner of its type. Author it on the asset root with `UsdSemanticsLabelsAPI`, a multiple-apply schema with one instance per taxonomy: `SemanticsLabelsAPI:<taxonomy>` with the attribute `token[] semantics:labels:<taxonomy>`. In a composed package the labels belong to the PropertiesLyr role (CC-20); while that role holds nothing else, it may stay in the package's interface layer, above a payload where one is used (CC-00, CC-05). A leaf keeps them inline. The profile declares each taxonomy it uses, its vocabulary source and revision. This project's teaching taxonomy is `class` with lowercase terms, for example `cube`. Where a selected target profile, such as SimReady semantic labels, prescribes a taxonomy and values, follow it in an additional schema instance or in the published target representation (CC-24).

Label a descendant only where its class differs from its ancestors'; consumers that need a part's class read the labels of its ancestors. An occurrence-specific label is a scene decision in the scene's DATA contribution, declared in the profile, and must not contradict the type's label. On an instanceable site, labels inside the shared content apply to every instance; a per-occurrence label goes on the instance prim itself (CC-05b). A label is not an identity key (CC-27), a kind (CC-31) or a display name. Never derive a label from colour, filename or geometry (CC-18).

**CC-33 — Relations: arcs, ports, class arcs and relationships.**

- **Composition arcs** follow CC-02, CC-05 and CC-29: sublayers for peer contributions to a layer stack, references and payloads to published entrypoints.
- **Ports** are asset-owned, named attachment or connection points on the public interface, in the PortsLyr role of a composed package or inline in a leaf. Each port has a stable path under the asset root and a declared frame and type; its ordinary placement follows TransLyr (CC-20).
- **Connections** belong to the composing scope, in the ConnectionsLyr role of the assembly or scene. A connection links public ports of two occurrences and never targets a private path. Physics constraints belong to PhysicsLyr. The port and connection schema comes from the pinned domain profile (§21); until one is pinned, a project placeholder is labelled as such and is not a standard.
- **Class arcs.** An `inherits` arc lets opinions on its `class` prim reach every prim that inherits from it, including occurrences brought in by reference. The scope that authors the arc owns the class. An asset that lets consumers broadcast to all its occurrences declares that class path in its public interface (CC-04). A consumer's opinion on such a class is a broadcast override: author it at the consumer's rightful scope, declare the affected occurrences and the removal route, and review it like a change of variant contents (CC-09), because it reaches every inheriting occurrence in that stage. Do not use a class arc to edit private asset content. `specializes` follows CC-15 for materials and the same ownership rule elsewhere.
- **Relationships** have the owner of the prim and role that author them, like attributes. Their targets use public interface paths. A namespace edit updates affected targets (CC-27). Material bindings follow CC-10 and CC-14.

Check that connections and relationship targets resolve to public paths in every supported configuration, and that the occurrences a class override reaches match its declared list.
