import pandas as pd
from datetime import date
import meteostat as ms
import pymssql
import ssl
import certifi

# 修正 SSL 憑證問題
ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())

# 資料庫連線設定
server = "ericdb02.database.windows.net"
user = "ericsa"
password = "Giball100"
database = "free-sql-db-eric02"

# 建立連線
conn = pymssql.connect(server=server, user=user, password=password, database=database)
cursor = conn.cursor()

# 指定地點與時間範圍 (台中西區)
POINT = ms.Point(24.161750241069935, 120.67625389154102)
START = date(2020, 1, 1)
END = date(2025, 12, 31)

# 找附近的氣象站
stations = ms.stations.nearby(POINT, limit=4)
print("附近氣象站：")
print(stations)

# 取得每日資料
ts = ms.daily(stations, START, END)
df = ts.fetch()

if df is None or df.empty:
    print("⚠️ 沒有撈到資料，請確認站點或時間範圍")
else:
    print("✅ 撈到資料筆數:", len(df))
    print("資料欄位：", df.columns)

    # 把 time 從 index 轉成欄位
    df = df.reset_index()

    # 確保只保留需要的欄位
    required_cols = ['time','temp','tmin','tmax','rhum','prcp','wspd','wpgt','pres','cldc']
    for col in required_cols:
        if col not in df.columns:
            df[col] = None

    # 建立資料表 (如果不存在)
    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='WeatherDataSimple' AND xtype='U')
    CREATE TABLE WeatherDataSimple (
        time DATE PRIMARY KEY,
        temp FLOAT,
        tmin FLOAT,
        tmax FLOAT,
        rhum FLOAT,
        prcp FLOAT,
        wspd FLOAT,
        wpgt FLOAT,
        pres FLOAT,
        cldc FLOAT
    )
    """)
    conn.commit()

    # 寫入 SQL
    for _, row in df.iterrows():
        # 把 NA 轉成 None
        values = {col: (None if pd.isna(row[col]) else row[col]) for col in required_cols}
        date_value = values['time'].date() if values['time'] is not None else None

        cursor.execute("""
            MERGE WeatherDataSimple AS target
            USING (SELECT %s AS time) AS source
            ON target.time = source.time
            WHEN MATCHED THEN
                UPDATE SET temp=%s, tmin=%s, tmax=%s, rhum=%s, prcp=%s, wspd=%s, wpgt=%s, pres=%s, cldc=%s
            WHEN NOT MATCHED THEN
                INSERT (time, temp, tmin, tmax, rhum, prcp, wspd, wpgt, pres, cldc)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """, (
            date_value, values['temp'], values['tmin'], values['tmax'], values['rhum'], values['prcp'],
            values['wspd'], values['wpgt'], values['pres'], values['cldc'],
            date_value, values['temp'], values['tmin'], values['tmax'], values['rhum'], values['prcp'],
            values['wspd'], values['wpgt'], values['pres'], values['cldc']
        ))
    conn.commit()

    print("✅ 天氣資料已成功上傳到 Azure SQL Database")

# 關閉連線
cursor.close()
conn.close()



