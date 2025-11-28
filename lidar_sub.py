import roslibpy
import pymysql
import json
from datetime import datetime
import math


ros = roslibpy.Ros(host='172.26.53.120', port=9090)
ros.run()
print("ROSBridge 연결 상태:", ros.is_connected)

listener = roslibpy.Topic(ros, '/scan', 'sensor_msgs/LaserScan')

# cmd_vel 퍼블리셔
cmd_vel_pub = roslibpy.Topic(ros, '/turtle1/cmd_vel', 'geometry_msgs/Twist')
cmd_vel_pub.advertise()



db = pymysql.connect(
    host="localhost",
    user="root",
    password="tjwjddn0904@",
    database="lidarsystem",
    charset="utf8mb4"
)
cursor = db.cursor()
print("MySQL 연결 완료")


def get_valid_min(ranges, start_idx, end_idx):
    """0값을 무시하고 유효한 거리 최소값 반환"""
    valid = [r for r in ranges[start_idx:end_idx+1] if r > 0.1]
    return min(valid) if valid else float('inf')


def lidar_callback(message):
    ranges = message['ranges']
    angle_min = message['angle_min']
    angle_increment = message['angle_increment']

    
    def angle_to_index(angle):
        return int(round((angle - angle_min) / angle_increment))

    # front/left/right 인덱스
    FRONT_ANGLE = 0
    LEFT_ANGLE  = math.radians(90)
    RIGHT_ANGLE = math.radians(-90)

    front_idx = angle_to_index(FRONT_ANGLE)
    left_idx  = angle_to_index(LEFT_ANGLE)
    right_idx = angle_to_index(RIGHT_ANGLE)

    # ±10도 범위
    idx_range = int(round(math.radians(10)/angle_increment))

    front = get_valid_min(ranges, front_idx - idx_range, front_idx + idx_range)
    left  = get_valid_min(ranges, left_idx  - idx_range, left_idx  + idx_range)
    right = get_valid_min(ranges, right_idx - idx_range, right_idx + idx_range)

    # 행동 결정
    FRONT_THRESHOLD = 4.5
    SIDE_THRESHOLD  = 3.0

    if front < FRONT_THRESHOLD:
        if left > right:
            action = "좌회전"
        else:
            action = "우회전"
    elif front >= FRONT_THRESHOLD and left > SIDE_THRESHOLD and right > SIDE_THRESHOLD:
        action = "직진"
    else:
        action = "정지"

    print(f"Action: {action} | front={front:.2f}, left={left:.2f}, right={right:.2f}")

    twist = {
        'linear': {'x': 0.0, 'y': 0.0, 'z': 0.0},
        'angular': {'x': 0.0, 'y': 0.0, 'z': 0.0}
    }

    if action == "직진":
        twist['linear']['x'] = 2.0
    elif action == "좌회전":
        twist['angular']['z'] = 1.0
    elif action == "우회전":
        twist['angular']['z'] = -1.0

    cmd_vel_pub.publish(roslibpy.Message(twist))

    sql = """
        INSERT INTO lidardata (ranges, `when`, action)
        VALUES (%s, %s, %s)
    """
    cursor.execute(sql, (
        json.dumps(ranges),
        datetime.now(),
        action
    ))
    db.commit()
    print(" DB 저장 완료 | point_count =", len(ranges))


listener.subscribe(lidar_callback)

try:
    print("Subscriber 실행 중... Ctrl+C로 종료")
    while True:
        pass

except KeyboardInterrupt:
    print("사용자 종료")

finally:
    listener.unsubscribe()
    cmd_vel_pub.unadvertise()
    ros.terminate()
    db.close()
    print("ROS & DB 연결 종료")
