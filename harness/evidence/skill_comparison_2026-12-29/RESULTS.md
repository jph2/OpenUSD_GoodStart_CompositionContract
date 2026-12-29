# Skill and no skill on two harder tasks — 2026-12-29

Two tasks, two runs per task and setup, one new agent per run, same model (Claude Opus
5.6). Every run had the Contract 0.4.1, the check tools and the same request. Only the
skill differed. `build.py` makes the tasks (it holds a path of this host), `ref.py` makes
a reference solution, and `grade.py` checks the resulting files. The unsolved line scene
gets 7/13 and both reference solutions get full marks.

| Task | With skill | Contract only |
|---|---|---|
| Line: two variants have no full effect; repair them | 13/13, 13/13 (q3, q8) | 13/13, 13/13 (q1, q6) |
| Dock: new stop block with finishes, contact values and breakable bolts | 23/23, 23/23 (q2, q5) | 23/23, 23/23 (q4, q7) |
| Tokens used, all four runs | 474,434 | 447,914 |

The skill gave no measurable benefit here. It used about 6 % more tokens.

- All line runs removed the three masking opinions, kept the documented red safety lamp,
  left the vendor lamp alone and reported the changed look of the other team's scene.
- All dock runs converted density and break force to stage units, kept the PhysX value
  apart and left the missing part number empty. All reported that a block weighs about
  924 N and the bolt breaks at 500 N. That conflict was in the task by accident.
- q2, q4 and q5 joined the block to the floor and kept their contact on. q7 joined it to
  the world, with no contact setting. Whether that behaves the same needs a PhysX run.
- `contract_check.py` passes the line scene before the repair. It does not find opinions
  that mask a variant.

Limits: two runs per cell. The score is at its maximum, so these tasks cannot show a
difference in quality. The contract was given to every run; an agent without it was not
tested. The tasks and grader were written by the author of the skill. No Kit or PhysX run.
Run times are not usable, because some runs waited for permission prompts.
`StopBlock_*.usda` and `PhysicsLyr_*.usda` are extracts; they do not compose on their own.
