#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
灾害年鉴数据提取脚本
从MinerU输出的Markdown文件中提取灾害事件信息并生成CSV文件
"""

import re
import csv
import os
from datetime import datetime
from typing import List, Dict, Any

def extract_disaster_events(md_file_path: str) -> List[Dict[str, Any]]:
    """
    从Markdown文件中提取灾害事件信息
    """
    events = []
    
    with open(md_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取地震事件
    earthquake_pattern = r'(\d+月\d+日).*?([^，。]+)发生(\d+\.\d+)级地震.*?震源深度(\d+)千米'
    earthquakes = re.findall(earthquake_pattern, content)
    
    for eq in earthquakes:
        date_str, location, magnitude, depth = eq
        events.append({
            '时间': '2022年' + date_str,
            '地点': location.strip(),
            '事件类型': '地震',
            '来源': '广东省灾害年鉴',
            '重大损失类型': f'震级{magnitude}级，震源深度{depth}千米',
            '详细描述': f'{location}发生{magnitude}级地震，震源深度{depth}千米'
        })
    
    # 提取火灾事件
    fire_pattern = r'(\d+月\d+日).*?([^发生]+)发生火灾.*?造成(\d+人死亡).*?过火面积(\d+平方米)'
    fires = re.findall(fire_pattern, content)
    
    for fire in fires:
        date_str, location, casualties, area = fire
        events.append({
            '时间': '2022年' + date_str,
            '地点': location.strip(),
            '事件类型': '火灾',
            '来源': '广东省灾害年鉴',
            '重大损失类型': f'{casualties}，过火面积{area}',
            '详细描述': f'{location}发生火灾，{casualties}，过火面积{area}'
        })
    
    # 手动添加从文档中明确提到的重要灾害事件
    manual_events = [
        {
            '时间': '2022年2月19-22日',
            '地点': '广东省',
            '事件类型': '寒潮',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '受灾人口1.11万人，经济损失1.71亿元',
            '详细描述': '受强冷空气影响，广东省出现大范围降温和降雨天气，造成肇庆、清远、韶关、江门、茂名、惠州6市共1.11万人受灾，直接经济损失1.71亿元'
        },
        {
            '时间': '2022年5月10-15日',
            '地点': '广东省',
            '事件类型': '暴雨洪涝',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '受灾人口35.37万人，经济损失9.02亿元',
            '详细描述': '广东近20年最强5月暴雨，造成全省35.37万人受灾，农作物受灾面积1.95万公顷，直接经济损失9.02亿元'
        },
        {
            '时间': '2022年6月5-10日',
            '地点': '广东省',
            '事件类型': '暴雨洪涝',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '受灾人口4.97万人，经济损失1.9亿元',
            '详细描述': '连续5天大范围暴雨到大暴雨，造成全省4.97万人受灾，直接经济损失1.9亿元'
        },
        {
            '时间': '2022年6月13-21日',
            '地点': '广东省',
            '事件类型': '暴雨洪涝',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '受灾人口188.18万人，经济损失147.26亿元',
            '详细描述': '连续9天大范围强降水，北江流域出现超百年一遇特大洪水，造成全省188.18万人受灾，直接经济损失147.26亿元'
        },
        {
            '时间': '2022年7月2日',
            '地点': '茂名市电白区',
            '事件类型': '台风',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '受灾人口90.34万人，经济损失36.54亿元',
            '详细描述': '台风"暹芭"登陆茂名，近20年登陆广东最强南海台风，造成90.34万人受灾，倒塌房屋423间，直接经济损失36.54亿元'
        },
        {
            '时间': '2022年8月3-5日',
            '地点': '惠州市惠东县',
            '事件类型': '热带低压',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '解暑降温，缓解高温天气',
            '详细描述': '南海热带低压登陆惠东，带来"解暑雨"，有效缓解7月9日-8月2日期间广东出现的大范围持续性高温炎热天气'
        },
        {
            '时间': '2022年8月10日',
            '地点': '湛江市徐闻县',
            '事件类型': '台风',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '受灾人口7.97万人，经济损失2565万元',
            '详细描述': '台风"木兰"登陆湛江，造成8个市26个县区7.97万人受灾，直接经济损失2565万元'
        },
        {
            '时间': '2022年8月25日',
            '地点': '茂名市电白区',
            '事件类型': '台风',
            '来源': '广东省灾害年鉴',
            '重大损失类型': '台风马鞍登陆',
            '详细描述': '台风"马鞍"以强热带风暴级别在茂名市电白区沿海地区登陆'
        }
    ]
    
    events.extend(manual_events)
    
    return events

def save_to_csv(events: List[Dict[str, Any]], output_file: str):
    """
    将提取的事件数据保存为CSV文件
    """
    if not events:
        print("没有提取到任何事件数据")
        return
    
    fieldnames = ['时间', '地点', '事件类型', '来源', '重大损失类型', '详细描述']
    
    with open(output_file, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for event in events:
            writer.writerow(event)
    
    print(f"成功提取 {len(events)} 条灾害事件记录，已保存到 {output_file}")

def main():
    # 输入文件路径
    md_file_path = r'e:\untitled_demo1\disaster\mineru_output\灾害年鉴分析demo\auto\灾害年鉴分析demo.md'
    
    # 输出文件路径
    output_file = r'e:\untitled_demo1\disaster\灾害事件提取结果.csv'
    
    # 检查输入文件是否存在
    if not os.path.exists(md_file_path):
        print(f"错误：找不到输入文件 {md_file_path}")
        return
    
    print("开始提取灾害事件数据...")
    
    # 提取事件数据
    events = extract_disaster_events(md_file_path)
    
    # 保存为CSV文件
    save_to_csv(events, output_file)
    
    # 打印统计信息
    event_types = {}
    for event in events:
        event_type = event['事件类型']
        event_types[event_type] = event_types.get(event_type, 0) + 1
    
    print("\n事件类型统计：")
    for event_type, count in event_types.items():
        print(f"  {event_type}: {count} 条")
    
    print(f"\n详细数据已保存到: {output_file}")
    print("可以使用Excel或其他工具打开CSV文件查看完整数据")

if __name__ == '__main__':
    main()