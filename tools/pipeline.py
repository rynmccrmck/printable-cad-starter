from collections.abc import Sequence
from itertools import combinations
from math import isclose

import numpy as np
import trimesh
from build123d import Compound, export_step, import_step
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

from components.model import PALETTE, Body, overlap
from tools import three_mf


def validate_bodies(bodies: Sequence[Body]):
    names = set()
    for body in bodies:
        if not body.name or not body.name.replace("-", "").replace("_", "").isalnum():
            raise ValueError(f"Invalid export body name {body.name!r}")
        if body.name in names:
            raise ValueError(f"Duplicate body name {body.name!r}")
        names.add(body.name)
        if body.colour not in PALETTE:
            raise ValueError(f"Unknown colour {body.colour!r}")
        if not body.shape.is_valid or not body.shape.solids() or body.shape.volume <= 0:
            raise ValueError(f"{body.name} is not valid solid geometry")
    if not names:
        raise ValueError("No bodies supplied")


def triangle_mesh(body):
    vertices, faces = body.shape.tessellate(0.025, 0.1)
    mesh = trimesh.Trimesh(vertices=[tuple(v) for v in vertices], faces=faces)
    # OCC can emit a triangle with two coincident vertices at a sphere pole.
    # After welding, discard only collapsed faces before checking the closed surface.
    a, b, c = mesh.faces.T
    mesh.update_faces((a != b) & (b != c) & (c != a))
    validate_mesh(mesh, body.name)
    return mesh


def validate_mesh(mesh, name):
    if not (mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume):
        raise ValueError(f"{name} is not a closed oriented volume")


def check_plate(bodies, volume):
    limits = [body.shape.bounding_box() for body in bodies]
    for axis, capacity in zip("XYZ", volume, strict=True):
        low = min(getattr(bounds.min, axis) for bounds in limits)
        high = max(getattr(bounds.max, axis) for bounds in limits)
        if high - low > capacity + 1e-6 or (axis == "Z" and abs(low) > 1e-6):
            raise ValueError(f"Print layout exceeds the {axis} envelope or is offset from the bed")
    for a, b in combinations(bodies, 2):
        if overlap(a.shape, b.shape) > 1e-6:
            raise ValueError(f"Print bodies {a.name} and {b.name} overlap")


def solid_volume(shape):
    # Adaptive integration keeps equivalent trimmed spline surfaces comparable
    # when the STEP translator changes their parameterisation.
    properties = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, properties, 1e-7, True)
    return properties.Mass()


def inspect_file(path):
    extension = path.suffix.lower()
    if extension in {".step", ".stp"}:
        model = import_step(path)
        return {"valid": model.is_valid, "solids": len(model.solids()), "volume_mm3": solid_volume(model),
                "size_mm": list(model.bounding_box().size)}
    if extension not in {".stl", ".3mf"}:
        raise ValueError("Expected STL, STEP or 3MF")
    scene = trimesh.load_scene(path)
    return {
        "instances": len(scene.graph.nodes_geometry),
        "bounds": scene.bounds.tolist() if len(scene.geometry) else None,
        "meshes": {
            name: {"watertight": mesh.is_watertight, "winding_consistent": mesh.is_winding_consistent,
                   "triangles": len(mesh.faces), "positive_volume": mesh.is_volume}
            for name, mesh in scene.geometry.items()
        },
    }


def export_project(design, layout, directory, name, mapping):
    entries = []
    assignment = ["body,colour,toolhead"]
    for body in layout:
        mesh = triangle_mesh(body)
        entries.append((body.name, body.colour, PALETTE[body.colour], mesh.vertices, mesh.faces))
        stl = directory / f"{body.name}.stl"
        mesh.export(stl)
        validate_mesh(trimesh.load_mesh(stl), stl.name)
        assignment.append(f"{body.name},{body.colour},{mapping.get(body.colour, '')}")
    (directory / "toolheads.csv").write_text("\n".join(assignment) + "\n")
    archive = directory / f"{name}-geometry.3mf"
    three_mf.write(archive, entries)
    expected = {body.name: (body.colour, PALETTE[body.colour]) for body in layout}
    if three_mf.read_parts(archive) != expected:
        raise ValueError("3MF lost names or colour assignments")
    imported = trimesh.load_scene(archive, postprocess=False)
    if len(imported.graph.nodes_geometry) != len(entries):
        raise ValueError("3MF import lost body instances")
    original = {name: vertices for name, _, _, vertices, _ in entries}
    for node in imported.graph.nodes_geometry:
        transform, label = imported.graph[node]
        mesh = imported.geometry[label]
        validate_mesh(mesh, archive.name)
        actual = trimesh.transform_points(mesh.vertices, transform)
        source = original[label]
        if not (np.allclose(actual.min(axis=0), source.min(axis=0), atol=1e-6) and
                np.allclose(actual.max(axis=0), source.max(axis=0), atol=1e-6)):
            raise ValueError(f"3MF moved part {label}")

    step = directory / f"{name}.step"
    solids = []
    for body in design:
        shape = body.shape
        shape.label = body.name
        solids.append(shape)
    if not export_step(Compound(children=solids), step):
        raise ValueError(f"Could not write {step}")
    restored = inspect_file(step)
    volume = sum(solid_volume(body.shape) for body in design)
    if not restored["valid"] or not isclose(restored["volume_mm3"], volume, rel_tol=1e-5):
        raise ValueError("STEP round trip changed or invalidated the solid geometry")
