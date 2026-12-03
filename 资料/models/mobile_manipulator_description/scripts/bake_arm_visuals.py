#!/usr/bin/env python3
"""Bake the CAD visuals into one link-local COLLADA mesh per arm link."""

import argparse
from collections import defaultdict
from math import cos, sin
from pathlib import Path
import xml.etree.ElementTree as ET


CAD_URI = 'package://mobile_manipulator_description/meshes/arm/'
COLLADA_NAMESPACE = 'http://www.collada.org/2005/11/COLLADASchema'


def rotate_xyz(x, y, z, angles):
    roll, pitch, yaw = angles
    cr, sr = cos(roll), sin(roll)
    cp, sp = cos(pitch), sin(pitch)
    cy, sy = cos(yaw), sin(yaw)
    y, z = cr * y - sr * z, sr * y + cr * z
    x, z = cp * x + sp * z, -sp * x + cp * z
    return cy * x - sy * y, sy * x + cy * y, z


def transformed_vectors(mesh, source_id, scale, rotation, offset):
    array = mesh.find(f"./source[@id='{source_id}']/float_array")
    values = iter(float(value) for value in array.text.split())
    result = []
    for xyz in zip(values, values, values, strict=True):
        transformed = rotate_xyz(*(value * scale for value in xyz), rotation)
        result.extend(value + translation for value, translation in zip(transformed, offset))
    return result


def add_part(path, origin, positions, normals, triangles_by_color):
    part = ET.parse(path).getroot()
    for item in part.iter():
        item.tag = item.tag.removeprefix(f'{{{COLLADA_NAMESPACE}}}')

    unit = float(part.find('asset/unit').get('meter'))
    mesh = part.find('./library_geometries/geometry/mesh')
    node = part.find('./library_visual_scenes/visual_scene/node')
    if part.findtext('asset/up_axis') != 'Z_UP' or [child.tag for child in node] != ['instance_geometry']:
        raise ValueError(f'{path}: expected CAD vertices in the original Z-up frame')

    offset = tuple(map(float, origin.get('xyz').split()))
    rotation = tuple(map(float, origin.get('rpy').split()))
    position_offset, normal_offset = len(positions) // 3, len(normals) // 3
    positions.extend(transformed_vectors(mesh, 'position', unit, rotation, offset))
    normals.extend(transformed_vectors(mesh, 'normal', 1.0, rotation, (0.0, 0.0, 0.0)))
    colors = {effect.get('id'): effect.findtext('.//diffuse/color')
              for effect in part.findall('./library_effects/effect')}
    materials = {material.get('id'): colors[material.find('instance_effect').get('url')[1:]]
                 for material in part.findall('./library_materials/material')}
    bindings = {material.get('symbol'): materials[material.get('target')[1:]]
                for material in node.findall('.//instance_material')}

    for triangles in mesh.findall('triangles'):
        inputs = {(entry.get('semantic'), entry.get('offset')) for entry in triangles.findall('input')}
        if inputs != {('VERTEX', '0'), ('NORMAL', '1')}:
            raise ValueError(f'{path}: unexpected triangle index layout')
        indices = iter(map(int, triangles.findtext('p').split()))
        target = triangles_by_color[bindings[triangles.get('material')]]
        for position, normal in zip(indices, indices, strict=True):
            target.extend((position + position_offset, normal + normal_offset))


def add_source(mesh, name, values):
    source = ET.SubElement(mesh, 'source', id=name)
    array = ET.SubElement(source, 'float_array', id=f'{name}-values', count=str(len(values)))
    array.text = ' '.join(f'{value:.9g}' for value in values)
    common = ET.SubElement(source, 'technique_common')
    accessor = ET.SubElement(common, 'accessor', source=f'#{name}-values',
                             count=str(len(values) // 3), stride='3')
    for axis in 'XYZ':
        ET.SubElement(accessor, 'param', name=axis, type='float')


def write_mesh(path, positions, normals, triangles_by_color):
    root = ET.Element('COLLADA', xmlns=COLLADA_NAMESPACE, version='1.4.1')
    asset = ET.SubElement(root, 'asset')
    ET.SubElement(asset, 'unit', name='meter', meter='1')
    ET.SubElement(asset, 'up_axis').text = 'Z_UP'
    effects = ET.SubElement(root, 'library_effects')
    materials = ET.SubElement(root, 'library_materials')
    geometries = ET.SubElement(root, 'library_geometries')
    geometry = ET.SubElement(geometries, 'geometry', id='mesh')
    mesh = ET.SubElement(geometry, 'mesh')
    add_source(mesh, 'positions', positions)
    add_source(mesh, 'normals', normals)
    vertices = ET.SubElement(mesh, 'vertices', id='vertices')
    ET.SubElement(vertices, 'input', semantic='POSITION', source='#positions')

    scenes = ET.SubElement(root, 'library_visual_scenes')
    scene = ET.SubElement(scenes, 'visual_scene', id='link-scene')
    instance = ET.SubElement(ET.SubElement(scene, 'node', id='link'), 'instance_geometry', url='#mesh')
    bindings = ET.SubElement(ET.SubElement(instance, 'bind_material'), 'technique_common')
    for index, (rgba, indices) in enumerate(triangles_by_color.items()):
        slot = f'slot-{index}'
        effect = ET.SubElement(effects, 'effect', id=f'effect-{index}')
        profile = ET.SubElement(effect, 'profile_COMMON')
        technique = ET.SubElement(profile, 'technique', sid='common')
        lambert = ET.SubElement(technique, 'lambert')
        ET.SubElement(ET.SubElement(lambert, 'diffuse'), 'color').text = rgba
        material = ET.SubElement(materials, 'material', id=f'material-{index}')
        ET.SubElement(material, 'instance_effect', url=f'#effect-{index}')
        ET.SubElement(bindings, 'instance_material', symbol=slot, target=f'#material-{index}')

        triangles = ET.SubElement(mesh, 'triangles', material=slot, count=str(len(indices) // 6))
        ET.SubElement(triangles, 'input', semantic='VERTEX', source='#vertices', offset='0')
        ET.SubElement(triangles, 'input', semantic='NORMAL', source='#normals', offset='1')
        ET.SubElement(triangles, 'p').text = ' '.join(map(str, indices))

    ET.SubElement(ET.SubElement(root, 'scene'), 'instance_visual_scene', url='#link-scene')
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('urdf', type=Path)
    parser.add_argument('cad_directory', type=Path)
    parser.add_argument('output_directory', type=Path)
    parser.add_argument('links', nargs='+')
    args = parser.parse_args()

    robot = ET.parse(args.urdf).getroot()
    args.output_directory.mkdir(parents=True, exist_ok=True)
    for name in args.links:
        link = robot.find(f"./link[@name='{name}']")
        positions, normals, triangles = [], [], defaultdict(list)
        for visual in link.findall('visual'):
            uri = visual.find('geometry/mesh').get('filename')
            if not uri.startswith(CAD_URI):
                raise ValueError(f'{name}: unexpected visual mesh {uri}')
            add_part(args.cad_directory / Path(uri).name, visual.find('origin'),
                     positions, normals, triangles)
        if not triangles:
            raise ValueError(f'{name}: no CAD triangles were found')
        write_mesh(args.output_directory / f'{name}.dae', positions, normals, triangles)


if __name__ == '__main__':
    main()
