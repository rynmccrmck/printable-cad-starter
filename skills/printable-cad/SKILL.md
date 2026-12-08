---
name: printable-cad
description: Design, revise or inspect editable 3D-printable parts and assemblies for the local Snapmaker U1, including fit calibration, CAD previews and slicer export.
---

# Printable CAD

Choose design and preview colours from the shared [filament inventory](../../printer/filament-inventory.toml). Spools can be swapped between projects. Confirm the material type and loaded slot assignments when preparing to slice.

1. Write the dimensional brief first. Locate functional interfaces and datums, list measured dimensions and their uncertainty, and label inferred dimensions. Use photo references for proportions and only extract scale from a known dimension on the same plane. For a consequential missing measurement, request the measurement or design an adjustable interface.
2. Compare mechanisms when the choice materially affects support, strength, aesthetics or serviceability. Choose a load path and print orientation together. Consider layer direction, stress risers, elephant foot, bridge span, assembly access, friction and replaceable wear parts. Use the tested nozzle and material profile when available.
3. Create projects under projects/<name>/ following the repository README. Use build123d and named bodies for mechanical parts. Preserve the current datums, fit and interfaces through revisions unless the request changes them. Use Blender scenes or Blender Python for organic work and keep mesh sources editable.
4. Run `python -m tools.cad check PROJECT`, project-specific tests, and `render PROJECT` in the uv environment. Inspect actual top and oblique snapshots. For multipart mechanisms inspect the entry, apparent worst interference, stop and build orientation. Test rigid transforms across the whole stroke and intentional stop contact beyond the legal position. Include assembly order and the contact or failure modes the test cannot establish.
5. Run `export PROJECT` after visual corrections. Confirm positive watertight meshes, solids and units, body alignment and project-specific clearances. In Snapmaker Orca verify body grouping, actual filament slots, first-layer contact, per-layer colour boundaries, widths and overhangs. Save the configured project there if required. Report what remains to be printed and physically checked.

Reusable geometry and tools live in `components/` and `tools/`. Printer calibration values are chosen explicitly with `--calibration PROFILE` so a different spool or nozzle does not silently use the wrong results.
