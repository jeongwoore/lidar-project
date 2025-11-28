import pandas as pd
import pymysql
import ast

# MySQL 연결
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="tjwjddn0904@",
    database="lidarsystem",
    charset="utf8mb4"
)

df = pd.read_sql("SELECT * FROM lidardata", conn)
conn.close()

# 360개 칼럼 이름
lidar_cols = [f'dist_{i}' for i in range(360)]

# 문자열 리스트 안전하게 파싱 + 길이 360으로 맞춤
def safe_parse(x):
    try:
        lst = ast.literal_eval(x)  # 문자열 -> 리스트
        # 부족하면 0으로 채우고, 초과하면 자르기
        if len(lst) < 360:
            lst += [0]*(360 - len(lst))
        return lst[:360]
    except:
        return [0]*360  # 예외 시 0으로 채움

# DataFrame으로 변환
ranges_df = pd.DataFrame(df['ranges'].apply(safe_parse).tolist(), columns=lidar_cols)

# 액션 컬럼과 합치기
final_df = pd.concat([ranges_df, df['action']], axis=1)

# NumPy 배열로 변환 가능
data_np = final_df.to_numpy()

# 확인
print(final_df.head())
print(final_df.shape)   # (데이터 개수, 361)