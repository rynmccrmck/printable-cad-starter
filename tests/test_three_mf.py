from xml.etree import ElementTree as ET
from zipfile import ZipFile

from tools import three_mf

VERTICES = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
FACES = [(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)]


def test_container_preserves_parts_alignment_and_colour(tmp_path):
    path = tmp_path / "pair.3mf"
    second = [(x + 12, y, z) for x, y, z in VERTICES]
    three_mf.write(path, [
        ("one", "black", "#000000", VERTICES, FACES),
        ("two", "red", "#FF0000", second, FACES),
    ])
    assert three_mf.read_parts(path) == {"one": ("black", "#000000"), "two": ("red", "#FF0000")}
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        relationships = ET.fromstring(archive.read("_rels/.rels"))
        assert relationships[0].attrib["Target"] == "/" + three_mf.MODEL
        root = ET.fromstring(archive.read(three_mf.MODEL))
    assert root.attrib["unit"] == "millimeter"
    objects = root.findall(".//{*}object")
    assert objects[0].find(".//{*}vertex").attrib["x"] == "0"
    assert objects[1].find(".//{*}vertex").attrib["x"] == "12"
    assert [part.attrib["objectid"] for part in objects[2].findall(".//{*}component")] == ["2", "3"]
