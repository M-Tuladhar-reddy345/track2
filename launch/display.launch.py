from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess,RegisterEventHandler
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.event_handlers import OnProcessStart
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import os


def generate_launch_description():
    use_sim_time = True
    pkg_share = FindPackageShare("arn_v2").find("arn_v2")

    urdf_file = os.path.join(pkg_share, "description", "allinone.urdf.xacro")
    world_file = os.path.join(pkg_share, "worlds", "grading_world.sdf")
    gazebo_bridge_file = os.path.join(pkg_share, "config", "gazebo_bridge.yaml")
    robot_description = {'robot_description': Command(['xacro ', urdf_file])}
    slam_params = os.path.join(pkg_share, "config", "mapper_params_online_async.yaml")

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            ])
        ),
        launch_arguments={'gz_args': '-r ' + world_file}.items()
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        
        parameters=[
            robot_description,
            {'use_sim_time': use_sim_time},
            {'use_ros2_control': True}
            ]
    )

    slam =IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('slam_toolbox'),
                'launch',
                'online_async_launch.py'
            ])
        ),
        launch_arguments={'params_file': slam_params, 'use_sim_time': 'true'}.items()
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        
        executable="create",
        arguments=['-topic', '/robot_description'],
        output="screen"
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{'config_file': gazebo_bridge_file}],
        output="screen"
    )
 
    rviz = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        
        parameters=[{'use_sim_time': True}]
        )
    

    # tricycle_spawner = Node(
    #     package="controller_manager",
    #     executable="spawner",
    #     arguments=["tricycle_cont"],
    # )

    # diff_drive_spawner = Node(
    #     package="controller_manager",
    #     executable="spawner",
    #     arguments=["diff_cont"],
    # )

    # joint_broad_spawner = Node(
    #     package="controller_manager",
    #     executable="spawner",
    #     arguments=["joint_broad"],
    # )

    # copied from ariculated robots
    # controller_params_file = os.path.join(pkg_share,'config','my_controllers.yaml')

    # controller_manager = Node(
    #     package="controller_manager",
    #     executable="ros2_control_node",
    #     parameters=[controller_params_file]
    # )

    # delayed_controller_manager = TimerAction(period=5.0, actions=[controller_manager])
    
    # diff_drive_spawner = Node(
    #     package="controller_manager",
    #     executable="spawner",
    #     arguments=["diff_cont"],
    # )

    
    # joint_broad_spawner = Node(
    #     package="controller_manager",
    #     executable="spawner",
    #     arguments=["joint_broad"],
    # )
    # Odom_to_tf = Node(
    #     package="arn_v2",
    #     executable="odomMtoTF",
    #     parameters=[{"topic":"/tricycle_cont/odom"}]
    
    # )
    # stamp_to_unstamp = Node(
    #     package="arn_v2",
    #     executable="stampToUnstamped",
    #     parameters=[{
    #         "from":"/tricycle_cont/cmd_vel",
    #         "to":"/tricycle_cont/cmd_vel_unstamped",
    #                  }]
    
    # )
    

    # twist_mux_params = os.path.join(pkg_share,'config','twist_mux.yaml')
    # twist_mux = Node(
    #         package="twist_mux",
    #         executable="twist_mux",
    #         parameters=[twist_mux_params, {'use_sim_time': True}],
    #         remappings=[('/cmd_vel_out','/diff_cont/cmd_vel_unstamped')]
    #     )


    return LaunchDescription([
        gazebo,

        # 1️⃣ publish URDF
        robot_state_publisher,

        spawn_robot,   

        

       # controllers
    #    TimerAction(period=3.0, actions=[diff_drive_spawner,   joint_broad_spawner]),

        # 5️⃣ bridge
        TimerAction(period=5.0, actions=[bridge]),

        # 6️⃣ RViz LAST
        TimerAction(period=6.0, actions=[rviz]),
        TimerAction(period=7.0, actions=[slam]),
    ])

