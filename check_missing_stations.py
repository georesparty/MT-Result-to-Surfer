import pandas as pd

# 读取L1.csv中的所有台站
df_stations = pd.read_csv('L1.csv')
csv_stations = set(df_stations['Station'].str.replace('17-', '').tolist())
print(f"L1.csv中的台站数: {len(csv_stations)}")

# 读取L1_TM_Output.txt中的所有台站
tm_stations = set()
with open('L1_TM_Output.txt', 'r', encoding='utf-8') as f:
    for line in f:
        if line.strip().startswith('Data for station:'):
            station = line.split(':')[1].strip()
            tm_stations.add(station)

print(f"L1_TM_Output.txt中的台站数: {len(tm_stations)}")

# 找出缺失的台站
missing_stations = csv_stations - tm_stations
print(f"\n缺失的台站数: {len(missing_stations)}")

if missing_stations:
    print("\n缺失的台站列表:")
    missing_list = sorted(list(missing_stations))
    for i, station in enumerate(missing_list, 1):
        print(f"{i:3d}. {station}")
    
    # 检查这些台站在L1.csv中的信息
    print("\n\n缺失台站的详细信息:")
    for station in sorted(missing_list)[:10]:  # 只显示前10个
        full_name = '17-' + station
        info = df_stations[df_stations['Station'] == full_name]
        if not info.empty:
            print(f"{station}: Lat={info['Lat'].values[0]:.6f}, "
                  f"Long={info['Long'].values[0]:.6f}, "
                  f"Profile_Dist={info['Profile_Dist'].values[0]:.6f}")
