import os

import numpy as np
import pyvista as pv

from components.model import PALETTE
from tools.pipeline import triangle_mesh

VIEWS = {
    "front-quarter": (1, -1.6, 1.25),
    "rear-quarter": (-1.4, 1.1, 0.9),
    "top": (0, 0, 1),
}


def render(bodies, directory, stem=""):
    meshes = [(body, triangle_mesh(body)) for body in bodies]
    if os.environ.get("CAD_RENDERER") == "cpu":
        render_cpu(meshes, directory, stem)
        return
    low = np.min([mesh.bounds[0] for _, mesh in meshes], axis=0)
    high = np.max([mesh.bounds[1] for _, mesh in meshes], axis=0)
    center = (high + low) / 2
    radius = np.linalg.norm(high - low) / 2
    for name, direction in VIEWS.items():
        plotter = pv.Plotter(off_screen=True, window_size=(1000, 800))
        try:
            plotter.set_background("#E7E9EC")
            for body, mesh in meshes:
                faces = np.column_stack((np.full(len(mesh.faces), 3), mesh.faces))
                plotter.add_mesh(pv.PolyData(mesh.vertices, faces.ravel()),
                                 color=PALETTE[body.colour], ambient=0.55, diffuse=0.5,
                                 specular=0.08)
            axis = np.asarray(direction, dtype=float)
            up = (0, 1, 0) if name == "top" else (0, 0, 1)
            plotter.camera_position = (center + axis / np.linalg.norm(axis) * radius * 3, center, up)
            plotter.enable_parallel_projection()
            plotter.camera.parallel_scale = radius * 1.12
            plotter.reset_camera_clipping_range()
            plotter.show(screenshot=str(directory / f"{stem}{name}.png"))
        finally:
            plotter.close()

def render_cpu(meshes, directory, stem):
    """Orthographic triangle snapshots for hosts without a graphics session."""
    from PIL import Image
    from matplotlib.colors import to_rgb

    vertices = np.concatenate([mesh.triangles for _, mesh in meshes])
    normals = np.concatenate([mesh.face_normals for _, mesh in meshes])
    rgb = np.concatenate([np.tile(to_rgb(PALETTE[b.colour]), (len(m.faces), 1))
                          for b, m in meshes])
    for name, direction in VIEWS.items():
        eye = np.asarray(direction, dtype=float)
        eye /= np.linalg.norm(eye)
        up = (0, 1, 0) if name == "top" else (0, 0, 1)
        right = np.cross(up, eye)
        right /= np.linalg.norm(right)
        vertical = np.cross(eye, right)
        points = vertices @ np.column_stack((right, vertical, eye))
        lit = np.clip(normals @ (0.65 * vertical - 0.45 * right + 0.6 * eye), 0, 1)
        colours = np.clip(rgb * (0.67 + 0.5 * lit[:, None]) + 0.10 * lit[:, None]**4, 0, 1)
        width, height = 1000, 720
        extent = points.reshape(-1, 3)
        center = (extent.max(axis=0) + extent.min(axis=0)) / 2
        scale = 0.88 * min(width / np.ptp(extent[:, 0]), height / np.ptp(extent[:, 1]))
        points[:, :, 0] = width / 2 + scale * (points[:, :, 0] - center[0])
        points[:, :, 1] = height / 2 - scale * (points[:, :, 1] - center[1])
        depth = np.full((height, width), -np.inf)
        pixels = np.full((height, width, 3), [231, 233, 236], dtype=np.uint8)
        for tri, colour in zip(points, colours, strict=True):
            x0, y0 = np.floor(tri[:, :2].min(axis=0)).astype(int)
            x1, y1 = np.ceil(tri[:, :2].max(axis=0)).astype(int) + 1
            a, b, c = tri
            u, v = b - a, c - a
            area = u[0]*v[1] - u[1]*v[0]
            if abs(area) < 1e-9:
                continue
            y, x = np.ogrid[y0:y1, x0:x1]
            x, y = x + 0.5 - a[0], y + 0.5 - a[1]
            t = (x*v[1] - y*v[0]) / area
            r = (y*u[0] - x*u[1]) / area
            z = a[2] + t*u[2] + r*v[2]
            region = depth[y0:y1, x0:x1]
            visible = (t >= 0) & (r >= 0) & (t+r <= 1) & (z > region)
            region[visible] = z[visible]
            pixels[y0:y1, x0:x1][visible] = colour * 255
        Image.fromarray(pixels).save(directory / f"{stem}{name}.png")
