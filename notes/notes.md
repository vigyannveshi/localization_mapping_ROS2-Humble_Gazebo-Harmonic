### **ROSDEP:**
It is a system dependency resolver for ROS packages. It reads the package.xml files in your workspace and installs the required non-ROS dependencies using the system package manager (e.g., apt on Ubuntu).

* installing:
```
sudo apt update
sudo apt install python3-rosdep
```

* initialization (once per system)
```
sudo rosdep init
```

* update
```
rosdep update
```

* verify installation/checking
```
rosdep --version
```

* typical usage
```
rosdep install --from-paths src --ignore-src -r -y
```

* installing topic-tools
```
sudo apt install ros-humble-topic-tools
```

* installing twist-mux
```
sudo apt install ros-humble-twist-mux
```

Note: 
* in twist_mux config files the ros__parameters is with two underscores
* Max priority in twist_mux --> 255
* getting list of actions: ros2 action list


### Installing nav2-rviz-plugins
`sudo apt install ros-humble-nav2-rviz-plugins`