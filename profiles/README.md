# Profiles and asset definitions

A profile says how one project composes a scene. An
[asset definition](#asset-definition) says what one asset is.

## GoodStart layered assembly profile

[Open the YAML](goodstart-layered-assembly.yaml) to see how one project could
assign responsibility for a repeated asset. [CompositionContract.md](../CompositionContract.md)
owns the rules. This draft expresses a subset for a static Omniverse scene.
The historical comparison label identifies the research row. The YAML follows
contract 0.4.0 and has its own revision, 0.2.0. The
[decision record](../DISCUSSION.md#decision-record) lists what changed since
contract 0.3.1, rule by rule.

### Read the profile

Imagine three placements of one robot. Keep the shared geometry and finish
alternatives in its asset. Put the three reference sites in GeoLyr. Put each
ordinary placement in TransLyr and its governed occurrence ID in IdentityLyr.
Moving one robot changes only its placement. A source revision can update all
three through the asset interface. The next comparison must show both effects.

For an input-generated finish selection use VariLyr under CC-05c. For a manual
choice on an independently controlled field use the saved Opinion layer under
CC-08. If those writers claim the same selection, stop and resolve ownership.
A local selection that masks a scenario is a failed check even when the image
looks right. A separately managed ConfigLyr requires its own declared order.

### Draft data conventions

| Field | Interpretation |
|---|---|
| format | Revision of this experimental data layout. No loader or agreed schema is implied. |
| id, revision, kind, status | Identify the example and its maturity independently of the source version. |
| comparison_label | Historical research label for display. Never use as a version selector. |
| source | Evidence for the example. The contract digest uses UTF-8 without BOM and LF endings. |
| scope | Intended unit, consumer and operating mode. Exclusions prevent broader readiness claims. |
| composition | Proposed roles, authority, files and policies for this use. The ordered list covers scene sublayers only. The root and session stay separate. |
| identity, regeneration | How to reconcile placements and preserve independently owned work. |
| evaluation | Project inputs still needed and proposed observations. Rule IDs trace checks to the prose. Pending checks carry no acceptance credit. |

Treat YAML as data only. Do not execute commands, import plug-ins or grant
writes from profile content. A missing or null decision remains unresolved.
Before application, bind placeholders, authoring targets, owners, allowed prim
paths and fields, dependencies, update intervals and recovery to a reviewed
project revision. State public ports and overridable class prims as none when an
asset has none. Keep both the source scene inventory and measured results
separate. Record the selected profile ID and revision with those results.

The comparison paper holds a dated copy for reading beside other approaches.
Update this file first, increment its revision for policy changes and refresh
the paper copy deliberately. A new contract revision needs review before
retargeting the profile.

## Asset definition

One small JSON file per asset says what a reusable asset must be: source, kind,
class, interface, goal and one owner per capability. A program compares it with the
finished USD file. Read the definition as data only.

- [Schema](asset-definition.schema.json), draft 0.2 under Contract 0.4.0. Next to
  each field, `x-next` is the help shown when the field is wrong.
- Examples: [shelf bracket](asset-definitions/ShelfBracket.json),
  [storage box](asset-definitions/StorageBox.json) and
  [desk lamp](asset-definitions/DeskLamp.json). The three things are invented. Their
  status is `trial`, so their values are not approved.

| Field | Meaning | What the check does with it |
|---|---|---|
| `$schema` | Optional path of the schema | Nothing. An editor uses it to help |
| `format` | Revision of this data layout | Selects the schema |
| `status` | `trial` or `approved` | A trial definition is refused for a published file |
| `asset` | Our name | Compared with the file name: `<asset>.usd*` or `AssetROOT_<asset>.usd*` (CC-26) |
| `source`: `id`, `authority`, `id_kind`, `scope`, optional `revision` | The record behind the asset | Compared with `assetInfo` on the asset root (CC-27) |
| `kind` | `component` or `assembly` | Compared with the kind of the asset root (CC-31) |
| `class` | Lowercase terms | Compared with the class labels of the asset root (CC-32) |
| `interface`: `meters_per_unit`, `up_axis` | Unit and up-axis of the file | Must be written in the USD file and equal |
| `interface`: optional `size` | Overall size [x, y, z] in metres | Compared with the bounding box |
| `interface`: optional `origin` | Place of the origin in that box | Compared with the bounding box |
| `interface`: optional `parts` | Our prim path for each supplier name | Each part must be there, active and defined |
| `goal`: `fit_for` with `profile` and `version` | Profiles the asset is made for | Known profiles are checked by ID and version. Others are reported as not checked; a similar name gives the question "did you mean" |
| `goal`: `not_fit_for` | Uses the asset is not made for | Must not contradict `fit_for` |
| `capabilities` | One owner per CC-20 role | Each role layer in the USD file needs an owner |

**Size and origin.** `size` follows the axes of the file. `origin` is `"bottom centre"`
(at the bottom along the up-axis), `"centre"` or a point [x, y, z] in metres, measured
from the corner of the box with the lowest x, y and z. The check measures the visible
geometry from its points, as a consumer gets it by reference. So a move of the asset
root counts. It uses the default time value and not the first animation sample. Proxy
geometry counts only when there is no other geometry. The tolerance is 1 % of each side
and at least 0.1 mm, so parts thinner than 0.1 mm are not compared well. Size and origin
reveal a wrong unit, a file used without conversion and a moved asset. Without them the
check reports that they are not checked.

**Goal.** A goal names a profile and its version. The only profile in this repository,
`goodstart.layered-assembly`, describes a scene. As a goal it means that the asset is
made to be placed in such a scene. That profile leaves out simulation. The examples
therefore name simulation in `not_fit_for` and have no physics role. A goal is a target
and no evidence that the asset meets it.

A source ID needs a declared authority. `project-local` is valid when it is stated.
Once the asset is published, the USD file is authoritative and the definition is an
input. The [checker](../tools/asset_definition.py) reads both and changes neither:

```text
python tools/asset_definition.py profiles/asset-definitions/*.json
python tools/asset_definition.py <definition.json> --published <asset.usda>
```

Missing files come first, because everything else can follow from them. Each finding
names the field and the next step. Exit code 0 means pass, 1 means findings and 2 means
that a file could not be read, holds one key twice or needs a missing package.

A file on a server, with an address such as `omniverse://` or `https://`, gives advice
when it cannot be opened from here. The result line then says that some files were not
checked. If it is a USD file, size, origin and values that are absent here are not
compared. Run the check again where the server can be reached.

### What is not checked

A pass says only that the fields above agree. These lists name the gaps that are known
today; there can be more. The definition has no fields for:

- materials, colours and textures. A missing texture file is reported
- variants. Only the variant selection saved in the USD file is looked at
- connection points and ports, because CC-33 has no pinned port schema
- mass, collision and other physics
- level of detail, polygon count and animation
- controls that a consumer may use, for example public attributes and variant sets
- the files and assets that the asset depends on. Only missing files are reported

The check also does not see:

- whether the asset meets its goal, and whether a part has the right shape or any geometry
- the name and the type of the root prim. A root prim `Pump` in `StorageBox.usda` passes
- applied API schemas, except the class labels, and class prims
- parts, revisions and other values that exist only in the USD file
- whether an owner in the definition has a layer or a section in the file
- role layers of child assets and parts. Layers of the asset itself are seen, also
  behind a payload or reference on its root
- role layers whose file name does not begin with the role, for example `Box_GeoLyr.usda`
- missing `.mdl` modules and `<UDIM>` tiles, because the renderer finds them itself
- missing files outside the asset root, for example in a preview environment (CC-00a)
- the exact size of a rotated cylinder, sphere or other basic shape. Its box is
  measured, which can be larger. Meshes are measured by their points
- the size of volumes, and of geometry that has only animation samples and no default value

An imported package (CC-25) whose file name holds a hyphen or a version, for example
`storage-box.usda` or `StorageBox_v02.usda`, is refused today, because its file name is
not our name for the asset.

The [contract checker](../tools/contract_check.py) covers further rules, for example the
kinds inside an asset. Add a field with the first asset that needs it. No writer or
search uses these files in this repository.
