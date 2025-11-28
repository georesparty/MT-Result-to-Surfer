import pandas as pd

df = pd.read_csv('L1_result.csv')

print('L1_result.csv 数据验证:\n')
print('列顺序:', list(df.columns))
print('\n前10行数据:')
print(df.head(10))

print('\n起点台站 G01-100A 的距离:')
print(df[df['Station'] == 'G01-100A'][['Profile_Dist', 'Station', 'Lat', 'Long']].head(3))

print('\n各台站的距离统计:')
station_dist = df.groupby('Station')[['Profile_Dist', 'Lat', 'Long']].first().reset_index()
station_dist = station_dist.sort_values('Profile_Dist')
print('\n最近的5个台站:')
print(station_dist.head(5))
print('\n最远的5个台站:')
print(station_dist.tail(5))

print(f'\n总台站数: {len(station_dist)}')
print(f'距离范围: {station_dist["Profile_Dist"].min():.4f} 到 {station_dist["Profile_Dist"].max():.4f} 公里')
