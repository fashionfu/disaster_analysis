#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
扫描全能王PDF文件文字提取工具
专门处理扫描版PDF文件，使用OCR技术提取文字内容
"""

import os
import re
import pandas as pd
import json
from collections import defaultdict, Counter
from datetime import datetime
import cv2
import numpy as np

# OCR相关导入
try:
    import pytesseract
    from pdf2image import convert_from_path
    from PIL import Image
    import fitz  # PyMuPDF
    OCR_AVAILABLE = True
    print("OCR功能可用")
except ImportError as e:
    OCR_AVAILABLE = False
    print(f"OCR功能不可用: {e}")

def preprocess_image(image):
    """图像预处理，提高OCR识别率"""
    # 转换为灰度图
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    else:
        gray = image
    
    # 去噪
    denoised = cv2.medianBlur(gray, 3)
    
    # 二值化
    _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # 形态学操作，去除噪点
    kernel = np.ones((1, 1), np.uint8)
    cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    
    return cleaned

def extract_text_from_scan_pdf(pdf_path, use_preprocessing=True):
    """从扫描版PDF文件中提取文字"""
    text_content = []
    
    if not OCR_AVAILABLE:
        print("错误: OCR功能不可用，请安装必要的依赖库")
        return text_content
    
    try:
        print("正在使用OCR处理扫描版PDF文件...")
        
        # 将PDF转换为图像
        images = convert_from_path(pdf_path, dpi=300, first_page=1, last_page=None)
        print(f"PDF转换为 {len(images)} 张图像")
        
        for page_num, image in enumerate(images, 1):
            try:
                print(f"正在处理第{page_num}页...")
                
                # 图像预处理
                if use_preprocessing:
                    # 转换为OpenCV格式
                    opencv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                    processed_image = preprocess_image(opencv_image)
                    # 转换回PIL格式
                    processed_pil = Image.fromarray(processed_image)
                else:
                    processed_pil = image
                
                # 使用OCR提取文字
                # 尝试多种OCR配置
                ocr_configs = [
                    '--oem 3 --psm 6 -l chi_sim+eng',  # 默认配置
                    '--oem 3 --psm 3 -l chi_sim+eng',  # 自动页面分割
                    '--oem 1 --psm 6 -l chi_sim+eng',  # 使用LSTM OCR引擎
                    '--oem 1 --psm 3 -l chi_sim+eng',  # LSTM + 自动页面分割
                ]
                
                page_text = ""
                for config in ocr_configs:
                    try:
                        page_text = pytesseract.image_to_string(processed_pil, config=config)
                        if page_text and page_text.strip():
                            print(f"第{page_num}页OCR成功提取文字 (配置: {config})")
                            break
                    except Exception as e:
                        print(f"OCR配置 {config} 失败: {e}")
                        continue
                
                if page_text and page_text.strip():
                    lines = page_text.split('\n')
                    for line_num, line in enumerate(lines, 1):
                        if line.strip():
                            text_content.append({
                                'page': page_num,
                                'line': line_num,
                                'text': line.strip()
                            })
                    print(f"第{page_num}页提取了{len(lines)}行文本")
                else:
                    print(f"第{page_num}页OCR未提取到文本")
                    
            except Exception as e:
                print(f"OCR处理第{page_num}页时出错: {e}")
                continue
                
    except Exception as e:
        print(f"OCR处理PDF文件时出错: {e}")
    
    return text_content

def extract_text_from_pdf_alternative(pdf_path):
    """备用方法：尝试使用PyMuPDF提取文字"""
    text_content = []
    try:
        print("尝试使用PyMuPDF提取文字...")
        doc = fitz.open(pdf_path)
        print(f"PDF总页数: {len(doc)}")
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            page_text = page.get_text("text")
            
            if page_text and page_text.strip():
                lines = page_text.split('\n')
                for line_num, line in enumerate(lines, 1):
                    if line.strip():
                        text_content.append({
                            'page': page_num + 1,
                            'line': line_num,
                            'text': line.strip()
                        })
                print(f"第{page_num + 1}页提取了{len(lines)}行文本")
            else:
                print(f"第{page_num + 1}页无法提取文本")
        
        doc.close()
        
    except Exception as e:
        print(f"PyMuPDF处理PDF文件时出错: {e}")
    
    return text_content

def extract_disaster_events(text_content):
    """提取灾害事件信息"""
    # 时间模式匹配
    time_patterns = [
        r'(\d{4})年(\d{1,2})月(\d{1,2})日',  # 2023年3月15日
        r'(\d{4})年(\d{1,2})月',  # 2023年3月
        r'(\d{4})年',  # 2023年
        r'(\d{1,2})月(\d{1,2})日',  # 3月15日
        r'(\d{1,2})月',  # 3月
        r'(\d{1,2})日',  # 15日
        r'(\d{4})-(\d{1,2})-(\d{1,2})',  # 2023-03-15
        r'(\d{4})/(\d{1,2})/(\d{1,2})',  # 2023/03/15
    ]
    
    # 省份和城市关键词
    provinces = [
        '北京', '天津', '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江',
        '上海', '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南',
        '湖北', '湖南', '广东', '广西', '海南', '重庆', '四川', '贵州',
        '云南', '西藏', '陕西', '甘肃', '青海', '宁夏', '新疆', '台湾', '香港', '澳门'
    ]
    
    # 灾害类型关键词
    disaster_types = [
        '干旱', '洪涝', '暴雨', '台风', '龙卷风', '冰雹', '雷暴', '大风',
        '沙尘暴', '雾霾', '霜冻', '冰冻', '雪灾', '寒潮', '高温', '热浪',
        '地质灾害', '滑坡', '泥石流', '地震', '火灾', '病虫害', '海啸',
        '风暴潮', '低温', '冻害', '风灾', '雹灾', '雷击', '山洪', '洪水',
        '内涝', '渍涝', '风暴', '热带风暴', '强热带风暴', '超强台风',
        '强台风', '台风', '热带低压', '气旋', '飓风', '龙卷', '沙尘',
        '扬沙', '浮尘', '霾', '雾', '霜', '雪', '雨', '雪暴', '暴雪'
    ]
    
    # 损失类型关键词
    loss_types = [
        '死亡', '失踪', '受伤', '经济损失', '直接经济损失', '间接经济损失',
        '农作物受灾', '房屋倒塌', '房屋损坏', '道路损毁', '桥梁损毁',
        '电力中断', '通信中断', '供水中断', '人员伤亡', '财产损失',
        '农业损失', '工业损失', '基础设施损失', '生态环境损失', '人员失踪',
        '重伤', '轻伤', '受灾人口', '转移人口', '紧急转移', '紧急避险',
        '农作物绝收', '农作物减产', '牲畜死亡', '渔业损失', '林业损失',
        '人员死亡', '人员受伤', '人员失踪', '经济损失', '直接损失',
        '间接损失', '农业受灾', '工业受灾', '商业受灾', '交通中断',
        '通信中断', '电力中断', '供水中断', '燃气中断', '房屋损毁',
        '道路损毁', '桥梁损毁', '堤防损毁', '水库损毁', '农田损毁'
    ]
    
    # 来源关键词
    source_keywords = [
        '气象局', '应急管理部', '水利部', '自然资源部', '农业农村部',
        '国家减灾委', '民政部', '发改委', '财政部', '交通运输部',
        '住房城乡建设部', '生态环境部', '卫生健康委', '公安部',
        '中央气象台', '地方气象台', '观测站', '监测站', '预警中心',
        '国家气象中心', '中国气象局', '省气象局', '市气象局', '县气象局',
        '应急管理', '防汛抗旱', '减灾救灾', '灾害预警', '气象预警',
        '国家减灾委员会', '应急管理部', '水利部', '自然资源部',
        '农业农村部', '民政部', '国家发展改革委', '财政部',
        '交通运输部', '住房和城乡建设部', '生态环境部', '国家卫生健康委',
        '公安部', '中央气象台', '国家气象中心', '中国气象局'
    ]
    
    events = []
    
    for entry in text_content:
        text = entry['text']
        
        # 提取时间信息
        time_info = None
        for pattern in time_patterns:
            match = re.search(pattern, text)
            if match:
                time_info = match.group(0)
                break
        
        # 提取地点信息
        found_locations = [p for p in provinces if p in text]
        
        # 提取灾害类型
        found_disasters = [d for d in disaster_types if d in text]
        
        # 提取损失信息
        found_losses = [l for l in loss_types if l in text]
        
        # 提取来源信息
        found_sources = [s for s in source_keywords if s in text]
        
        # 如果包含任何相关信息，则记录
        if time_info or found_locations or found_disasters or found_losses or found_sources:
            event = {
                'page': entry['page'],
                'line': entry['line'],
                'time': time_info,
                'locations': found_locations,
                'disaster_types': found_disasters,
                'loss_types': found_losses,
                'sources': found_sources,
                'context': text,
                'raw_text': text
            }
            events.append(event)
    
    return events

def analyze_disaster_statistics(events):
    """分析灾害统计信息"""
    stats = {
        'total_events': len(events),
        'time_stats': Counter(),
        'location_stats': Counter(),
        'disaster_stats': Counter(),
        'loss_stats': Counter(),
        'source_stats': Counter(),
        'yearly_stats': Counter(),
        'monthly_stats': Counter()
    }
    
    for event in events:
        # 时间统计
        if event['time']:
            stats['time_stats'][event['time']] += 1
            
            # 提取年份
            year_match = re.search(r'(\d{4})年', event['time'])
            if year_match:
                year = year_match.group(1)
                stats['yearly_stats'][year] += 1
            
            # 提取月份
            month_match = re.search(r'(\d{1,2})月', event['time'])
            if month_match:
                month = month_match.group(1)
                stats['monthly_stats'][month] += 1
        
        # 地点统计
        for location in event['locations']:
            stats['location_stats'][location] += 1
        
        # 灾害类型统计
        for disaster in event['disaster_types']:
            stats['disaster_stats'][disaster] += 1
        
        # 损失类型统计
        for loss in event['loss_types']:
            stats['loss_stats'][loss] += 1
        
        # 来源统计
        for source in event['sources']:
            stats['source_stats'][source] += 1
    
    return stats

def save_to_csv(events, filename):
    """保存为CSV格式"""
    if not events:
        print("没有事件数据可保存")
        return
    
    # 准备CSV数据
    csv_data = []
    for event in events:
        csv_data.append({
            '页码': event['page'],
            '行号': event['line'],
            '时间': event['time'] or '',
            '地点': '; '.join(event['locations']),
            '灾害类型': '; '.join(event['disaster_types']),
            '损失类型': '; '.join(event['loss_types']),
            '来源': '; '.join(event['sources']),
            '上下文': event['context'][:200] + '...' if len(event['context']) > 200 else event['context']
        })
    
    # 保存CSV
    df = pd.DataFrame(csv_data)
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"CSV文件已保存: {filename}")

def save_to_excel(events, stats, filename):
    """保存为Excel格式"""
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        # 事件详情表
        if events:
            event_data = []
            for event in events:
                event_data.append({
                    '页码': event['page'],
                    '行号': event['line'],
                    '时间': event['time'] or '',
                    '地点': '; '.join(event['locations']),
                    '灾害类型': '; '.join(event['disaster_types']),
                    '损失类型': '; '.join(event['loss_types']),
                    '来源': '; '.join(event['sources']),
                    '上下文': event['context'][:200] + '...' if len(event['context']) > 200 else event['context']
                })
            
            df_events = pd.DataFrame(event_data)
            df_events.to_excel(writer, sheet_name='灾害事件详情', index=False)
        
        # 统计信息表
        stats_data = []
        
        # 时间统计
        for time, count in stats['time_stats'].most_common(20):
            stats_data.append({'类别': '时间', '项目': time, '频次': count})
        
        # 地点统计
        for location, count in stats['location_stats'].most_common(20):
            stats_data.append({'类别': '地点', '项目': location, '频次': count})
        
        # 灾害类型统计
        for disaster, count in stats['disaster_stats'].most_common(20):
            stats_data.append({'类别': '灾害类型', '项目': disaster, '频次': count})
        
        # 损失类型统计
        for loss, count in stats['loss_stats'].most_common(20):
            stats_data.append({'类别': '损失类型', '项目': loss, '频次': count})
        
        # 来源统计
        for source, count in stats['source_stats'].most_common(20):
            stats_data.append({'类别': '来源', '项目': source, '频次': count})
        
        df_stats = pd.DataFrame(stats_data)
        df_stats.to_excel(writer, sheet_name='统计分析', index=False)
        
        # 年度统计
        if stats['yearly_stats']:
            yearly_data = [{'年份': year, '事件数': count} for year, count in sorted(stats['yearly_stats'].items())]
            df_yearly = pd.DataFrame(yearly_data)
            df_yearly.to_excel(writer, sheet_name='年度统计', index=False)
        
        # 月度统计
        if stats['monthly_stats']:
            monthly_data = [{'月份': month, '事件数': count} for month, count in sorted(stats['monthly_stats'].items(), key=lambda x: int(x[0]))]
            df_monthly = pd.DataFrame(monthly_data)
            df_monthly.to_excel(writer, sheet_name='月度统计', index=False)
    
    print(f"Excel文件已保存: {filename}")

def generate_markdown_report(events, stats):
    """生成Markdown格式报告"""
    report = f"# 扫描版PDF灾害年鉴分析报告\n\n"
    report += f"**分析时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    
    # 概览
    report += f"## 概览\n\n"
    report += f"- **总事件数:** {stats['total_events']}\n"
    report += f"- **涉及时间点:** {len(stats['time_stats'])}\n"
    report += f"- **涉及地点:** {len(stats['location_stats'])}\n"
    report += f"- **灾害类型:** {len(stats['disaster_stats'])}\n"
    report += f"- **损失类型:** {len(stats['loss_stats'])}\n"
    report += f"- **信息来源:** {len(stats['source_stats'])}\n\n"
    
    # 时间分析
    if stats['time_stats']:
        report += f"## 时间分析\n\n"
        report += f"### 时间点统计 (Top 10)\n\n"
        for i, (time, count) in enumerate(stats['time_stats'].most_common(10), 1):
            report += f"{i}. {time}: {count}次\n"
        report += "\n"
    
    # 年度统计
    if stats['yearly_stats']:
        report += f"### 年度统计\n\n"
        for year, count in sorted(stats['yearly_stats'].items()):
            report += f"- {year}年: {count}次\n"
        report += "\n"
    
    # 月度统计
    if stats['monthly_stats']:
        report += f"### 月度统计\n\n"
        for month, count in sorted(stats['monthly_stats'].items(), key=lambda x: int(x[0])):
            report += f"- {month}月: {count}次\n"
        report += "\n"
    
    # 地点分析
    if stats['location_stats']:
        report += f"## 地点分析\n\n"
        report += f"### 受灾地区统计 (Top 15)\n\n"
        for i, (location, count) in enumerate(stats['location_stats'].most_common(15), 1):
            report += f"{i}. {location}: {count}次\n"
        report += "\n"
    
    # 灾害类型分析
    if stats['disaster_stats']:
        report += f"## 灾害类型分析\n\n"
        report += f"### 灾害类型统计\n\n"
        for i, (disaster, count) in enumerate(stats['disaster_stats'].most_common(), 1):
            report += f"{i}. {disaster}: {count}次\n"
        report += "\n"
    
    # 损失类型分析
    if stats['loss_stats']:
        report += f"## 损失类型分析\n\n"
        report += f"### 损失类型统计\n\n"
        for i, (loss, count) in enumerate(stats['loss_stats'].most_common(), 1):
            report += f"{i}. {loss}: {count}次\n"
        report += "\n"
    
    # 来源分析
    if stats['source_stats']:
        report += f"## 信息来源分析\n\n"
        report += f"### 来源统计\n\n"
        for i, (source, count) in enumerate(stats['source_stats'].most_common(), 1):
            report += f"{i}. {source}: {count}次\n"
        report += "\n"
    
    # 详细事件列表
    if events:
        report += f"## 详细事件列表\n\n"
        for i, event in enumerate(events, 1):
            report += f"### 事件 {i}\n\n"
            report += f"- **页码:** {event['page']}\n"
            report += f"- **行号:** {event['line']}\n"
            if event['time']:
                report += f"- **时间:** {event['time']}\n"
            if event['locations']:
                report += f"- **地点:** {', '.join(event['locations'])}\n"
            if event['disaster_types']:
                report += f"- **灾害类型:** {', '.join(event['disaster_types'])}\n"
            if event['loss_types']:
                report += f"- **损失类型:** {', '.join(event['loss_types'])}\n"
            if event['sources']:
                report += f"- **来源:** {', '.join(event['sources'])}\n"
            report += f"- **上下文:** {event['context']}\n\n"
    
    return report

def main():
    """主函数"""
    pdf_path = r"e:\untitled_demo1\气象灾害年鉴\灾害年鉴分析demo.pdf"
    output_dir = r"e:\untitled_demo1\灾害年鉴分析结果"
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    print("开始分析扫描版PDF文件...")
    
    # 首先尝试常规方法
    text_content = extract_text_from_pdf_alternative(pdf_path)
    
    # 如果常规方法失败，使用OCR
    if not text_content:
        print("常规方法失败，尝试使用OCR...")
        text_content = extract_text_from_scan_pdf(pdf_path)
    
    if not text_content:
        print("无法提取PDF文本内容")
        return
    
    print(f"成功提取 {len(text_content)} 行文本内容")
    
    # 提取灾害事件
    events = extract_disaster_events(text_content)
    print(f"找到 {len(events)} 个相关事件")
    
    # 统计分析
    stats = analyze_disaster_statistics(events)
    
    # 保存CSV
    csv_path = os.path.join(output_dir, "扫描版PDF灾害事件分析.csv")
    save_to_csv(events, csv_path)
    
    # 保存Excel
    excel_path = os.path.join(output_dir, "扫描版PDF灾害事件分析.xlsx")
    save_to_excel(events, stats, excel_path)
    
    # 生成Markdown报告
    md_report = generate_markdown_report(events, stats)
    md_path = os.path.join(output_dir, "扫描版PDF灾害事件分析报告.md")
    
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md_report)
    
    print(f"Markdown报告已保存: {md_path}")
    
    # 保存原始数据为JSON
    json_data = {
        'events': events,
        'statistics': {
            'total_events': stats['total_events'],
            'time_stats': dict(stats['time_stats']),
            'location_stats': dict(stats['location_stats']),
            'disaster_stats': dict(stats['disaster_stats']),
            'loss_stats': dict(stats['loss_stats']),
            'source_stats': dict(stats['source_stats']),
            'yearly_stats': dict(stats['yearly_stats']),
            'monthly_stats': dict(stats['monthly_stats'])
        }
    }
    
    json_path = os.path.join(output_dir, "扫描版PDF灾害事件原始数据.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
    
    print(f"JSON数据已保存: {json_path}")
    print(f"\n分析完成！所有文件已保存到: {output_dir}")
    
    # 打印简要统计
    print(f"\n=== 分析结果摘要 ===")
    print(f"总事件数: {stats['total_events']}")
    print(f"涉及地点数: {len(stats['location_stats'])}")
    print(f"灾害类型数: {len(stats['disaster_stats'])}")
    print(f"损失类型数: {len(stats['loss_stats'])}")
    print(f"信息来源数: {len(stats['source_stats'])}")

if __name__ == "__main__":
    main()
