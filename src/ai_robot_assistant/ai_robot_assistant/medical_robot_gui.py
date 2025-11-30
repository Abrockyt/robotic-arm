#!/usr/bin/env python3
"""Medical delivery robot GUI with chat, status, and animated 3D view."""

from __future__ import annotations

import json
import math
import os
import re
import sys
from datetime import datetime
from typing import Dict, Optional, Tuple

from PyQt5.QtCore import Qt, QThread, QTimer, pyqtSignal
from PyQt5.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QDoubleSpinBox,
    QPushButton,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import String

try:  # pragma: no cover - optional dependency
    from groq import Groq

    GROQ_AVAILABLE = True
except ImportError:  # pragma: no cover
    Groq = None  # type: ignore
    GROQ_AVAILABLE = False


class RobotControlNode(Node):
    """ROS 2 helper node that relays data between the GUI and the robot stack."""

    def __init__(self) -> None:
        super().__init__('robot_gui_control')

        self.command_pub = self.create_publisher(String, '/robot_command', 10)
        self.user_query_pub = self.create_publisher(String, '/user_query', 10)

        self.status_sub = self.create_subscription(String, '/robot_status', self.status_callback, 10)
        self.joint_sub = self.create_subscription(JointState, '/joint_states', self.joint_callback, 10)
        self.ai_response_sub = self.create_subscription(String, '/ai_response', self.ai_response_callback, 10)

        self.current_status = 'Idle'
        self.joint_positions: Dict[str, float] = {}
        self.latest_ai_response = ''

    def status_callback(self, msg: String) -> None:
        self.current_status = msg.data or 'Idle'

    def joint_callback(self, msg: JointState) -> None:
        for idx, name in enumerate(msg.name):
            if idx < len(msg.position):
                self.joint_positions[name] = msg.position[idx]

    def ai_response_callback(self, msg: String) -> None:
        self.latest_ai_response = msg.data

    def send_command(self, command: str) -> None:
        self.command_pub.publish(String(data=command))
        self.get_logger().info(f'Published command: {command}')

    def send_user_query(self, query: str) -> None:
        self.user_query_pub.publish(String(data=query))
        self.get_logger().info(f'Published query: {query}')


