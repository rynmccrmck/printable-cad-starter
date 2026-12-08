"""3MF Core multipart geometry with named base materials and display colours."""

from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
MODEL = "3D/3dmodel.model"
CONTENT_TYPES = """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
RELATIONSHIPS = """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rel0" Target="/3D/3dmodel.model"
 Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""


def write(path, entries):
    """Write tuples of (object name, material name, RGB hex, vertices, triangles)."""
    model = ET.Element("model", xmlns=CORE, unit="millimeter")
    resources = ET.SubElement(model, "resources")
    materials = ET.SubElement(resources, "basematerials", id="1")
    components = []
    indices = {}
    for identifier, (name, material, colour, vertices, faces) in enumerate(entries, 2):
        key = material, colour
        if key not in indices:
            indices[key] = len(indices)
            ET.SubElement(materials, "base", name=material, displaycolor=colour)
        obj = ET.SubElement(resources, "object", id=str(identifier), type="model",
                            name=name, pid="1", pindex=str(indices[key]))
        mesh = ET.SubElement(obj, "mesh")
        points = ET.SubElement(mesh, "vertices")
        for x, y, z in vertices:
            ET.SubElement(points, "vertex", x=str(x), y=str(y), z=str(z))
        triangles = ET.SubElement(mesh, "triangles")
        for a, b, c in faces:
            ET.SubElement(triangles, "triangle", v1=str(a), v2=str(b), v3=str(c))
        components.append(str(identifier))
    if not components:
        raise ValueError("A 3MF must contain geometry")
    assembly_id = str(len(components) + 2)
    assembly = ET.SubElement(resources, "object", id=assembly_id, type="model", name=path.stem)
    group = ET.SubElement(assembly, "components")
    for identifier in components:
        ET.SubElement(group, "component", objectid=identifier)
    ET.SubElement(ET.SubElement(model, "build"), "item", objectid=assembly_id)
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", CONTENT_TYPES)
        archive.writestr("_rels/.rels", RELATIONSHIPS)
        archive.writestr(MODEL, ET.tostring(model, encoding="UTF-8", xml_declaration=True))


def read_parts(path):
    """Read the component and base-material assignments from a locally written file."""
    ns = {"c": CORE}
    with ZipFile(path) as archive:
        model = ET.fromstring(archive.read(MODEL))
    resources = model.find("c:resources", ns)
    materials = {
        element.attrib["id"]: [base.attrib for base in element]
        for element in resources.findall("c:basematerials", ns)
    }
    objects = {element.attrib["id"]: element for element in resources.findall("c:object", ns)}
    assembly_id = model.find("c:build/c:item", ns).attrib["objectid"]
    parts = {}
    for component in objects[assembly_id].findall("c:components/c:component", ns):
        obj = objects[component.attrib["objectid"]]
        assignment = materials[obj.attrib["pid"]][int(obj.attrib["pindex"])]
        parts[obj.attrib["name"]] = assignment["name"], assignment["displaycolor"]
    return parts
