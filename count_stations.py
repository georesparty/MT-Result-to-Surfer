import re

print("=" * 60)
print("检查 L1_TM_Output.txt 中的台站数量")
print("=" * 60)

# 方法1：统计 "Data for station:" 出现的次数
stations_list = []
with open('L1_TM_Output.txt', 'r', encoding='utf-8') as f:
    for line_num, line in enumerate(f, 1):
        if line.strip().startswith('Data for station:'):
            station = line.split(':')[1].strip()
            stations_list.append((line_num, station))

print(f"\n方法1：搜索 'Data for station:' 关键字")
print(f"找到台站数量: {len(stations_list)}")

# 显示前10个和后10个台站
print(f"\n前10个台站:")
for i, (line_num, station) in enumerate(stations_list[:10], 1):
    print(f"  {i:3d}. {station:15s} (行号: {line_num})")

print(f"\n后10个台站:")
for i, (line_num, station) in enumerate(stations_list[-10:], len(stations_list)-9):
    print(f"  {i:3d}. {station:15s} (行号: {line_num})")

# 检查是否有重复的台站
unique_stations = set([s[1] for s in stations_list])
print(f"\n去重后的台站数量: {len(unique_stations)}")

if len(stations_list) != len(unique_stations):
    print("\n警告：发现重复的台站！")
    from collections import Counter
    station_counts = Counter([s[1] for s in stations_list])
    duplicates = {k: v for k, v in station_counts.items() if v > 1}
    print(f"重复的台站: {duplicates}")
else:
    print("✓ 没有重复的台站")

# 方法2：统计文件总行数和数据块
print(f"\n" + "=" * 60)
print("文件统计信息")
print("=" * 60)

with open('L1_TM_Output.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()
    total_lines = len(lines)
    
print(f"文件总行数: {total_lines}")
print(f"平均每个台站的行数: {total_lines / len(stations_list):.1f}")

# 列出所有台站名称
print(f"\n" + "=" * 60)
print(f"所有 {len(unique_stations)} 个台站列表:")
print("=" * 60)

sorted_stations = sorted(unique_stations)
for i in range(0, len(sorted_stations), 5):
    row = sorted_stations[i:i+5]
    print("  " + "  ".join(f"{s:15s}" for s in row))

print(f"\n" + "=" * 60)
print(f"总结: L1_TM_Output.txt 包含 {len(unique_stations)} 个台站的数据")
print("=" * 60)
