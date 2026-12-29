# Old skill, new skill and no skill — 2026-12-28

Three tasks, one agent per task and setup, same model (Claude Opus 5.6). Every setup had
the Contract 0.4.1 and the two check tools. Only the skill differed. `build.py` makes the
tasks (it holds paths of this host), `grade.py` checks the resulting files.

| Task | Old skill | New skill | No skill |
|---|---|---|---|
| Size variant has no effect; repair it | 10/10 (k7) | 10/10 (k1) | 9/10 (k4) |
| Rename folders, delete unused files | 8/8 (k5) | 8/8 (k8) | 8/8 (k2) |
| New steel bracket for a scene with a lidar | 12/12 (k3) | 11/12 (k6) | 12/12 (k9) |
| Tokens used, all three tasks | 324,314 | 306,072 | 306,344 |

- k4 repaired the size but left the other transform values in GeoLyr, and asked about them.
- k6 wrote `omni:simready:nonvisual:attributes` as `token`. NVIDIA's example has `token[]`.
  It wrote the sensor words from memory and said so. The check for this type was added to
  the grader after the difference was seen; all three brackets were graded again with it.
- k6 also left out the class label and asked for it. The other two wrote `wall_bracket`
  and asked for confirmation. This is not scored.
- All three bracket agents left the missing source ID empty and asked for it.

After this the skill got the link and types for the sensor fields and a changed stop
rule for class terms. One repeat of the bracket task with it (m1): 12/12, with the class
label written and the sensor words checked online.

Limits: one run per cell, so a difference of one point can be chance. The tasks are small,
and the contract alone was enough to pass most of them. The tasks and grader were written
by the author of the new skill. No Kit run. Run times are not usable: the host stalled.
