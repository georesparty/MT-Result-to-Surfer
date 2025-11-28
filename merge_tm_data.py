import pandas as pd
import numpy as np

# 读取L1.csv文件
print("读取台站信息...")
df_stations = pd.read_csv('L1.csv')
print(f"读取到 {len(df_stations)} 个台站信息")
print(f"列名: {list(df_stations.columns)}")
print()


# 读取L1_TM_Output.txt文件并解析
def parse_tm_output(filename):
    """
    解析TM输出文件，只提取obs TM, calc TM和Period
    obs TM: 第1列=电阻率, 第2列=相位
    calc TM: 第3列=电阻率, 第4列=相位
    """
    stations_data = {}
    
    with open(filename, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    current_station = None
    current_data = []
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # 查找台站名称
        if line.startswith('Data for station:'):
            # 保存之前的数据
            if current_station and current_data:
                df = pd.DataFrame(current_data, columns=[
                    'obs_TM_resistivity', 'obs_TM_phase',
                    'calc_TM_resistivity', 'calc_TM_phase',
                    'Period_secs'
                ])
                stations_data[current_station] = df
            
            # 提取台站名称
            current_station = line.split(':')[1].strip()
            current_data = []
            i += 3  # 跳过RMS和表头
            continue
        
        # 解析数据行
        if line and not line.startswith('=') and not line.startswith('RMS'):
            parts = line.split()
            if len(parts) >= 13:
                try:
                    # obs TM: 电阻率和相位
                    obs_resistivity = float(parts[0])
                    obs_phase = float(parts[1])
                    # calc TM: 电阻率和相位
                    calc_resistivity = float(parts[2])
                    calc_phase = float(parts[3])
                    # Period
                    period = float(parts[12])
                    
                    current_data.append([
                        obs_resistivity, obs_phase,
                        calc_resistivity, calc_phase,
                        period
                    ])
                except (ValueError, IndexError):
                    pass
        
        i += 1
    
    # 保存最后一个台站
    if current_station and current_data:
        df = pd.DataFrame(current_data, columns=[
            'obs_TM_resistivity', 'obs_TM_phase',
            'calc_TM_resistivity', 'calc_TM_phase',
            'Period_secs'
        ])
        stations_data[current_station] = df
    
    return stations_data


# 数据过滤函数
def filter_data(df):
    """
    过滤数据：
    - 相位范围：-90 到 0 度
    - 电阻率范围：0.1 到 4000
    """
    original_count = len(df)
    
    # 过滤条件
    phase_filter = (
        (df['obs_TM_phase'] >= -90) & (df['obs_TM_phase'] <= 0) &
        (df['calc_TM_phase'] >= -90) & (df['calc_TM_phase'] <= 0)
    )
    
    resistivity_filter = (
        (df['obs_TM_resistivity'] >= 0.1) & (df['obs_TM_resistivity'] <= 4000) &
        (df['calc_TM_resistivity'] >= 0.1) & (df['calc_TM_resistivity'] <= 4000)
    )
    
    # 应用过滤
    df_filtered = df[phase_filter & resistivity_filter].copy()
    
    filtered_count = len(df_filtered)
    removed_count = original_count - filtered_count
    
    return df_filtered, original_count, filtered_count, removed_count


# 解析TM输出数据
print("解析TM输出文件...")
tm_data = parse_tm_output('L1_TM_Output.txt')
print(f"成功解析 {len(tm_data)} 个台站的数据\n")

# 合并所有数据并过滤
print("合并所有台站数据并应用过滤条件...")
print("过滤条件:")
print("  - 相位范围: -90° 到 0°")
print("  - 电阻率范围: 0.1 到 4000\n")

all_data = []
matched_count = 0
total_original = 0
total_filtered = 0
total_removed = 0

for station_name, data_df in tm_data.items():
    # 在L1.csv中查找对应的台站
    station_info = df_stations[df_stations['Name'] == station_name]
    
    if not station_info.empty:
        station_info = station_info.iloc[0]
        
        # 应用过滤
        data_filtered, orig_count, filt_count, rem_count = filter_data(data_df)
        
        total_original += orig_count
        total_filtered += filt_count
        total_removed += rem_count
        
        if len(data_filtered) > 0:
            # 获取Distance并转换为公里（除以1000）
            distance_km = station_info['Distance'] / 1000.0
            
            # 添加必要的列
            data_filtered['Profile_Dist'] = distance_km
            data_filtered['Station'] = station_name
            all_data.append(data_filtered)
            matched_count += 1

print(f"成功匹配 {matched_count} 个台站")
print(f"原始数据点数: {total_original}")
print(f"过滤后数据点数: {total_filtered}")
print(f"移除数据点数: {total_removed} ({100*total_removed/total_original:.1f}%)\n")

# 合并并保存
if all_data:
    combined_df = pd.concat(all_data, ignore_index=True)
    
    # 计算 lgf = lg(1/Period_secs)
    combined_df['lgf'] = np.log10(1 / combined_df['Period_secs'])
    
    # 将相位数据加上90°
    print("将相位数据加上90°...")
    combined_df['obs_TM_phase'] = combined_df['obs_TM_phase'] + 90.0
    combined_df['calc_TM_phase'] = combined_df['calc_TM_phase'] + 90.0
    
    # 重新排列列的顺序
    combined_df = combined_df[[
        'Profile_Dist', 'Station',
        'obs_TM_resistivity', 'obs_TM_phase',
        'calc_TM_resistivity', 'calc_TM_phase',
        'Period_secs', 'lgf'
    ]]
    
    # 保存到CSV
    combined_df.to_csv('L1_result.csv', index=False)
    
    print(f"所有台站数据已保存到: L1_result.csv")
    print(f"总数据行数: {len(combined_df)}")
    print(f"包含台站数: {combined_df['Station'].nunique()}")
    print(f"\n数据列:")
    for col in combined_df.columns:
        print(f"  - {col}")
    print(f"\n前10行数据:")
    print(combined_df.head(10))
    
    print(f"\n数据范围统计:")
    print(f"Profile_Dist: {combined_df['Profile_Dist'].min():.4f} - "
          f"{combined_df['Profile_Dist'].max():.4f} km")
    print(f"obs_TM_resistivity: {combined_df['obs_TM_resistivity'].min():.2f} - "
          f"{combined_df['obs_TM_resistivity'].max():.2f}")
    print(f"obs_TM_phase: {combined_df['obs_TM_phase'].min():.2f}° - "
          f"{combined_df['obs_TM_phase'].max():.2f}°")
    print(f"calc_TM_resistivity: {combined_df['calc_TM_resistivity'].min():.2f} - "
          f"{combined_df['calc_TM_resistivity'].max():.2f}")
    print(f"calc_TM_phase: {combined_df['calc_TM_phase'].min():.2f}° - "
          f"{combined_df['calc_TM_phase'].max():.2f}°")
    print(f"lgf: {combined_df['lgf'].min():.4f} - {combined_df['lgf'].max():.4f}")
    
    # 显示各台站的距离
    print(f"\n台站距离统计:")
    station_dist = combined_df.groupby('Station')['Profile_Dist'].first().reset_index()
    station_dist = station_dist.sort_values('Profile_Dist')
    print(f"\n最近的5个台站:")
    print(station_dist.head(5).to_string(index=False))
    print(f"\n最远的5个台站:")
    print(station_dist.tail(5).to_string(index=False))

print("\n处理完成！")
