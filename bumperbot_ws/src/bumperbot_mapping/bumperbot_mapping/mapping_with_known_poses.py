#!/usr/bin/env python3

# basic imports
import rclpy
from rclpy.node import Node

# occupancy grid message
from nav_msgs.msg import OccupancyGrid, MapMetaData

# transform (to get the transform between the map and the odom frames)
from tf2_ros import Buffer, TransformListener, LookupException

# converting quaternion to euler
from tf_transformations import euler_from_quaternion

# to filter out infinite reading from the laser-scan
import math

# global variables
PRIOR_PROB = 0.5 # all cells prior is unknown (equally likely to be occupied and free)
OCC_PROB = 0.9 # considering that laser readings may be wrong/noisy we set the OCC_PROB<1
FREE_PROB = 0.35 # considering that laser readings may be wrong/noisy

# class to define pose of the robot on the map
class Pose:
    def __init__(self, px = 0, py = 0):
        self.x = px
        self.y = py
        

# function to get robot-pose from transform
def coordinatesToPose(px,py,map_info:MapMetaData):
    pose = Pose()
    pose.x = round((px - map_info.origin.position.x)/map_info.resolution)
    pose.y = round((py - map_info.origin.position.y)/map_info.resolution)
    return pose


def poseOnMap(pose: Pose, map_info: MapMetaData):
    return pose.x < map_info.width and pose.x > 0 \
       and pose.y < map_info.height and pose.y > 0


def poseToCell(pose: Pose, map_info: MapMetaData):
    return map_info.width * pose.y + pose.x # since our map is a vector (not-2D, we need the array index: (y-coord of robot * width): row - number + (x-coord of robot))


def bresenham(start:Pose, end:Pose):
    line = []
    dx = end.x - start.x
    dy = end.y - start.y

    xsign = 1 if dx > 0 else -1
    ysign = 1 if dy > 0 else -1
    dx = abs(dx)
    dy = abs(dy)

    if dx > dy:
        xx = xsign
        xy = 0
        yx = 0
        yy = ysign
    else:
        tmp = dx
        dx = dy
        dy = tmp
        xx = 0
        xy = ysign
        yx = xsign
        yy = 0

    D = 2 * dy - dx
    y = 0

    for i in range(dx + 1):
        line.append(Pose(start.x + i * xx + y * yx, start.y + i * xy + y * yy))
        if D >= 0:
            y += 1
            D -= 2 * dx

        D += 2 * dy
    
    return line


def inverseSensorModel(p_robot:Pose, p_beam:Pose):
    occupancy_values = []

    # marks the free cells with value = 0 (cells inbetween robot_pose to obstacle_pose)
    line = bresenham(p_robot,p_beam)

    for pose in line[:-1]:
        occupancy_values.append((pose, FREE_PROB))

    # marks the occupied cells with value = 100 (last one, where the laser scan hits the obstacle)
    occupancy_values.append((line[-1],OCC_PROB))

    return occupancy_values

def prob2logodds(p):
    return math.log(p/(1-p))

def logodds2prob(l):
    try: 
        return 1 - (1/(1+math.exp(l)))
    except OverflowError:
        return 1.0 if l>0 else 0.0

# laser message
from sensor_msgs.msg import LaserScan

