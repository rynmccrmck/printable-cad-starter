# Local CAD and printing

Use [the printable CAD skill](skills/printable-cad/SKILL.md) for design, printability, modification, inspection and calibration work. Use the repository root as the working directory.

Use millimetres, versioned editable build123d source and named bodies. Keep each project’s requirements, assumptions, parameters, tests, print instructions and physical observations together. Read the existing source and tests before revising a design. Use Blender and preserve its scene or generation script for organic surfaces when appropriate.

Read printer/u1.toml and printer/calibration.toml before designing for the U1. Match the measured profile to the nozzle, material and slicer process, and state the assumed values that remain. Confirm the user’s actual materials and slot assignments. Use the verified installed Orca machine preset for slicing and get explicit approval before initiating a physical print. Review third-party skills, server entrypoints and installation scripts before running them. Use package releases and keep telemetry off where configurable.

Generate previews from actual geometry, open them and record visual findings. Verify the same rigid components throughout motion and check unintended contact, fit, minimum sections, orientation and unsupported features. Record untested conditions and distinguish simulation from physical qualification. Address safety and material limitations where electronics, children, food, heat or meaningful loads are involved.

Provide STEP where appropriate and geometry 3MF or aligned STL with named parts and assignments. Check the Orca import before claiming that its colours or toolhead assignments survive. Keep machine settings in a project saved by Orca.
