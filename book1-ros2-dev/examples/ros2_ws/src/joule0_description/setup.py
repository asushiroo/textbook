from glob import glob
import os
from setuptools import find_packages, setup

package_name = 'joule0_description'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.xacro')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='CUMT Embodied AI Textbook Team',
    maintainer_email='textbook@cumt.edu.cn',
    description='Joule 0 URDF/Xacro model, tf2 utilities, and RViz2 synchronization.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'sandpit_static_tf = joule0_description.sandpit_static_tf:main',
            'bucket_tip_monitor = joule0_description.bucket_tip_monitor:main',
            'joule0_state_adapter = joule0_description.joule0_state_adapter:main',
        ],
    },
)