class MappingWithKnownPoses(Node):
    def __init__(self,name):
        super().__init__(name)

        # declaring the map-parameter values
        self.declare_parameter("width", 50.0)
        self.declare_parameter("height", 50.0)
        self.declare_parameter("resolution", 0.1)

        # reading the declared parameters
        width = self.get_parameter("width").value
        height = self.get_parameter("height").value
        resolution = self.get_parameter("resolution").value

        self.map_ = OccupancyGrid()
        self.map_.info.resolution = resolution
        self.map_.info.width = round(width / resolution) # no of cells in width
        self.map_.info.height = round(height / resolution) # no of cells in height

        # by default if we set origin = 0,0 --> corresponds to top right corner of the map.
        # we will set it to middle of 50x50 meters map
        self.map_.info.origin.position.x = float(-round(width / 2.0))
        self.map_.info.origin.position.y = float(-round(height / 2.0))

        # setting the reference frame w.r.t which we are publishing
        # basically it tells that we are just going to use the odometry information to localize the robot to create the map.
        self.map_.header.frame_id = "odom" # here we are doing it just based on odometry

        # initialize the field data of the occupancy grid map
        self.map_.data = [-1] * (self.map_.info.width * self.map_.info.height)

        self.probability_map_ = [prob2logodds(PRIOR_PROB)]*(self.map_.info.width * self.map_.info.height)


        # creating a ROS2 publisher which will publish this message within ros2 topics
        self.map_pub = self.create_publisher(OccupancyGrid,'map',1)

        # creating a ROS2 subscriber for the scan topic
        self.scan_sub = self.create_subscription(LaserScan,'scan',self.scan_callback,10)

        # create a timer to publish occupancy grid message to /map
        self.timer = self.create_timer(1.0, self.timer_callback)

        # create a buffer
        self.tf_buffer = Buffer()
        
        # listener needs buffer and current node.
        self.tf_listener = TransformListener(self.tf_buffer,self)

    def scan_callback(self,scan:LaserScan):
        # get the (latest) transform between the map and laser-scan if there is a transform
        try:
            # t = self.tf_buffer.lookup_transform(target_frame = self.map_.header.frame_id, 
            #                                     source_frame = "base_footprint",
            #                                     time = rclpy.time.Time())
            t = self.tf_buffer.lookup_transform(target_frame = self.map_.header.frame_id, 
                                                source_frame = scan.header.frame_id,
                                                time = rclpy.time.Time())
        except LookupException:
            self.get_logger().error("Unable to transform between frames /odom and /scan")
            return 

        # convert the transform obtained in coordinates of occupancy grid
        # converts from odom frame to map frame by shifting origin (angle is aligned between odom and map)
        robot_p = coordinatesToPose(t.transform.translation.x, t.transform.translation.y, self.map_.info) 

        # verify that the robot_p we have obtained are within the boundings of the map
        if not poseOnMap(robot_p,self.map_.info):
            self.get_logger().error("The robot is out of the map!")
            return

        # getting the orientation of robot in euler coordinates
        roll,pitch,yaw = euler_from_quaternion([t.transform.rotation.x,
                                                t.transform.rotation.y,
                                                t.transform.rotation.z,
                                                t.transform.rotation.w])

        # marking the obstacle positions on the map using the LaserScan data
        skip_rays = 1
        for i in range(0,len(scan.ranges),skip_rays):
            if math.isinf(scan.ranges[i]):
                continue

        # converting the LiDAR coordinates from POLAR to CARTESIAN COORDINATES
        # we are interested in the orientation of the laser frame w.r.t odom frame
            # getting angle laser-frame and odom-frame
            angle = scan.angle_min + (i * scan.angle_increment) + yaw

            # converting the position of obstacle from polar to cartesian coordinates
            # this is conversion from laser frame to odom frame (only angle)
            px = scan.ranges[i]*math.cos(angle)
            py = scan.ranges[i]*math.sin(angle)

            # add the translation vector to convert from laser-frame to odom-frame
            px += t.transform.translation.x
            py += t.transform.translation.y

            # converting from odom to map frame
            beam_p = coordinatesToPose(px, py, map_info = self.map_.info)

            # skip if obstacle outside the map
            if not poseOnMap(beam_p, map_info = self.map_.info):
                continue
            else:
                # using the inverse sensor model
                poses = inverseSensorModel(robot_p,beam_p)
                
                # converting the poses into corresponding cell on the map and mark it on map
                for pose,value in poses:
                    cell = poseToCell(pose, self.map_.info)
                    self.probability_map_[cell] += prob2logodds(value) - prob2logodds(PRIOR_PROB)
            
        # We were marking the current position of robot as occupied on occupancy grid
        # robot_cell = poseToCell(robot_p, self.map_.info)
        # self.map_.data[robot_cell] = 100 



    # function to publish map every second
    def timer_callback(self):
        self.map_.header.stamp = self.get_clock().now().to_msg()
        # converting the probability map into occupancy grid
        self.map_.data = [int(logodds2prob(value)*100) for value in self.probability_map_]
        self.map_pub.publish(self.map_)


def main():
    # initializing the ros2 client
    rclpy.init()

    # initialize the node
    node = MappingWithKnownPoses("mapping_with_known_poses")

    # spin the node
    rclpy.spin(node)

    # shutdown the node on termination
    node.destroy_node()
    rclpy.shutdown(node)



if __name__ == "__main__":
    main()


