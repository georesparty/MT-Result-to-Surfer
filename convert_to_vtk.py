import pandas as pd
import numpy as np

# 读取L1_result.csv
print("读取 L1_result.csv...")
df = pd.read_csv('L1_result.csv')
print(f"总数据行数: {len(df)}")
print(f"包含台站数: {df['Station'].nunique()}")

# 获取唯一的台站和周期组合
print("\n准备VTK数据...")

# 创建VTK文件
vtk_filename = 'L1_TM_data.vtk'

with open(vtk_filename, 'w') as f:
    # VTK文件头
    f.write("# vtk DataFile Version 3.0\n")
    f.write("MT TM Data from L1 Profile\n")
    f.write("ASCII\n")
    f.write("DATASET POLYDATA\n")
    
    # 写入点数据
    n_points = len(df)
    f.write(f"POINTS {n_points} float\n")
    
    # 使用 Profile_Dist 作为 X 坐标，lgf 作为 Y 坐标，Z=0
    for idx, row in df.iterrows():
        x = row['Profile_Dist']  # 距离（公里）
        y = row['lgf']           # lg(频率)
        z = 0.0                  # Z坐标设为0
        f.write(f"{x:.6f} {y:.6f} {z:.6f}\n")
    
    # 写入点数据属性
    f.write(f"\nPOINT_DATA {n_points}\n")
    
    # 写入台站名称（作为标量场）
    f.write("SCALARS Station_ID int 1\n")
    f.write("LOOKUP_TABLE default\n")
    # 将台站名称转换为ID
    unique_stations = df['Station'].unique()
    station_to_id = {station: idx for idx, station in enumerate(unique_stations)}
    for station in df['Station']:
        f.write(f"{station_to_id[station]}\n")
    
    # 写入obs_TM_mag
    f.write("\nSCALARS obs_TM_mag float 1\n")
    f.write("LOOKUP_TABLE default\n")
    for val in df['obs_TM_mag']:
        f.write(f"{val:.6f}\n")
    
    # 写入obs_TM_phase
    f.write("\nSCALARS obs_TM_phase float 1\n")
    f.write("LOOKUP_TABLE default\n")
    for val in df['obs_TM_phase']:
        f.write(f"{val:.6f}\n")
    
    # 写入calc_TM_mag
    f.write("\nSCALARS calc_TM_mag float 1\n")
    f.write("LOOKUP_TABLE default\n")
    for val in df['calc_TM_mag']:
        f.write(f"{val:.6f}\n")
    
    # 写入calc_TM_phase
    f.write("\nSCALARS calc_TM_phase float 1\n")
    f.write("LOOKUP_TABLE default\n")
    for val in df['calc_TM_phase']:
        f.write(f"{val:.6f}\n")
    
    # 写入Period_secs
    f.write("\nSCALARS Period_secs float 1\n")
    f.write("LOOKUP_TABLE default\n")
    for val in df['Period_secs']:
        f.write(f"{val:.6f}\n")

print(f"\n✓ VTK文件已保存: {vtk_filename}")
print(f"  点数: {n_points}")
print(f"  台站数: {len(unique_stations)}")
print(f"  坐标系统:")
print(f"    X: Profile_Dist (距离, km)")
print(f"    Y: lgf (lg(频率))")
print(f"    Z: 0.0")
print(f"\n  标量场:")
print(f"    - Station_ID (台站编号)")
print(f"    - obs_TM_mag (观测TM幅值)")
print(f"    - obs_TM_phase (观测TM相位)")
print(f"    - calc_TM_mag (计算TM幅值)")
print(f"    - calc_TM_phase (计算TM相位)")
print(f"    - Period_secs (周期)")

# 创建台站映射文件
mapping_file = 'station_id_mapping.txt'
with open(mapping_file, 'w') as f:
    f.write("Station_ID\tStation_Name\n")
    for station, sid in sorted(station_to_id.items(), key=lambda x: x[1]):
        f.write(f"{sid}\t{station}\n")

print(f"\n✓ 台站ID映射文件已保存: {mapping_file}")
print("\n处理完成！")
