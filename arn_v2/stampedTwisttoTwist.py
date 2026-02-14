import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TwistStamped, Twist


class StampedTwistToTwist(Node):
    def __init__(self):
        super().__init__("stamp_to_nomral")
        self.declare_parameter("to","/cmd_vel_unstamped")
        self.declare_parameter("from","/cmd_vel")
        fromTopic= self.get_parameter("from").value
        toTopic= self.get_parameter("to").value
        self.subscription = self.create_subscription(TwistStamped, fromTopic, self.stampedCallback, 10)

        self.cmd_publisher = self.create_publisher(Twist,toTopic, 10)
    
    def stampedCallback(self,msg):
        toMsg = Twist()
        toMsg.linear.x = msg.twist.linear.x
        toMsg.linear.y = msg.twist.linear.y
        toMsg.linear.z = msg.twist.linear.z

        toMsg.angular.x = msg.twist.angular.x
        toMsg.angular.y = msg.twist.angular.y
        toMsg.angular.z = msg.twist.angular.z

        self.cmd_publisher.publish(toMsg)





def main(args=None):
    rclpy.init(args=args)
    node = StampedTwistToTwist()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()