---
name: openusd-composition-contract
description: Apply the OpenUSD GoodStart Composition Contract when designing, reviewing, authoring or repairing layered USD assets, nested assemblies, digital twins and robotics scenes. Use for layer ownership, variants, transforms, material defaults and fallbacks, sensor classes, physics materials, sensor prims, asset-structure cleanup, shared resources, delivery packaging, reusable interfaces, kind and model hierarchy, semantic labels, ports and class arcs, stable identity, composable bindings and target readiness. Generic Kit UI work does not require this skill.
metadata:
  version: "0.4.1"
  source: "https://github.com/jph2/OpenUSD_GoodStart_CompositionContract"
---

# OpenUSD composition contract

Goal: every opinion in a USD package has one rightful owner, and the composed result
still does what the user declared it is for. How you get there is up to you.

The [contract](references/CompositionContract.md) owns the rules. This skill adds what
the rules do not tell you: where to look, what went wrong before and when to stop. The
contract is an independent draft for NVIDIA Omniverse/Kit, not an AOUSD or NVIDIA standard.

## What good looks like

- You can name the owner, layer and CC rule for each opinion you add, move or remove.
- A variant still changes everything it is meant to change. No local opinion masks it.
- A leaf is one simple file. Layers, folders and wrappers exist only where they have a job.
- Consumers use the public interface. A change for one scene does not reach other scenes.
- Existing IDs, public prim paths, imported originals and other people's edits survive.
- The report separates what you observed from what is planned or not checked.

## Where the rules are

Read the sections for your task, with their exceptions, before you decide. The bundled
copy is a snapshot, identified in [source.json](references/source.json). If the source
repository is available, its `CompositionContract.md` wins. If the project pins another
revision, use that one and say so.

| Task | Contract sections and rules |
|---|---|
| Simple leaves, previews, grouping, shared resources, USDZ | CC-00 and CC-00a–d |
| Root, authoring target, layer separation | §§2–3, CC-01/02; §20, CC-23 |
| Asset interfaces, payloads, native or point instancing | §4, CC-03–05d |
| Placement, selection, scenarios and promotion | §§5–6, CC-06–09 with CC-08a |
| Materials, sensor class, physics materials, nested ownership | §7, CC-10/10a–c; §§11–13, CC-13–16 |
| Presenter, persistence and acceptance | §§8–10, CC-11/12 |
| Opinion inspection and repair | §§14–16, CC-17–19 |
| Rig, animation, physics, sensor prims, data, runtime writers | §§17–20, CC-20/20a–23 |
| Capability groups mapped to roles | §17, CC-20 |
| NVIDIA/SimReady comparison, industrial acceptance | §21; CC-12/24/25 |
| Naming, portable packages, imported sources, deployment | §22, CC-24–26 |
| Source IDs, publish gate, product passports, bindings | §23, CC-27/28 |
| Pipeline-produced startpoints, regeneration | §24, CC-29 |
| Behaviour models and control loops | §25, CC-30 |
| Kind, class labels, ports, class arcs, relationships | §26, CC-31–33 |

## Choices you would not guess

These are decisions of this project. General USD knowledge suggests something else.

- Leaves keep materials, variants and any needed pivot correction inline. They get no
  role-layer stack (CC-00). A new composed package starts from the full scaffold and is
  then trimmed.
- GeoLyr is the weakest work layer. Ordinary placement goes to TransLyr, but a value that
  depends on a variant stays in its branch (CC-02, CC-21).
- Saved scene selections stay in the Opinion layer. They need no promotion (CC-08).
- New local materials are OpenPBR in MaterialX plus a matching `UsdPreviewSurface` on the
  same Material (CC-10a). Imported and template materials stay as delivered.
- PhysX, Newton and MuJoCo extras each get a variant set, `Disabled` by default, with one
  payload. At most one is active. Loading all of them as sublayers is wrong (CC-10c).
- RTX settings, viewport cameras and Kit metadata in the examples are intentional. Do not
  remove them to make a file "portable".
- The up-axis belongs to the profile. The teaching examples are Y-up; SimReady guidance
  and some of its profiles ask for Z-up.

## Available tools

The tools are in the source repository. The two checks only read. Their exit code 0 is a
pass, 1 means findings and 2 means that the check did not run.

