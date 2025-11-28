import pandas as pd
import numpy as np

# 读取L1_result.csv
print("读取 L1_result.csv...")
df = pd.read_csv('L1_result.csv')
print(f"总数据行数: {len(df)}")
print(f"包含台站数: {df['Station'].nunique()}\n")

# 定义要生成的4种数据类型
z_fields = [
    ('obs_resistivity', 'obs_TM_resistivity', '观测电阻率'),
    ('obs_phase', 'obs_TM_phase', '观测相位'),
    ('calc_resistivity', 'calc_TM_resistivity', '计算电阻率'),
    ('calc_phase', 'calc_TM_phase', '计算相位')
]

# 为每种数据类型生成VTK和VTU文件
for field_name, field_col, field_desc in z_fields:
    print(f"生成 {field_desc} 的文件...")
    
    # ========== 生成VTK文件 ==========
    vtk_filename = f'L1_TM_{field_name}.vtk'
    with open(vtk_filename, 'w') as f:
        f.write("# vtk DataFile Version 3.0\n")
        f.write(f"MT TM Data - {field_desc}\n")
        f.write("ASCII\n")
        f.write("DATASET POLYDATA\n")
        
        n_points = len(df)
        f.write(f"POINTS {n_points} float\n")
        
        for idx, row in df.iterrows():
            x = row['Profile_Dist']
            y = row['lgf']
            z = row[field_col]
            f.write(f"{x:.6f} {y:.6f} {z:.6f}\n")
        
        f.write(f"\nPOINT_DATA {n_points}\n")
        
        # 添加所有标量场
        f.write("SCALARS Profile_Dist float 1\n")
        f.write("LOOKUP_TABLE default\n")
        for val in df['Profile_Dist']:
            f.write(f"{val:.6f}\n")
        
        f.write("\nSCALARS lgf float 1\n")
        f.write("LOOKUP_TABLE default\n")
        for val in df['lgf']:
            f.write(f"{val:.6f}\n")
        
        f.write(f"\nSCALARS {field_name} float 1\n")
        f.write("LOOKUP_TABLE default\n")
        for val in df[field_col]:
            f.write(f"{val:.6f}\n")
        
        f.write("\nSCALARS Period_secs float 1\n")
        f.write("LOOKUP_TABLE default\n")
        for val in df['Period_secs']:
            f.write(f"{val:.6f}\n")
    
    print(f"  ✓ {vtk_filename}")
    
    # ========== 生成VTU文件（XML格式） ==========
    vtu_filename = f'L1_TM_{field_name}.vtu'
    with open(vtu_filename, 'w') as f:
        f.write('<?xml version="1.0"?>\n')
        f.write('<VTKFile type="UnstructuredGrid" version="0.1" byte_order="LittleEndian">\n')
        f.write('  <UnstructuredGrid>\n')
        f.write(f'    <Piece NumberOfPoints="{n_points}" NumberOfCells="0">\n')
        
        # 写入点坐标
        f.write('      <Points>\n')
        f.write('        <DataArray type="Float32" NumberOfComponents="3" format="ascii">\n')
        for idx, row in df.iterrows():
            x = row['Profile_Dist']
            y = row['lgf']
            z = row[field_col]
            f.write(f'          {x:.6f} {y:.6f} {z:.6f}\n')
        f.write('        </DataArray>\n')
        f.write('      </Points>\n')
        
        # 写入点数据
        f.write('      <PointData>\n')
        
        f.write('        <DataArray type="Float32" Name="Profile_Dist" format="ascii">\n')
        for val in df['Profile_Dist']:
            f.write(f'          {val:.6f}\n')
        f.write('        </DataArray>\n')
        
        f.write('        <DataArray type="Float32" Name="lgf" format="ascii">\n')
        for val in df['lgf']:
            f.write(f'          {val:.6f}\n')
        f.write('        </DataArray>\n')
        
        f.write(f'        <DataArray type="Float32" Name="{field_name}" format="ascii">\n')
        for val in df[field_col]:
            f.write(f'          {val:.6f}\n')
        f.write('        </DataArray>\n')
        
        f.write('        <DataArray type="Float32" Name="Period_secs" format="ascii">\n')
        for val in df['Period_secs']:
            f.write(f'          {val:.6f}\n')
        f.write('        </DataArray>\n')
        
        f.write('      </PointData>\n')
        f.write('      <Cells>\n')
        f.write('        <DataArray type="Int32" Name="connectivity" format="ascii">\n')
        f.write('        </DataArray>\n')
        f.write('        <DataArray type="Int32" Name="offsets" format="ascii">\n')
        f.write('        </DataArray>\n')
        f.write('        <DataArray type="UInt8" Name="types" format="ascii">\n')
        f.write('        </DataArray>\n')
        f.write('      </Cells>\n')
        f.write('    </Piece>\n')
        f.write('  </UnstructuredGrid>\n')
        f.write('</VTKFile>\n')
    
    print(f"  ✓ {vtu_filename}")
    
    # ========== 生成Tecplot格式文件 ==========
    dat_filename = f'L1_TM_{field_name}.dat'
    with open(dat_filename, 'w') as f:
        f.write(f'TITLE = "MT TM Data - {field_desc}"\n')
        f.write('VARIABLES = "X (Profile_Dist km)", "Y (lgf)", "Z ({})", "Period_secs", "Station"\n'.format(field_desc))
        f.write(f'ZONE T="L1 Profile", I={n_points}, F=POINT\n')
        
        # 创建台站ID映射
        unique_stations = df['Station'].unique()
        station_to_id = {station: idx for idx, station in enumerate(unique_stations)}
        
        for idx, row in df.iterrows():
            x = row['Profile_Dist']
            y = row['lgf']
            z = row[field_col]
            period = row['Period_secs']
            station_id = station_to_id[row['Station']]
            f.write(f'{x:.6f} {y:.6f} {z:.6f} {period:.6f} {station_id}\n')
    
    print(f"  ✓ {dat_filename}\n")

