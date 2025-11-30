#!/usr/bin/env python3
"""
Trajectory Executor Node
Executes predefined trajectories for the robotic arm
"""
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class TrajectoryExecutor(Node):
    """
    Execute joint trajectories for the robotic arm.
    Provides methods to execute smooth multi-point trajectories.
    """
    
    def __init__(self):
        super().__init__('trajectory_executor')
        
        self.arm_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory'
        )
        
        self.get_logger().info('Trajectory Executor initialized')
    
    def execute_trajectory(self, waypoints, durations):
        """
        Execute a multi-waypoint trajectory
        
        Args:
            waypoints: List of joint position lists [[j1,j2,j3,j4], ...]
            durations: List of cumulative times in seconds [t1, t2, ...]
        """
        if not self.arm_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Arm controller not available')
            return False
        
        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory = JointTrajectory()
        goal_msg.trajectory.joint_names = ['joint1', 'joint2', 'joint3', 'joint4']
        
        for waypoint, duration in zip(waypoints, durations):
            point = JointTrajectoryPoint()
            point.positions = waypoint
            point.time_from_start = Duration(sec=int(duration), nanosec=int((duration % 1) * 1e9))
            goal_msg.trajectory.points.append(point)
        
        self.get_logger().info(f'Executing trajectory with {len(waypoints)} waypoints')
        
        future = self.arm_client.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, future)
        
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Trajectory goal rejected')
            return False
        
        self.get_logger().info('Trajectory goal accepted')
        
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        
        result = result_future.result().result
        self.get_logger().info(f'Trajectory execution result: {result.error_code}')
        
        return result.error_code == 0
    
    def execute_demo_trajectory(self):
        """Execute a demonstration trajectory"""
        waypoints = [
            [0.0, 0.0, 0.0, 0.0],      # Home
            [0.5, -0.3, 0.2, 0.0],      # Intermediate
            [1.0, -0.6, 0.4, 0.0],      # Extended
            [0.5, -0.3, 0.2, 0.0],      # Back to intermediate
            [0.0, 0.0, 0.0, 0.0],       # Home
        ]
        
        durations = [2.0, 4.0, 6.0, 8.0, 10.0]
        
        return self.execute_trajectory(waypoints, durations)


def main(args=None):
    rclpy.init(args=args)
    node = TrajectoryExecutor()
    
    # Optional: Execute demo on startup
    # node.execute_demo_trajectory()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
