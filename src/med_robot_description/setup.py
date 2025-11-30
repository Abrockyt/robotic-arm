from setuptools import setup
import os
from glob import glob

package_name = 'med_robot_description'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Install URDF files
        (os.path.join('share', package_name, 'urdf'),
            glob('urdf/*')),
        # Install RViz config
        (os.path.join('share', package_name, 'rviz'),
            glob('rviz/*')),
        # Install launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Robot Developer',
    maintainer_email='user@example.com',
    description='URDF/Xacro description for a 4-DOF medical delivery robotic arm with gripper',
    license='Apache-2.0',
    tests_require=['pytest'],
)
