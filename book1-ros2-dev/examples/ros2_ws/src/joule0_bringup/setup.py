from glob import glob
import os
from setuptools import find_packages, setup

package_name = 'joule0_bringup'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='CUMT Embodied AI Textbook Team',
    maintainer_email='textbook@cumt.edu.cn',
    description='Joule 0 launch orchestration, diagnostics, command arbitration, and safety gate.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'cmd_arbiter = joule0_bringup.cmd_arbiter_node:main',
            'safety_gate = joule0_bringup.safety_gate_node:main',
            'link_diagnostics = joule0_bringup.link_diagnostics_node:main',
            'heartbeat_pub = joule0_bringup.heartbeat_pub_node:main',
            'mock_cmd_source = joule0_bringup.mock_cmd_source_node:main',
        ],
    },
)
