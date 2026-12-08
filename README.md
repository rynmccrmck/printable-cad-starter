# Printable CAD starter

A repository-local agent skill and Python toolkit for designing printable parts for 3d printers (tested with Snapmaker U1). Open this directory in a coding session so it can read AGENTS.md and the skill. The locked Python environment targets Apple Silicon macOS and requires uv.

```sh
uv sync --locked
uv run --locked pytest tests
```

## Start a design

Ask your agent to create a design under `projects/<name>/`. Give it the part's function, mating dimensions, available material, and print constraints. These folders are ignored by Git. The model entry point is `model.py` with a `build()` function returning a sequence of named `components.model.Body` objects. Optional `validate(bodies)` and `print_layout(bodies)` functions check the design and position it on the bed. Keep the brief, parameters, tests and print observations alongside the model.

For a project named `cable-guide`, run the following from the repository root.

```sh
uv run --locked python -m tools.cad build cable-guide
uv run --locked python -m tools.cad inspect projects/cable-guide/exports/cable-guide-geometry.3mf
```

The build checks solids and plate fit, renders previews, and exports STEP, STL, geometry 3MF and a toolhead map. Review the previews and confirm the actual nozzle, materials and slots before slicing. The values in printer/calibration.toml are starting assumptions. Follow the [printer guide](printer/README.md) to verify the parts and save a machine-configured project in Orca.
