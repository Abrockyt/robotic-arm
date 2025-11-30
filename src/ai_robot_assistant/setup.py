from setuptools import setup
import os
from glob import glob

package_name = 'ai_robot_assistant'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name, ['.env.example']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Robot Developer',
    maintainer_email='user@example.com',
    description='AI chatbot assistant using Groq API',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'chat_orchestrator = ai_robot_assistant.chat_orchestrator:main',
            'ai_planner = ai_robot_assistant.ai_planner:main',
            'autonomous_sequence = ai_robot_assistant.autonomous_sequence:main',
            'medical_robot_gui = ai_robot_assistant.medical_robot_gui:main',
        ],
    },
)
