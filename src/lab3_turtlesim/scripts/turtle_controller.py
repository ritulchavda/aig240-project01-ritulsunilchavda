#!/usr/bin/env python3

import rospy
import sys
import termios
import tty
from geometry_msgs.msg import Twist
from pynput import keyboard

LINEAR_SPEED = 2.0
ANGULAR_SPEED = 2.0

pressed_keys = set()
settings = None

def on_press(key):
    try:
        pressed_keys.add(key.char)
    except AttributeError:
        pass

def on_release(key):
    try:
        pressed_keys.discard(key.char)
    except AttributeError:
        pass

def get_key():
    return sys.stdin.read(1)

def compute_twist():
    twist = Twist()

    if 'w' in pressed_keys and 's' not in pressed_keys:
        twist.linear.x = LINEAR_SPEED
    elif 's' in pressed_keys and 'w' not in pressed_keys:
        twist.linear.x = -LINEAR_SPEED

    if 'a' in pressed_keys and 'd' not in pressed_keys:
        twist.angular.z = ANGULAR_SPEED
    elif 'd' in pressed_keys and 'a' not in pressed_keys:
        twist.angular.z = -ANGULAR_SPEED

    if len(pressed_keys) == 1:
        k = next(iter(pressed_keys))
        if k == 'q':
            twist.linear.x = LINEAR_SPEED
            twist.angular.z = ANGULAR_SPEED
        elif k == 'e':
            twist.linear.x = LINEAR_SPEED
            twist.angular.z = -ANGULAR_SPEED
        elif k == 'z':
            twist.linear.x = -LINEAR_SPEED
            twist.angular.z = ANGULAR_SPEED
        elif k == 'c':
            twist.linear.x = -LINEAR_SPEED
            twist.angular.z = -ANGULAR_SPEED

    return twist

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: rosrun lab3_turtlesim turtle_controller.py turtle_name")
        sys.exit(1)

    turtle_name = sys.argv[1]

    # >>>>>> AI Usage for twist library code (ChatGPT)
    rospy.init_node('turtle_controller', anonymous=True)
    pub = rospy.Publisher(f'/{turtle_name}/cmd_vel', Twist, queue_size=10)
    # >>>>>> End Usage

    rospy.loginfo(f"Controlling turtle: {turtle_name}")
    rospy.loginfo("WASD = move | QEZC = diagonal | release = stop")
    
    # >>>>>> AI Usage for disabling terminal echo
    # ----- Disable terminal echo -----
    settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())
    # >>>>>> End Usage

    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()

    rate = rospy.Rate(20)

    try:
        while not rospy.is_shutdown():
            key = get_key()
            twist = compute_twist()
            pub.publish(twist)

    except rospy.ROSInterruptException:
        pass

    finally:
        pub.publish(Twist())  # Stop the turtle when exiting
        listener.stop()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)

