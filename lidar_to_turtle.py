import roslibpy
import time
import random

# ROSBridge 연결
client = roslibpy.Ros(host='172.26.53.120', port=9090)
client.run()
print('Connected to ROSBridge!')

# 거북이 속도 명령 토픽
cmd_vel = roslibpy.Topic(client, '/turtle1/cmd_vel', 'geometry_msgs/Twist')

def simulate_lidar():
    """전방, 좌, 우 거리값을 랜덤하게 생성"""
    front = random.uniform(0.2, 2.0)   # 전방 거리
    left = random.uniform(0.5, 2.0)    # 좌측 거리
    right = random.uniform(0.5, 2.0)   # 우측 거리
    return front, left, right

def control_turtle(front, left, right):
    """거리값에 따라 거북이 액션 결정"""
    linear = 0.0
    angular = 0.0

    if front < 1.3:
        if left > right:
            action = '좌회전'
            angular = 1.0
        else:
            action = '우회전'
            angular = -1.0
    else:
        action = '직진'
        linear = 1.0

    print(f'전방: {front:.2f} | 좌: {left:.2f} | 우: {right:.2f} -> {action}')

    # Twist 메시지 Publish
    cmd_vel.publish(roslibpy.Message({
        'linear': {'x': linear, 'y': 0.0, 'z': 0.0},
        'angular': {'x': 0.0, 'y': 0.0, 'z': angular}
    }))

try:
    while client.is_connected:
        front, left, right = simulate_lidar()
        control_turtle(front, left, right)
        time.sleep(1.5)
except KeyboardInterrupt:
    print("Shutting down...")
    cmd_vel.unadvertise()
    client.terminate()