class GroqChatbot:
    """Groq-powered (or demo) chatbot that understands pick/deliver/home commands."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or os.getenv('GROQ_API_KEY')
        self.client = None
        self.enabled = False
        self.history: list[Dict[str, str]] = []

        if GROQ_AVAILABLE and self.api_key:
            try:
                self.client = Groq(api_key=self.api_key)
                self.enabled = True
            except Exception as exc:  # pragma: no cover - network issue
                print(f'Groq init failed: {exc}')

    def chat(self, user_message: str) -> str:
        if not self.enabled:
            return self._demo_response(user_message)

        self.history.append({'role': 'user', 'content': user_message})
        system_prompt = (
            "You are 'MediMerchant', a helpful AI assistant with expertise in pharmacy and medicine who supports a bedside delivery robot. "
            'You can answer ANY question the user asks—about general knowledge, current events, science, or anything else—just like a normal chatbot. '
            'When discussing medicines, provide detailed information about purpose, dosage ranges, and cautions. '
            'ONLY trigger robot actions when the user explicitly requests a medicine using phrases like "give me aspirin" or "deliver the medicine". '
            'For medicine requests, ask for confirmation, then include a JSON command like {"action":"pick","item":"aspirin"} on its own line. '
            'Note: if someone mentions "Trump" in a medical context (like "Trump medicine"), explain the TRUMP supportive pack (vitamin C, zinc, analgesic). '
            'Otherwise, answer Trump questions normally as the former US President. Stay helpful, conversational, and courteous.'
        )
        relevant_history = [{'role': 'system', 'content': system_prompt}] + self.history[-6:]

        try:
            assert self.client is not None
            completion = self.client.chat.completions.create(
                model='llama-3.3-70b-versatile',
                messages=relevant_history,
                temperature=0.6,
                max_tokens=400,
            )
            reply = completion.choices[0].message.content
            self.history.append({'role': 'assistant', 'content': reply})
            return reply
        except Exception as exc:  # pragma: no cover - API hiccup
            return f'I cannot reach Groq right now ({exc}).'

    @staticmethod
    def _demo_response(user_message: str) -> str:
        """Fallback response when Groq API is not available - encourages user to set up API key."""
        return (
            "⚠️ Groq API is not configured. I'm running in limited demo mode with basic responses only. "
            "To unlock full AI capabilities with complete world knowledge, please set your GROQ_API_KEY environment variable. "
            f"You asked: '{user_message}'. For medicine deliveries, use phrases like 'give me aspirin'."
        )


class Robot3DView(QWidget):
    """Simple painter-based visualization that animates joint targets."""

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(580, 520)
        self.joint_angles: Dict[str, float] = {
            'joint1': 0.0,
            'joint2': 0.0,
            'joint3': 0.0,
            'joint4': 0.0,
            'gripper': 0.0,
        }
        self.targets = self.joint_angles.copy()
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._step_animation)
        self.pending_ros_joints: Dict[str, float] = {}

        self.pose_config_deg = self._default_pose_config_deg()
        self._load_pose_overrides()

        self.box_rest_position = tuple(self.pose_config_deg['box_position'])
        self.delivery_position = tuple(self.pose_config_deg['delivery_position'])
        self.box_position = self.box_rest_position
        self.box_carried = False
        self.person_has_box = False
        self.animation_active = False
        self.sequence: list[Dict[str, Dict[str, float] | str | None]] = []
        self.sequence_index = 0
        self.current_item_label = 'medicine'

    def update_joints(self, joint_positions: Dict[str, float]) -> None:
        if self.animation_active:
            self.pending_ros_joints = joint_positions.copy()
            return
        for joint, value in joint_positions.items():
            if joint in self.targets:
                self.targets[joint] = value
        if not self.anim_timer.isActive():
            self.anim_timer.start(40)

    def start_pick_and_place(self, item_name: str = 'medicine') -> bool:
        if self.animation_active:
            self.animation_active = False
            self.anim_timer.stop()

        self.current_item_label = item_name
        self.box_position = self.box_rest_position
        self.person_has_box = False
        self.box_carried = False
        self.box_rest_position = tuple(self.pose_config_deg['box_position'])
        self.delivery_position = tuple(self.pose_config_deg['delivery_position'])
        self.box_position = self.box_rest_position
        self.sequence = self._build_sequence()
        if not self.sequence:
            return False
        self.sequence_index = 0
        first_pose = self.sequence[0]['pose']
        self.targets.update(first_pose)
        self.animation_active = True
        if not self.anim_timer.isActive():
            self.anim_timer.start(40)
        return True

    def _build_sequence(self) -> list:
        home = {'joint1': 0.0, 'joint2': 0.55, 'joint3': -0.85, 'joint4': 0.35, 'gripper': 0.35}
        reach_box = self._deg_pose_to_rad(self.pose_config_deg['box_pose_deg'], wrist=0.4, gripper=0.35)
        grasp_box = reach_box.copy()
        grasp_box['gripper'] = 0.05
        hover_box = self._blend_poses(reach_box, home, 0.6)
        retreat_box = self._blend_poses(reach_box, home, 0.3)

        carry_mid = {'joint1': -0.2, 'joint2': 0.1, 'joint3': -0.2, 'joint4': 0.3, 'gripper': 0.05}
        pre_patient = {'joint1': 0.8, 'joint2': 0.1, 'joint3': -0.1, 'joint4': 0.2, 'gripper': 0.05}
        reach_patient = self._deg_pose_to_rad(self.pose_config_deg['patient_pose_deg'], wrist=0.1, gripper=0.05)
        release_pose = reach_patient.copy()
        release_pose['gripper'] = 0.45
        exit_pose = self._blend_poses(reach_patient, home, 0.4)
        return [
            {'pose': hover_box, 'event': None},
            {'pose': reach_box, 'event': None},
            {'pose': grasp_box, 'event': 'grab'},
            {'pose': retreat_box, 'event': None},
            {'pose': carry_mid, 'event': None},
            {'pose': pre_patient, 'event': None},
            {'pose': reach_patient, 'event': None},
            {'pose': release_pose, 'event': 'release'},
            {'pose': exit_pose, 'event': None},
            {'pose': home, 'event': None},
        ]

    def _step_animation(self) -> None:
        moving = False
        for joint, current in self.joint_angles.items():
            diff = self.targets[joint] - current
            if abs(diff) > 1e-3:
                speed = 0.12 if self.animation_active else 0.18
                self.joint_angles[joint] = current + diff * speed
                moving = True

        if self.animation_active and self.sequence:
            target_pose = self.sequence[self.sequence_index]['pose']
            if self._at_pose(target_pose):
                event = self.sequence[self.sequence_index]['event']
                if event:
                    self._handle_event(event)
                self.sequence_index += 1
                if self.sequence_index >= len(self.sequence):
                    self.animation_active = False
                    moving = True  # finish smoothing into final pose
                    if self.pending_ros_joints:
                        self.targets.update(self.pending_ros_joints)
                        self.pending_ros_joints = {}
                else:
                    self.targets.update(self.sequence[self.sequence_index]['pose'])

        if not moving and not self.animation_active:
            self.anim_timer.stop()
        self.update()

    def _at_pose(self, pose: Dict[str, float]) -> bool:
        for joint, value in pose.items():
            if abs(self.joint_angles.get(joint, 0.0) - value) > 0.02:
                return False
        return True

    def _handle_event(self, event: str) -> None:
        if event == 'grab':
            self.box_carried = True
        elif event == 'release':
            self.box_carried = False
            self.box_position = self.delivery_position
            self.person_has_box = True

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(28, 28, 30))

        base_x = self.width() // 2
        base_y = self.height() - 80
        painter.translate(base_x, base_y)

        painter.setPen(QPen(QColor(90, 90, 90), 2))
        painter.drawLine(-320, 0, 320, 0)
        painter.setBrush(QBrush(QColor(70, 70, 70)))
        painter.drawEllipse(-60, -25, 120, 50)

        self._draw_scene_objects(painter)

        link_lengths = [130, 110, 90]
        offsets = [
            self.joint_angles.get('joint2', 0.0),
            self.joint_angles.get('joint3', 0.0),
            self.joint_angles.get('joint4', 0.0),
        ]
        total_angle = self.joint_angles.get('joint1', 0.0)
        x_prev = 0.0
        y_prev = 0.0

        painter.save()
        painter.rotate(math.degrees(total_angle))
        colors = [QColor(74, 144, 226), QColor(90, 200, 120), QColor(255, 200, 90)]
        widths = [14, 12, 10]
        for idx, length in enumerate(link_lengths):
            total_angle += offsets[idx]
            x_next = x_prev + length * math.sin(total_angle)
            y_next = y_prev - length * math.cos(total_angle)
            painter.setPen(QPen(colors[idx], widths[idx]))
            painter.drawLine(int(x_prev), int(y_prev), int(x_next), int(y_next))
            painter.setBrush(QBrush(QColor(230, 230, 230)))
            painter.drawEllipse(int(x_prev - 7), int(y_prev - 7), 14, 14)
            x_prev, y_prev = x_next, y_next

        painter.setBrush(QBrush(QColor(255, 150, 70)))
        painter.drawEllipse(int(x_prev - 7), int(y_prev - 7), 14, 14)
        gripper_spread = 18 + self.joint_angles.get('gripper', 0.0) * 30
        painter.setPen(QPen(QColor(255, 120, 60), 4))
        painter.drawLine(int(x_prev), int(y_prev), int(x_prev + gripper_spread), int(y_prev - 25))
        painter.drawLine(int(x_prev), int(y_prev), int(x_prev - gripper_spread), int(y_prev - 25))
        if self.box_carried:
            painter.setBrush(QBrush(QColor(255, 220, 120)))
            painter.setPen(QPen(QColor(120, 90, 30), 2))
            painter.drawRect(int(x_prev - 18), int(y_prev - 18), 36, 22)
        painter.restore()

        painter.setPen(QColor(210, 210, 210))
        painter.setFont(QFont('Consolas', 10))
        y_offset = 20
        for joint, value in self.joint_angles.items():
            painter.drawText(10 - base_x, y_offset - base_y, f'{joint}: {math.degrees(value):.1f}°')
            y_offset += 18

    def _draw_scene_objects(self, painter: QPainter) -> None:
        painter.save()

        # Medicine box on the left when not carried
        if not self.box_carried and not self.person_has_box:
            painter.setBrush(QBrush(QColor(255, 220, 120)))
            painter.setPen(QPen(QColor(120, 90, 30), 2))
            x, y = self.box_position
            painter.drawRect(int(x - 20), int(y - 12), 40, 24)
            painter.setPen(QPen(QColor(80, 60, 20)))
            painter.drawText(int(x - 32), int(y - 18), 'Med Box')

        # Patient/recipient on the right
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor(200, 200, 255)))
        px, py = 300, -58
        painter.drawEllipse(px - 18, py - 70, 36, 36)  # head
        painter.setBrush(QBrush(QColor(120, 150, 230)))
        painter.drawRoundedRect(px - 22, py - 40, 44, 70, 10, 10)  # body
        painter.setBrush(QBrush(QColor(255, 180, 160)))
        painter.drawRect(px + 20, py - 34, 12, 48)  # right arm
        painter.drawRect(px - 32, py - 34, 12, 48)  # left arm

        if self.person_has_box:
            painter.setBrush(QBrush(QColor(255, 220, 120)))
            painter.setPen(QPen(QColor(120, 90, 30), 2))
            dx, dy = self.delivery_position
            painter.drawRect(int(dx - 18), int(dy - 12), 36, 22)
            painter.setPen(QPen(QColor(80, 60, 20)))
            painter.drawText(int(dx - 16), int(dy - 16), 'Thanks!')

        painter.restore()

    # --- Pose configuration helpers --------------------------------------------------

    @staticmethod
    def _pose_config_path() -> str:
        return os.path.join(os.path.expanduser('~'), '.med_robot_pose.json')

    def _default_pose_config_deg(self) -> Dict[str, Dict[str, float] | tuple[float, float]]:
        return {
            'box_pose_deg': {'joint1': -57.42, 'joint2': 80.65, 'joint3': -89.38},
            'patient_pose_deg': {'joint1': 50.72, 'joint2': -26.98, 'joint3': -0.71},
            'box_position': (-250.0, -18.0),
            'delivery_position': (300.0, -55.0),
        }

    def _load_pose_overrides(self) -> None:
        path = self._pose_config_path()
        if not os.path.exists(path):
            return
        try:
            with open(path, 'r', encoding='utf-8') as handle:
                data = json.load(handle)
            for key in ('box_pose_deg', 'patient_pose_deg'):
                if key in data:
                    for joint, value in data[key].items():
                        if joint in self.pose_config_deg[key]:
                            self.pose_config_deg[key][joint] = float(value)
            for key in ('box_position', 'delivery_position'):
                if key in data and isinstance(data[key], (list, tuple)) and len(data[key]) == 2:
                    self.pose_config_deg[key] = (float(data[key][0]), float(data[key][1]))
        except (OSError, json.JSONDecodeError):
            pass

    def get_pose_config_deg(self) -> Dict[str, Dict[str, float] | tuple[float, float]]:
        return {
            'box_pose_deg': self.pose_config_deg['box_pose_deg'].copy(),
            'patient_pose_deg': self.pose_config_deg['patient_pose_deg'].copy(),
            'box_position': tuple(self.pose_config_deg['box_position']),
            'delivery_position': tuple(self.pose_config_deg['delivery_position']),
        }

    def update_pose_config(
        self,
        box_pose_deg: Dict[str, float],
        patient_pose_deg: Dict[str, float],
        box_position: tuple[float, float],
        delivery_position: tuple[float, float],
        save: bool = False,
    ) -> None:
        self.pose_config_deg['box_pose_deg'] = box_pose_deg.copy()
        self.pose_config_deg['patient_pose_deg'] = patient_pose_deg.copy()
        box_position = (float(box_position[0]), float(box_position[1]))
        delivery_position = (float(delivery_position[0]), float(delivery_position[1]))
        self.pose_config_deg['box_position'] = box_position
        self.pose_config_deg['delivery_position'] = delivery_position
        if save:
            self._save_pose_overrides()
        self.box_rest_position = box_position
        self.delivery_position = delivery_position
        self.box_position = box_position
        self.sequence = self._build_sequence()

    def _save_pose_overrides(self) -> None:
        try:
            data = {
                'box_pose_deg': self.pose_config_deg['box_pose_deg'],
                'patient_pose_deg': self.pose_config_deg['patient_pose_deg'],
                'box_position': list(self.pose_config_deg['box_position']),
                'delivery_position': list(self.pose_config_deg['delivery_position']),
            }
            with open(self._pose_config_path(), 'w', encoding='utf-8') as handle:
                json.dump(data, handle, indent=2)
        except OSError:
            pass

    def reset_pose_defaults(self) -> None:
        path = self._pose_config_path()
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass
        self.pose_config_deg = self._default_pose_config_deg()
        self.box_rest_position = tuple(self.pose_config_deg['box_position'])
        self.delivery_position = tuple(self.pose_config_deg['delivery_position'])
        self.box_position = self.box_rest_position
        self.sequence = self._build_sequence()

    @staticmethod
    def _deg_pose_to_rad(pose_deg: Dict[str, float], wrist: float, gripper: float) -> Dict[str, float]:
        pose = {joint: math.radians(value) for joint, value in pose_deg.items()}
        pose['joint4'] = wrist
        pose['gripper'] = gripper
        return pose

    @staticmethod
    def _blend_poses(target: Dict[str, float], other: Dict[str, float], weight: float) -> Dict[str, float]:
        blend = {}
        for joint, value in target.items():
            blend[joint] = value * weight + other.get(joint, value) * (1 - weight)
        return blend

    def compute_end_effector(self, pose_deg: Dict[str, float]) -> tuple[float, float]:
        q1 = math.radians(pose_deg['joint1'])
        q2 = math.radians(pose_deg['joint2'])
        q3 = math.radians(pose_deg['joint3'])
        link_lengths = [130, 110, 90]
        total1 = q1
        total2 = q1 + q2
        total3 = q1 + q2 + q3
        x = link_lengths[0] * math.sin(total1)
        y = -link_lengths[0] * math.cos(total1)
        x += link_lengths[1] * math.sin(total2)
        y += -link_lengths[1] * math.cos(total2)
        x += link_lengths[2] * math.sin(total3)
        y += -link_lengths[2] * math.cos(total3)
        return (x, y)


class ChatThread(QThread):
    """Background thread so the GUI stays responsive during LLM calls."""

    response_ready = pyqtSignal(str)

    def __init__(self, chatbot: GroqChatbot, message: str) -> None:
        super().__init__()
        self.chatbot = chatbot
        self.message = message

    def run(self) -> None:  # noqa: D401
        reply = self.chatbot.chat(self.message)
        self.response_ready.emit(reply)


class MedicalRobotGUI(QMainWindow):
    """PyQt5 window that merges chat, visualization, and robot telemetry."""

    def __init__(self) -> None:
        super().__init__()
        rclpy.init(args=None)

        self.ros_node = RobotControlNode()
        self.chatbot = GroqChatbot()
        self.chat_thread: Optional[ChatThread] = None
        self.last_ai_status = ''
        self._shutting_down = False
        self.pending_robot_command: Optional[Dict[str, str]] = None

        self.init_ui()

        self.ros_timer = QTimer(self)
        self.ros_timer.timeout.connect(self.spin_ros)
        self.ros_timer.start(60)

        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(350)

    def init_ui(self) -> None:
        self.setWindowTitle('Medical Delivery Robot Assistant')
        self.resize(1500, 850)

        central = QWidget(self)
        main_layout = QHBoxLayout(central)
        splitter = QSplitter(Qt.Horizontal)

        splitter.addWidget(self.create_chat_panel())
        splitter.addWidget(self.create_visualization_panel())
        splitter.addWidget(self.create_status_panel())
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 2)

        main_layout.addWidget(splitter)
        self.setCentralWidget(central)

    def create_chat_panel(self) -> QWidget:
        panel = QFrame()
        panel.setFrameShape(QFrame.StyledPanel)
        panel.setStyleSheet('background-color: #1c1f26; color: #f5f5f5;')
        layout = QVBoxLayout(panel)

        title = QLabel('💬 AI Assistant')
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel('Ask for pick, deliver, or home commands')
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet('color: #8ca0c8;')
        layout.addWidget(subtitle)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setMinimumHeight(420)
        self.chat_display.setStyleSheet('background-color: #11141a; border: 1px solid #2f3545;')
        layout.addWidget(self.chat_display)

        input_row = QHBoxLayout()
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText('Example: Pick up aspirin and deliver to ICU')
        self.message_input.returnPressed.connect(self.send_message)
        input_row.addWidget(self.message_input)

        send_btn = QPushButton('Send')
        send_btn.setCursor(Qt.PointingHandCursor)
        send_btn.clicked.connect(self.send_message)
        input_row.addWidget(send_btn)
        layout.addLayout(input_row)

        hint = QLabel('Tip: The assistant will auto-run commands when it sees JSON in the reply.')
        hint.setWordWrap(True)
        hint.setStyleSheet('color: #7f8da7;')
        layout.addWidget(hint)
        layout.addStretch()

        return panel

    def create_visualization_panel(self) -> QWidget:
        panel = QFrame()
        panel.setFrameShape(QFrame.StyledPanel)
        panel.setStyleSheet('background-color: #101217; color: #fdfdfd;')
        layout = QVBoxLayout(panel)

        title = QLabel('🦾 Robot View')
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.robot_view = Robot3DView()
        layout.addWidget(self.robot_view)

        caption = QLabel('Live joint visualization (not RViz)')
        caption.setAlignment(Qt.AlignCenter)
        caption.setStyleSheet('color: #9ca6bb;')
        layout.addWidget(caption)

        return panel

    def create_status_panel(self) -> QWidget:
        panel = QFrame()
        panel.setFrameShape(QFrame.StyledPanel)
        panel.setStyleSheet('background-color: #1b1f24; color: #fdfdfd;')
        layout = QVBoxLayout(panel)

        title = QLabel('📊 Robot Status')
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        status_group = QGroupBox('Current State')
        status_layout = QVBoxLayout()
        self.status_label = QLabel('Status: Initializing...')
        self.status_label.setWordWrap(True)
        status_layout.addWidget(self.status_label)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        joints_group = QGroupBox('Joint Positions (deg)')
        joints_layout = QVBoxLayout()
        self.joints_display = QTextEdit()
        self.joints_display.setReadOnly(True)
        self.joints_display.setMaximumHeight(220)
        joints_layout.addWidget(self.joints_display)
        joints_group.setLayout(joints_layout)
        layout.addWidget(joints_group)

        log_group = QGroupBox('Activity Log')
        log_layout = QVBoxLayout()
        self.activity_log = QTextEdit()
        self.activity_log.setReadOnly(True)
        log_layout.addWidget(self.activity_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        pose_group = self.create_pose_editor_group()
        layout.addWidget(pose_group)
        layout.addStretch()

        return panel

    def create_pose_editor_group(self) -> QGroupBox:
        group = QGroupBox('Pose Editor (degrees/mm)')
        layout = QVBoxLayout()
        grid = QGridLayout()

        config = self.robot_view.get_pose_config_deg()
        self.box_joint_spins: Dict[str, QDoubleSpinBox] = {}
        self.patient_joint_spins: Dict[str, QDoubleSpinBox] = {}

        def spin(minimum: float, maximum: float, value: float, step: float = 1.0) -> QDoubleSpinBox:
            widget = QDoubleSpinBox()
            widget.setRange(minimum, maximum)
            widget.setDecimals(2)
            widget.setSingleStep(step)
            widget.setValue(value)
            return widget

        grid.addWidget(QLabel('Box joint1'), 0, 0)
        self.box_joint_spins['joint1'] = spin(-180, 180, config['box_pose_deg']['joint1'])
        grid.addWidget(self.box_joint_spins['joint1'], 0, 1)

        grid.addWidget(QLabel('Box joint2'), 1, 0)
        self.box_joint_spins['joint2'] = spin(-180, 180, config['box_pose_deg']['joint2'])
        grid.addWidget(self.box_joint_spins['joint2'], 1, 1)

        grid.addWidget(QLabel('Box joint3'), 2, 0)
        self.box_joint_spins['joint3'] = spin(-180, 180, config['box_pose_deg']['joint3'])
        grid.addWidget(self.box_joint_spins['joint3'], 2, 1)

        grid.addWidget(QLabel('Box X'), 0, 2)
        self.box_pos_x = spin(-400, 0, config['box_position'][0], 1.0)
        grid.addWidget(self.box_pos_x, 0, 3)
        grid.addWidget(QLabel('Box Y'), 1, 2)
        self.box_pos_y = spin(-200, 50, config['box_position'][1], 1.0)
        grid.addWidget(self.box_pos_y, 1, 3)

        grid.addWidget(QLabel('Patient joint1'), 3, 0)
        self.patient_joint_spins['joint1'] = spin(-180, 180, config['patient_pose_deg']['joint1'])
        grid.addWidget(self.patient_joint_spins['joint1'], 3, 1)

        grid.addWidget(QLabel('Patient joint2'), 4, 0)
        self.patient_joint_spins['joint2'] = spin(-180, 180, config['patient_pose_deg']['joint2'])
        grid.addWidget(self.patient_joint_spins['joint2'], 4, 1)

        grid.addWidget(QLabel('Patient joint3'), 5, 0)
        self.patient_joint_spins['joint3'] = spin(-180, 180, config['patient_pose_deg']['joint3'])
        grid.addWidget(self.patient_joint_spins['joint3'], 5, 1)

        grid.addWidget(QLabel('Delivery X'), 3, 2)
        self.delivery_pos_x = spin(50, 400, config['delivery_position'][0], 1.0)
        grid.addWidget(self.delivery_pos_x, 3, 3)
        grid.addWidget(QLabel('Delivery Y'), 4, 2)
        self.delivery_pos_y = spin(-200, 50, config['delivery_position'][1], 1.0)
        grid.addWidget(self.delivery_pos_y, 4, 3)

        layout.addLayout(grid)

        button_row = QHBoxLayout()
        apply_btn = QPushButton('Apply (Preview Only)')
        apply_btn.clicked.connect(self.apply_pose_edits)
        button_row.addWidget(apply_btn)

        coord_btn = QPushButton('Log Coordinates')
        coord_btn.clicked.connect(self.log_pose_coordinates)
        button_row.addWidget(coord_btn)

        save_btn = QPushButton('Save As Default')
        save_btn.clicked.connect(self.save_pose_defaults)
        button_row.addWidget(save_btn)

        reset_btn = QPushButton('Reset Defaults')
        reset_btn.clicked.connect(self.reset_pose_defaults)
        button_row.addWidget(reset_btn)

        layout.addLayout(button_row)

        hint = QLabel('Use Apply to preview, then Save As Default once satisfied. Coordinates appear in the Activity Log.')
        hint.setWordWrap(True)
        layout.addWidget(hint)

        group.setLayout(layout)
        return group

    def send_message(self) -> None:
        message = self.message_input.text().strip()
        if not message:
            return

        timestamp = datetime.now().strftime('%H:%M:%S')
        self.chat_display.append(f'<p style="color:#4a90e2;"><b>[{timestamp}] You:</b></p>')
        self.chat_display.append(f'<p style="color:#ffffff;">{message}</p>')
        self.chat_display.append('<hr>')
        self.chat_display.verticalScrollBar().setValue(self.chat_display.verticalScrollBar().maximum())

        self.message_input.clear()
        self.log_activity(f'User: {message}')
        if self._handle_confirmation_reply(message):
            return
        self.ros_node.send_user_query(message)

        self.chat_thread = ChatThread(self.chatbot, message)
        self.chat_thread.response_ready.connect(self.display_response)
        self.chat_thread.start()

    def display_response(self, response: str) -> None:
        command_data, raw_json = self._extract_command(response)
        clean_response = response
        if raw_json:
            clean_response = response.replace(raw_json, '').strip()

        paragraphs = [clean_response] if clean_response else []
        if command_data:
            action = command_data.get('action')
            if self._needs_confirmation(action):
                confirm_prompt = self._set_pending_command(command_data)
                if confirm_prompt:
                    paragraphs.append(confirm_prompt)
            else:
                self._execute_robot_action(command_data)

        if not paragraphs:
            paragraphs = ['(Assistant sent an empty reply.)']
        self._append_assistant_block(paragraphs)

    @staticmethod
    def _extract_command(text: str) -> Tuple[Optional[Dict[str, str]], Optional[str]]:
        match = re.search(r'\{.*?\}', text, re.DOTALL)
        if not match:
            return None, None
        try:
            data = json.loads(match.group(0))
            if isinstance(data, dict):
                return data, match.group(0)
        except json.JSONDecodeError:
            return None, None
        return None, None

    def _append_assistant_block(self, paragraphs: list[str]) -> None:
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.chat_display.append(f'<p style="color:#50c878;"><b>[{timestamp}] AI Assistant:</b></p>')
        for paragraph in paragraphs:
            if paragraph:
                self.chat_display.append(f'<p style="color:#ffffff;">{paragraph}</p>')
        self.chat_display.append('<hr>')
        self.chat_display.verticalScrollBar().setValue(self.chat_display.verticalScrollBar().maximum())
        if paragraphs:
            self.log_activity(f'AI: {paragraphs[0][:80]}')

    @staticmethod
    def _needs_confirmation(action: Optional[str]) -> bool:
        return action in {'pick', 'deliver'}

    def _set_pending_command(self, command_data: Dict[str, str]) -> str:
        action = command_data.get('action', '') or ''
        item = command_data.get('item', 'medicine') or 'medicine'
        if self.pending_robot_command:
            self.log_activity('Replacing previous pending robot request.')
        self.pending_robot_command = {'action': action, 'item': item}
        if action == 'deliver':
            prompt = f'I can deliver {item} to the patient. Please reply with yes to proceed or no to cancel.'
        else:
            prompt = f'I can prepare {item} now. Confirm with yes to continue or no to cancel.'
        self.log_activity(f'Awaiting confirmation for {action or "command"} ({item}).')
        return prompt

    def _execute_robot_action(self, command_data: Dict[str, str]) -> None:
        action = command_data.get('action')
        item = command_data.get('item', 'medicine')
        if action == 'pick':
            self.ros_node.send_command(f'pick_{item}')
            self.log_activity(f'🤖 Robot: Picking up {item}')
            if not self.robot_view.start_pick_and_place(item):
                self.log_activity('Animation already running, ignoring new request')
        elif action == 'deliver':
            self.ros_node.send_command('deliver')
            self.log_activity('🤖 Robot: Delivering medicine')
            if not self.robot_view.start_pick_and_place():
                self.log_activity('Animation already running, ignoring new request')
        elif action == 'home':
            self.ros_node.send_command('home')
            self.log_activity('🤖 Robot: Returning to docking station')

    def _handle_confirmation_reply(self, message: str) -> bool:
        if not self.pending_robot_command:
            return False
        lowered = message.strip().lower()
        command_copy = self.pending_robot_command.copy()
        if self._is_affirmative(lowered):
            self.pending_robot_command = None
            summary = self._describe_command(command_copy)
            self._append_assistant_block([f'Thanks for confirming. I will {summary} now.'])
            self._execute_robot_action(command_copy)
        elif self._is_negative(lowered):
            self.pending_robot_command = None
            self._append_assistant_block(['Understood, I canceled that request.'])
            self.log_activity('Pending robot action canceled by user.')
        else:
            self._append_assistant_block(['Please reply with yes/confirm to proceed or no/cancel to stop that action.'])
        return True

    @staticmethod
    def _is_affirmative(text: str) -> bool:
        normalized = text.strip().lower()
        words = set(re.split(r'\W+', normalized))
        single_tokens = {'yes', 'y', 'yeah', 'yep', 'sure', 'ok', 'okay'}
        if words.intersection(single_tokens):
            return True
        phrases = ('confirm', 'proceed', 'go ahead', 'do it', 'please do')
        return any(phrase in normalized for phrase in phrases)

    @staticmethod
    def _is_negative(text: str) -> bool:
        normalized = text.strip().lower()
        words = set(re.split(r'\W+', normalized))
        single_tokens = {'no', 'n', 'nope'}
        if words.intersection(single_tokens):
            return True
        phrases = ('cancel', 'stop', 'not now', 'later', 'hold on', 'maybe later')
        return any(phrase in normalized for phrase in phrases)

    @staticmethod
    def _describe_command(command_data: Dict[str, str]) -> str:
        action = command_data.get('action')
        item = command_data.get('item', 'the medicine')
        if action == 'deliver':
            return f'deliver {item} to the patient'
        if action == 'home':
            return 'return the arm to its dock'
        return f'hand over {item}'

    def _gather_pose_inputs(self) -> Tuple[Dict[str, float], Dict[str, float], tuple[float, float], tuple[float, float]]:
        box_pose = {joint: spin.value() for joint, spin in self.box_joint_spins.items()}
        patient_pose = {joint: spin.value() for joint, spin in self.patient_joint_spins.items()}
        box_pos = (self.box_pos_x.value(), self.box_pos_y.value())
        delivery_pos = (self.delivery_pos_x.value(), self.delivery_pos_y.value())
        return box_pose, patient_pose, box_pos, delivery_pos

    def apply_pose_edits(self) -> None:
        box_pose, patient_pose, box_pos, delivery_pos = self._gather_pose_inputs()
        self.robot_view.update_pose_config(box_pose, patient_pose, box_pos, delivery_pos, save=False)
        self.robot_view.start_pick_and_place(self.robot_view.current_item_label)
        self.log_activity('Pose adjustment applied for preview. Click Save if satisfied.')

    def log_pose_coordinates(self) -> None:
        box_pose, patient_pose, box_pos, delivery_pos = self._gather_pose_inputs()
        box_xy = self.robot_view.compute_end_effector(box_pose)
        patient_xy = self.robot_view.compute_end_effector(patient_pose)
        self.log_activity(
            'Box pose → %.1f, %.1f | Patient pose → %.1f, %.1f | Box pos: %.1f, %.1f | Delivery pos: %.1f, %.1f'
            % (box_xy[0], box_xy[1], patient_xy[0], patient_xy[1], box_pos[0], box_pos[1], delivery_pos[0], delivery_pos[1])
        )

    def save_pose_defaults(self) -> None:
        box_pose, patient_pose, box_pos, delivery_pos = self._gather_pose_inputs()
        self.robot_view.update_pose_config(box_pose, patient_pose, box_pos, delivery_pos, save=True)
        self.robot_view.start_pick_and_place(self.robot_view.current_item_label)
        self.log_activity('Pose configuration saved to ~/.med_robot_pose.json')

    def reset_pose_defaults(self) -> None:
        self.robot_view.reset_pose_defaults()
        config = self.robot_view.get_pose_config_deg()
        for joint, spin in self.box_joint_spins.items():
            spin.setValue(config['box_pose_deg'][joint])
        for joint, spin in self.patient_joint_spins.items():
            spin.setValue(config['patient_pose_deg'][joint])
        self.box_pos_x.setValue(config['box_position'][0])
        self.box_pos_y.setValue(config['box_position'][1])
        self.delivery_pos_x.setValue(config['delivery_position'][0])
        self.delivery_pos_y.setValue(config['delivery_position'][1])
        self.robot_view.start_pick_and_place(self.robot_view.current_item_label)
        self.log_activity('Pose configuration reset to built-in defaults.')

    def update_status(self) -> None:
        status = self.ros_node.current_status or 'Idle'
        self.status_label.setText(f'Status: {status}')

        if self.ros_node.joint_positions:
            lines = []
            for name, value in self.ros_node.joint_positions.items():
                deg = math.degrees(value)
                lines.append(f'{name}: {deg:.1f}°')
            self.joints_display.setText('\n'.join(lines))
            self.robot_view.update_joints(self.ros_node.joint_positions)

        if self.ros_node.latest_ai_response and self.ros_node.latest_ai_response != self.last_ai_status:
            self.log_activity(f'ROS AI: {self.ros_node.latest_ai_response}')
            self.last_ai_status = self.ros_node.latest_ai_response

    def log_activity(self, text: str) -> None:
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.activity_log.append(f'[{timestamp}] {text}')
        self.activity_log.verticalScrollBar().setValue(self.activity_log.verticalScrollBar().maximum())

    def spin_ros(self) -> None:
        rclpy.spin_once(self.ros_node, timeout_sec=0.01)

    def shutdown(self) -> None:
        if self._shutting_down:
            return
        self._shutting_down = True
        for timer in (self.ros_timer, self.status_timer):
            if timer.isActive():
                timer.stop()
        if self.chat_thread and self.chat_thread.isRunning():
            self.chat_thread.quit()
            self.chat_thread.wait(500)
        if self.ros_node is not None:
            self.ros_node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

    def closeEvent(self, event) -> None:  # noqa: N802
        self.shutdown()
        super().closeEvent(event)


def main() -> None:
    app = QApplication(sys.argv)
    window = MedicalRobotGUI()
    window.show()
    exit_code = app.exec_()
    window.shutdown()
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
