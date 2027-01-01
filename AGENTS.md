# Notes for agents

Read this first, then only the files your task needs.

## Status rules

- **The print files are a draft.** Don't start a final print until `docs/open-questions.md` shows the battery and board as measured. Test prints of single pieces are fine if the humans ask for them.
- Nothing physical exists yet. Weights, strengths and speeds here are **estimates**.
- **Printing now: nothing.** The motors come first (due mid-January 2027). The first real wheels will be based on `print/wheel-plain-v2.stl`, after the motor disc is measured. See `docs/wheel-plain-v2.md`.
- **Material: PLA**, 0.4 mm nozzle. The older files were drawn for PETG and TPU.
- **Don't print `wheel`, `tire`, `body`, `lid`, `scoop`, `tail` or the "all-pieces-draft" plates.** They will be replaced. `docs/printing.md` says why.
- Sizes marked "unconfirmed" are guesses. Don't treat them as facts.

## Which file to use

| Task | Use |
|---|---|
| Slice or print | `print/*.stl` or `print/*.3mf`, with `docs/printing.md` |
| Change a shape | Read `docs/design-notes.md` first: some sizes depend on each other. Then edit `cad/*.step` and re-export to `print/` |
| See how it was drawn | `cad/source/*.txt`. A text CAD format (Partdown), useful as a readable description. You don't need its tool |
| Simulate or train | `robot.json` and `docs/learning.md` |
| Plan the tennis robot | `court-robot/README.md` |
| Check a claim | `docs/tests.md` and `docs/prior-work.md` |

## Conventions

- Units are millimeters. In the assembly, Z is up and the front (scoop) faces -Y. X runs along the axle.
- The STL files are already turned the right way for the bed. The STEP files are in each part's own axes.
- The same wheel file fits both sides.
- The **prototype** is the small robot in `cad/` and `print/`. The **court robot** is the plan in `court-robot/`.

## Useful things to report back

- Measurements of the motor disc, battery and board
- Any piece that looks awkward to print, and why
- Any fit you would loosen or tighten for that printer
- Problems with the design, however small
