from setuptools import setup
import os
from glob import glob

package_name = 'med_robot_control'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Robot Developer',
    maintainer_email='user@example.com',
    description='Control nodes for medical delivery robot',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'pick_place_controller = med_robot_control.pick_place_controller:main',
            'trajectory_executor = med_robot_control.trajectory_executor:main',
            'gripper_controller = med_robot_control.gripper_controller:main',
        ],
    },
)
