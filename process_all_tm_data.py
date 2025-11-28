import pandas as pd
import numpy as np
import os
import glob
import sys

# 读取L1_TM_Output.txt文件并解析
def parse_tm_output(filename):
    """
    解析TM输出文件，只提取obs TM, calc TM和Period
    obs TM: 第1列=电阻率, 第2列=相位
    calc TM: 第3列=电阻率, 第4列=相位
    """
    stations_data = {}
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        # 尝试其他编码
        with open(filename, 'r', encoding='gbk') as f:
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

def process_file(tm_output_file):
    # Extract prefix
    base_name = os.path.basename(tm_output_file)
    if not base_name.endswith('_TM_Output.txt'):
        print(f"Skipping {tm_output_file}: filename does not end with '_TM_Output.txt'")
        return

    prefix = base_name.replace('_TM_Output.txt', '')
    csv_file = f"{prefix}.csv"
    
    if not os.path.exists(csv_file):
        print(f"Warning: Corresponding CSV file '{csv_file}' not found for '{tm_output_file}'. Skipping.")
        return

    print(f"Processing {tm_output_file} with {csv_file}...")
    
    # Read CSV
    try:
        try:
            df_stations = pd.read_csv(csv_file, encoding='utf-8')
        except UnicodeDecodeError:
            df_stations = pd.read_csv(csv_file, encoding='gbk')
    except Exception as e:
        print(f"Error reading {csv_file}: {e}")
        return

    # Normalize columns
    station_col = None
    dist_col = None
    dist_unit = 'km' # default assumption if Profile_Dist

    if 'Name' in df_stations.columns:
        station_col = 'Name'
    elif 'Station' in df_stations.columns:
        station_col = 'Station'
    
    if 'Distance' in df_stations.columns:
        dist_col = 'Distance'
        dist_unit = 'm' # Usually Distance in L1.csv is meters
    elif 'Profile_Dist' in df_stations.columns:
        dist_col = 'Profile_Dist'
        # Check values to guess unit. If max > 1000, likely meters.
        if pd.to_numeric(df_stations[dist_col], errors='coerce').max() > 1000:
             dist_unit = 'm'
        else:
             dist_unit = 'km'

    if not station_col or not dist_col:
        print(f"Error: Could not identify Station or Distance columns in {csv_file}. Found: {list(df_stations.columns)}")
        return

    # Parse TM Output
    tm_data = parse_tm_output(tm_output_file)
    print(f"  Parsed {len(tm_data)} stations from {tm_output_file}")

    all_data = []
    matched_count = 0
    
    for station_name, data_df in tm_data.items():
        # Find station in CSV
        # Ensure types match (string)
        station_info = df_stations[df_stations[station_col].astype(str) == str(station_name)]
        
        if not station_info.empty:
            station_info = station_info.iloc[0]
            
            # Filter
            data_filtered, _, _, _ = filter_data(data_df)
            
            if len(data_filtered) > 0:
                dist_val = station_info[dist_col]
                if dist_unit == 'm':
                    dist_km = dist_val / 1000.0
                else:
                    dist_km = dist_val
                
                data_filtered['Profile_Dist'] = dist_km
                data_filtered['Station'] = station_name
                all_data.append(data_filtered)
                matched_count += 1
    
    print(f"  Matched {matched_count} stations.")

    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        
        # Calculations
        combined_df['lgf'] = np.log10(1 / combined_df['Period_secs'])
        combined_df['obs_TM_phase'] = combined_df['obs_TM_phase'] + 90.0
        combined_df['calc_TM_phase'] = combined_df['calc_TM_phase'] + 90.0
        
        # Reorder
        cols = [
            'Profile_Dist', 'Station',
            'obs_TM_resistivity', 'obs_TM_phase',
            'calc_TM_resistivity', 'calc_TM_phase',
            'Period_secs', 'lgf'
        ]
        # Ensure all cols exist
        existing_cols = [c for c in cols if c in combined_df.columns]
        combined_df = combined_df[existing_cols]
        
        output_file = f"{prefix}_result.csv"
        combined_df.to_csv(output_file, index=False)
        print(f"  Saved result to {output_file}")
    else:
        print(f"  No valid data found for {tm_output_file}")

def main():
    # Get current directory (where the exe is running)
    if getattr(sys, 'frozen', False):
        application_path = os.path.dirname(sys.executable)
    else:
        application_path = os.path.dirname(os.path.abspath(__file__))
    
    os.chdir(application_path)
    print(f"Working directory: {os.getcwd()}")

    files = glob.glob('*_TM_Output.txt')
    if not files:
        print("No *_TM_Output.txt files found in current directory.")
        input("Press Enter to exit...")
        return

    print(f"Found {len(files)} files to process: {files}")
    for f in files:
        process_file(f)
    
    print("\nAll done.")
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()
