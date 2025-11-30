from setuptools import setup
import os
from glob import glob

package_name = 'med_robot_ai'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Robot Developer',
    maintainer_email='user@example.com',
    description='AI/ML pipeline for robot decision-making',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'perception_node = med_robot_ai.perception_node:main',
            'target_pose_estimator = med_robot_ai.target_pose_estimator:main',
            'rl_agent = med_robot_ai.rl_agent:main',
        ],
    },
)
