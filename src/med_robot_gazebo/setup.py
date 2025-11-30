from setuptools import setup
import os
from glob import glob

package_name = 'med_robot_gazebo'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Install world files
        (os.path.join('share', package_name, 'worlds'),
            glob('worlds/*')),
        # Install model files
        (os.path.join('share', package_name, 'models'),
            glob('models/*')),
        # Install config files
        (os.path.join('share', package_name, 'config'),
            glob('config/*')),
        # Install launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Robot Developer',
    maintainer_email='user@example.com',
    description='Gazebo simulation environment for the medical delivery robot',
    license='Apache-2.0',
    tests_require=['pytest'],
)
