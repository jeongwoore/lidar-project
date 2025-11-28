import sys
import pymysql
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QLabel
import roslibpy

class TurtleSubscriberGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TurtleSim Pose Subscriber")
        self.setGeometry(200, 200, 300, 260)

        # 라벨
        self.label = QLabel("Press 'Subscribe' to get pose", self)

        # 방향키 버튼
        self.btn_up = QPushButton('↑')
        self.btn_left = QPushButton('←')
        self.btn_down = QPushButton('↓')
        self.btn_right = QPushButton('→')

        for btn in [self.btn_up, self.btn_down, self.btn_left, self.btn_right]:
            btn.setFixedSize(60, 60)

        # ↑ 버튼 수평 가운데
        hbox_up = QHBoxLayout()
        hbox_up.addStretch(1)
        hbox_up.addWidget(self.btn_up)
        hbox_up.addStretch(1)

        # ← ↓ → 버튼 수평 가운데
        hbox_down = QHBoxLayout()
        hbox_down.addStretch(1)
        hbox_down.addWidget(self.btn_left)
        hbox_down.addWidget(self.btn_down)
        hbox_down.addWidget(self.btn_right)
        hbox_down.addStretch(1)

        # 구독 버튼
        self.btn_subscribe = QPushButton("Subscribe /turtle1/pose")
        self.btn_subscribe.clicked.connect(self.start_subscription)

        # Reset 버튼
        self.btn_reset = QPushButton("Reset Turtle")
        self.btn_reset.clicked.connect(self.reset_turtle)

        # Save Pose 버튼
        self.btn_save = QPushButton("Save Pose to DB")
        self.btn_save.clicked.connect(self.save_pose_to_db)

        # 전체 레이아웃 (위치 조정 가능)
        vbox = QVBoxLayout()
        vbox.addLayout(hbox_up)
        vbox.addLayout(hbox_down)
        vbox.addWidget(self.label)
        vbox.addWidget(self.btn_subscribe)
        vbox.addWidget(self.btn_reset)
        vbox.addWidget(self.btn_save)
        self.setLayout(vbox)

        # ROS 연결
        self.client = roslibpy.Ros(host='localhost', port=9090)
        self.client.run()
        self.subscriber = None

        # 이동 publisher
        self.publisher = roslibpy.Topic(self.client, '/turtle1/cmd_vel', 'geometry_msgs/Twist')

        # 버튼 이벤트
        self.btn_up.clicked.connect(lambda: self.move_turtle(1.0, 0.0))
        self.btn_down.clicked.connect(lambda: self.move_turtle(-1.0, 0.0))
        self.btn_left.clicked.connect(lambda: self.move_turtle(0.0, 1.0))
        self.btn_right.clicked.connect(lambda: self.move_turtle(0.0, -1.0))

        # 현재 pose 저장용 변수
        self.current_pose = None

    def start_subscription(self):
        if self.subscriber is None:
            self.subscriber = roslibpy.Topic(self.client, '/turtle1/pose', 'turtlesim/Pose')
            self.subscriber.subscribe(self.callback)
            self.label.setText("Subscribed! Waiting for pose messages...")

    def callback(self, message):
        x = message['x']
        y = message['y']
        theta = message['theta']

        # 현재 pose 저장
        self.current_pose = (x, y, theta)

        self.label.setText(f"x: {x:.2f}, y: {y:.2f}, θ: {theta:.2f}")

    def move_turtle(self, linear_x=0.0, angular_z=0.0):
        msg = roslibpy.Message({
            'linear': {'x': linear_x, 'y': 0.0, 'z': 0.0},
            'angular': {'x': 0.0, 'y': 0.0, 'z': angular_z}
        })
        self.publisher.publish(msg)

    # ---------------------------
    # RESET 기능 추가
    # ---------------------------
    def reset_turtle(self):
        service = roslibpy.Service(self.client, '/reset', 'std_srvs/Empty')
        request = roslibpy.ServiceRequest({})
        service.call(request)
        self.label.setText("Turtle Reset!")

    # ---------------------------
    # DB SAVE 기능 추가
    # ---------------------------
    def save_pose_to_db(self):
        if self.current_pose is None:
            self.label.setText("No pose data yet!")
            return

        x, y, theta = self.current_pose

        try:
            conn = pymysql.connect(
                host='localhost',
                user='rosuser',   
                password='0904',
                database='rosdb',
                charset='utf8mb4'
            )
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO turtlepos (x, y, theta) VALUES (%s, %s, %s)",
                (x, y, theta)
            )
            conn.commit()
            conn.close()

            self.label.setText("Pose Saved!")

        except Exception as e:
            self.label.setText(f"DB Error: {e}")

    def closeEvent(self, event):
        if self.subscriber:
            self.subscriber.unsubscribe()
        self.client.terminate()
        event.accept()


def main():
    app = QApplication(sys.argv)
    gui = TurtleSubscriberGUI()
    gui.show()
    sys.exit(app.exec_()) 


if __name__ == '__main__':
    main()
