# GoodStart layered assembly profile

[Open the YAML](goodstart-layered-assembly.yaml) to see how one project could
assign responsibility for a repeated asset. [CompositionContract.md](../CompositionContract.md)
owns the rules. This draft expresses a subset for a static Omniverse scene.
The historical comparison label identifies the research row. The YAML follows
contract 0.3.1 and has its own revision, 0.1.0.

## Read the profile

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

## Draft data conventions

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
project revision. Keep both the source scene inventory and measured results
separate. Record the selected profile ID and revision with those results.

The comparison paper holds a dated copy for reading beside other approaches.
Update this file first, increment its revision for policy changes and refresh
the paper copy deliberately. A new contract revision needs review before
retargeting the profile.
