from datetime import date
import matplotlib.pyplot as plt
import meteostat as ms

# 指定地點與時間範圍
Loc1 = ms.Point(34.391578461040105, 132.7883820371471) #日本廣島
Loc2 = ms.Point(34.981991073966725, 135.93873548197578) #日本京都
#START = date(2026, 1, 1)
#END = date(2026, 3, 15)

# 找附近的氣象站
stations = ms.stations.nearby(Loc1, limit=4)
stations2 = ms.stations.nearby(Loc2, limit=8)

# 篩選海拔 < 100 的氣象站
Tstat = stations2[stations2['elevation'] < 100]

print(Tstat)
