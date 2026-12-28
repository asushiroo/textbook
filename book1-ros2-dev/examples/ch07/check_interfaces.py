"""Read the fixed teaching fragments. No Xacro expansion, controller or hardware."""
from argparse import ArgumentParser
from pathlib import Path
from xml.etree import ElementTree
from ruamel.yaml import YAML

HERE = Path(__file__).resolve().parent


def check(xml_path, yaml_path):
    root = ElementTree.parse(xml_path).getroot()
    macros = root.findall('{http://www.ros.org/wiki/xacro}macro')
    joint, = [j for macro in macros if macro.get('name') == 'boom_io'
              for j in macro.findall('joint')]
    name = joint.attrib['name']
    state = [elem.attrib['name'] for elem in joint.findall('state_interface')]
    command = [elem.attrib['name'] for elem in joint.findall('command_interface')]
    cfg = YAML(typ='safe').load(yaml_path.read_text(encoding='utf-8'))
    mgr = cfg['controller_manager']['ros__parameters']
    ctrl = cfg['boom_velocity']['ros__parameters']
    if mgr['boom_velocity']['type'] != 'velocity_controllers/JointGroupVelocityController':
        raise ValueError('unexpected controller type')
    if ctrl['joints'] != [name]:
        raise ValueError('joint name mismatch')
    if 'velocity' not in command:
        raise ValueError('missing command: ' + name + '/velocity')
    if 'position' not in state:
        raise ValueError('missing feedback: ' + name + '/position')
    return name, state, command, mgr['update_rate']


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--xml', type=Path, default=HERE/'boom_interfaces.xacro')
    parser.add_argument('--yaml', type=Path, default=HERE/'controllers_reading.yaml')
    args = parser.parse_args()
    joint, state, command, rate = check(args.xml, args.yaml)
    print(f'joint={joint} state={",".join(state)} command={",".join(command)}')
    print(f'controller=boom_velocity update_rate={rate} Hz (configuration only)')
