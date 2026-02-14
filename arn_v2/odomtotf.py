import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

class OdomToTf(Node):
    def __init__(self):
        super().__init__('odom_to_tf_broadcaster')
        self.broadcaster = TransformBroadcaster(self)
        self.declare_parameter("topic", "/odom")
        topic = self.get_parameter("topic").value
        self.subscription = self.create_subscription(
            Odometry, topic, self.odom_callback, 10
        )
        # self.odom_publisher = self.create_publisher(Odometry, '/odom_publisher', 10) # Optional

    def odom_callback(self, msg):
        # Create TransformStamped message
        t = TransformStamped()
        t.header.stamp = msg.header.stamp
        t.header.frame_id = "odom"
        t.child_frame_id = "base_footprint" # Or base_footprint

        # Copy position and orientation from Odometry message
        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = msg.pose.pose.position.z
        t.transform.rotation.x = msg.pose.pose.orientation.x
        t.transform.rotation.y = msg.pose.pose.orientation.y
        t.transform.rotation.z = msg.pose.pose.orientation.z
        t.transform.rotation.w = msg.pose.pose.orientation.w

        # Broadcast the transform
        self.broadcaster.sendTransform(t)

        # Optionally republish odometry message
        # self.odom_publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = OdomToTf()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()