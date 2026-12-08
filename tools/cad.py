"""Build, inspect, preview and export the parametric designs from the repository root."""

import argparse
from importlib import import_module
import json
from pathlib import Path
import re

from tools.config import ROOT, print_setup


def project(name):
    if re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name) is None:
        raise ValueError("Use a lowercase project name with underscores or hyphens")
    root = ROOT / "projects" / name
    if not (root / "model.py").is_file():
        raise ValueError(f"Unknown project {name!r}")
    model = import_module(f"projects.{name}.model")
    return root, model, model.build()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("build", "check", "render", "export", "view"):
        command = commands.add_parser(action)
        command.add_argument("project")
        command.add_argument("--nozzle", type=float)
        command.add_argument("--calibration", help="Name of a measured setup in printer/calibration.toml")
    commands.add_parser("inspect").add_argument("path", type=Path)
    args = parser.parse_args()
    from tools.pipeline import check_plate, export_project, inspect_file, validate_bodies

    if args.command == "inspect":
        print(json.dumps(inspect_file(args.path), indent=2))
        return

    machine, nozzle, _ = print_setup(args.nozzle, args.calibration)
    root, model, bodies = project(args.project)
    validate_bodies(bodies)
    if hasattr(model, "validate"):
        model.validate(bodies)
    layout = model.print_layout(bodies) if hasattr(model, "print_layout") else bodies
    check_plate(layout, machine["machine"]["build_volume_mm"])
    print(f"{args.project}: checked {len(bodies)} solid bodies at {nozzle:g} mm nozzle")
    if args.command in ("build", "render"):
        from tools.render import render

        directory = root / "previews"
        directory.mkdir(exist_ok=True)
        render(bodies, directory)
        print(directory)
    if args.command in ("build", "export"):
        directory = root / "exports"
        directory.mkdir(exist_ok=True)
        mapping = {colour: head for head, colour in machine["toolheads"].items()}
        export_project(bodies, layout, directory, args.project, mapping)
        print(directory)
    if args.command == "view":
        from ocp_viewer import show

        from components.model import PALETTE
        show(*(body.shape for body in bodies), names=[body.name for body in bodies],
             colors=[PALETTE[body.colour] for body in bodies])


if __name__ == "__main__":
    main()