- `python tools/contract_check.py <package> --json <report>` checks default prim, units,
  up-axis, kind, role and entrypoint names, class labels, source IDs and both material
  routes. Checks for sensors and physics run only when the profile switches them on
  (`harness/TOOLING_REQUIREMENTS.md` lists the keys). It sees only the saved variant
  selections. It does not check ports, transform ownership or Kit behaviour, and it passes
  a scene where a local opinion masks a variant; switch the variants yourself. Repair
  missing files (CCK-01) first; they hide other findings. `reject` needs the owner, `fix`
  is only a proposal, `advice` never fails.
- `python tools/asset_definition.py <definition> [--published <asset.usda>]` checks what
  an asset should be and compares it with the finished file. Field meanings are in
  `profiles/README.md`. IDs, class terms and owners come from the asset owner.
- `python tools/adopt_ontology_fields.py` adds kind, class and source ID fields to the
  examples, and `python tools/adopt_openpbr_materials.py` adds the OpenPBR route. Both are
  a dry run without `--apply`. The example generators write neither, so both are lost when
  an example is generated again.
- There is no general validator, cleanup, opinion-routing, binding or packaging tool.
  Those are roadmap items. For a repair, write a small script with the USD API: dry run
  first, originals recoverable.

## Lessons learned

**Opinions that mask others**

- When Kit creates a reference, it can write identity `xformOp:*`, `xformOpOrder`, a stack
  reset and `visibility = "invisible"`. They look harmless and block the variant's values.
  Remove the accidental opinions; setting them to neutral values changes nothing.
- Do not replace the `Xform` reference site with a `Scope` to avoid this. Version
  0.2.12 of the contract advised it and was corrected: a `Scope` cannot be transformed. The
  authored values were the problem, not the type.
- Moving such an opinion to TransLyr, or reordering sublayers, does not help when the
  variant writes the same property on the same prim. A local opinion still wins. Use a
  separate parent prim if both values are needed.
- Clearing a variant selection and authoring an empty one are different. The empty one
  blocks weaker selections.

**Moves and cleanup**

- Text replacement on paths missed arcs that stood next to metadata containing `@`. Use
  the Sdf API and read the dependencies back.
- `OmniPBR.mdl` is a search path. A migration changed it to `./OmniPBR.mdl` and the ground
  turned red. Leave search paths without an anchor alone.
- A relative path starts at the layer that contains it. After a rename or move, also
  update incoming arcs, `cc:opinionLayer`, the `omni_layer` authoring and lock entries,
  and the profile.
- Inactive variants and unloaded payloads are still in use. Look inside them before you
  call a file unused.
- Equal file hashes do not make two resources one. Colour space, usage, owner and revision
  policy must match too.
- Flattening removes the problem together with the ownership. It is not a cleanup.
- Changing `upAxis` rotates nothing. Convert the content and check the world bounds.

**Ownership**

- Colour, filename, prim depth and property name are hints. They do not prove an owner.
- What you see in a scene may live in a shared source. An edit there changes every consumer.
- A locked layer in Kit is a guardrail, not access control. Check the active edit target.
- Do not lock the root layer. Kit stores camera and layer settings there when it saves.

**Results that look right**

- Each of these proves less than it seems: a terminal exists (not a visual match), an
  attribute exists (not a valid value), a sensor prim composes (not a running scan), a
  file opens (not Kit acceptance).
- USD accepts any word and any type as a sensor class. Do not write these from memory:
  look at NVIDIA's [example and table](https://nvidia.github.io/simready-foundation/latest/rules_and_reqs/nonvisual_sensors/nonvisual_materials/capability-nonvisual_materials.html)
  or say that you could not. `base` and `coating` are `token`, `attributes` is `token[]`.
  Plain `usd-core` does not know the sensor prim types.
- Composed USD, Fabric and the viewport can show different values. Name the one you read.
- In the P-101 example, a binding with the wrong selector still produced the right alarms.
  Only the flow value exposed it. Check the value, unit and time, not just the reaction.

## Stop and ask

- Two owners are plausible, or two writers claim the same property.
- The repair would edit a shared source, an imported original or a public prim path, and
  the user did not ask for that.
- An ID, engineering value or approval is missing. Do not invent it. A class term that
  follows from the request may be written, if you report it as unconfirmed.
- A file changed since you read it, or there may be unsaved edits in Kit.
- You were asked to inspect. A finding is not permission to repair.

Continue with the parts that do not depend on the answer.

## Evidence

Report the contract and profile revision, what you changed with its CC rule, what you
checked and how, what you did not check, and the open ownership questions. Name inactive
variants, unloaded payloads and unreachable files that you did not inspect. Call a target
ready only with a named profile, its version and its result. Run tests, Kit or benchmarks
when the user asks; until then those results are pending.
