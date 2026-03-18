# Localization and Mapping (ROS 2 Humble + Gazebo Harmonic)

## 📌 Overview

This repository contains a **learning-oriented implementation** of localization and mapping concepts using **ROS 2 Humble** and **Gazebo Harmonic**.

It is based on my understanding while following the course:
👉 [Self Driving and ROS2 - Learn by Doing! Map & Localization (Udemy)](https://www.udemy.com/course/self-driving-and-ros-2-learn-by-doing-map-localization)

> ⚠️ **Disclaimer**
> This repository is **not a reproduction of the course** and does not claim ownership of any course material.
> It is intended as a **supplementary reference** for learners who may run into practical issues while following the course.

---

## 🎯 Purpose of This Repo

* Document how I approached learning **SLAM concepts** using this setup
* Share a working configuration using:

  * ROS 2 Humble
  * Gazebo Harmonic (instead of Ignition Gazebo 6)
* Reduce some common setup friction (e.g., joystick dependency)

---

## 🔧 Key Differences from the Course

### 1. Keyboard Control Instead of Joystick

* Replaced joystick input with keyboard teleoperation (`key_teleop`)
* This was a simpler setup for my use case

---

### 2. ROS 2 Humble + Gazebo Harmonic Adaptation

The course uses a different Gazebo setup. This repository reflects what worked for me with Harmonic:

* **Topic Bridging**

  * Implemented using `ros_gz_bridge`

* **Controller Changes**

  * The original `ros2_control` setup did not work in my environment
  * Instead, I used:

    * Differential drive plugin (in URDF)
    * Joint state publisher plugin (for RViz visualization)

---

### 3. Simplified Launch Flow

A custom launch file is included:

```bash
simulated_robot.launch.xml
```

* Located in: `bumperbot_bringup`
* Purpose:

  * Avoid dependencies on earlier course setups
  * Provide a direct way to run the simulation and follow along

---

## ⚠️ Known Limitations

### Speed & Separation Monitoring Issue

* Feature: Slowing down near obstacles
* Status: ❌ Not working as expected

**Possible reason:**

* `key_teleop` velocities pass through `twist_mux` but are not being modified correctly

> This could be a limitation of this setup or an issue in my implementation.

---

## 📚 Scope of This Repository

* Covers **selected parts of the course** relevant to SLAM
* Does **not aim to replicate the full course**
* Skips:

  * Some sections
  * C++ implementations (not required for my use case)

---

## 🙏 Acknowledgment

* Credit to the course instructor for the explanations and structure
* Notes and implementations here reflect my personal understanding while learning

---

## 🚀 Getting Started (High-Level)

```bash
# Clone repo
git clone https://github.com/vigyannveshi/localization_mapping_ROS2-Humble_Gazebo-Harmonic.git

# Open workspace
cd localization_mapping/bumperbot_ws

# Build workspace
colcon build

# Source workspace
source install/setup.bash

# Launch simulation (main)
ros2 launch bumperbot_bringup simulated_robot.launch.xml
```

---

## 🧭 Who Is This For?

This may be useful if:

* You are learning **localization and mapping (SLAM)** in ROS 2
* You are using:

  * ROS 2 Humble
  * Gazebo Harmonic
* You prefer not to set up a joystick
* You run into setup or compatibility issues while following the course

---

## 🎯 Intent of This Repository

* Share one possible way to work through the course
* Document issues I encountered and how I approached them
* Help others who might be stuck in a similar situation

---

## 🤝 Contributions

If you:

* Identify issues
* Have alternative approaches
* Improve compatibility

Feel free to open an issue or PR.