# 生成一个综合的Tecplot文件，包含所有4个变量
print("生成综合Tecplot文件...")
comprehensive_dat = 'L1_TM_all_fields.dat'
with open(comprehensive_dat, 'w') as f:
    f.write('TITLE = "MT TM Data - All Fields"\n')
    f.write('VARIABLES = "X (Profile_Dist km)", "Y (lgf)", ')
    f.write('"obs_resistivity", "obs_phase", "calc_resistivity", "calc_phase", ')
    f.write('"Period_secs", "Station"\n')
    f.write(f'ZONE T="L1 Profile", I={len(df)}, F=POINT\n')
    
    unique_stations = df['Station'].unique()
    station_to_id = {station: idx for idx, station in enumerate(unique_stations)}
    
    for idx, row in df.iterrows():
        x = row['Profile_Dist']
        y = row['lgf']
        obs_res = row['obs_TM_resistivity']
        obs_phase = row['obs_TM_phase']
        calc_res = row['calc_TM_resistivity']
        calc_phase = row['calc_TM_phase']
        period = row['Period_secs']
        station_id = station_to_id[row['Station']]
        f.write(f'{x:.6f} {y:.6f} {obs_res:.6f} {obs_phase:.6f} ')
        f.write(f'{calc_res:.6f} {calc_phase:.6f} {period:.6f} {station_id}\n')

print(f"  ✓ {comprehensive_dat}\n")

print("=" * 60)
print("文件生成完成！")
print("=" * 60)
print("\n生成的文件列表：")
print("\nVTK格式（ParaView/VisIt可读）：")
for field_name, _, field_desc in z_fields:
    print(f"  - L1_TM_{field_name}.vtk  ({field_desc})")

print("\nVTU格式（ParaView/VisIt可读，XML格式）：")
for field_name, _, field_desc in z_fields:
    print(f"  - L1_TM_{field_name}.vtu  ({field_desc})")

print("\nTecplot格式（Tecplot可读）：")
for field_name, _, field_desc in z_fields:
    print(f"  - L1_TM_{field_name}.dat  ({field_desc})")
print(f"  - L1_TM_all_fields.dat  (包含所有字段)")

print("\n坐标系统：")
print("  X轴: Profile_Dist (距离, km)")
print("  Y轴: lgf (lg(频率))")
print("  Z轴: 根据文件名不同而不同")
print("    - obs_resistivity: 观测电阻率")
print("    - obs_phase: 观测相位")
print("    - calc_resistivity: 计算电阻率")
print("    - calc_phase: 计算相位")

print("\n数据已过滤：")
print("  - 相位范围: -90° 到 0°")
print("  - 电阻率范围: 0.1 到 4000")

print("\n处理完成！")
