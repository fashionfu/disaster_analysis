#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试PyMuPDF直接文本提取
"""

import fitz  # PyMuPDF
import json
import re
from collections import defaultdict

def extract_text_with_pymupdf(pdf_path):
    """使用PyMuPDF提取文本"""
    text_content = []
    
    try:
        # 打开PDF文件
        doc = fitz.open(pdf_path)
        print(f"PDF总页数: {len(doc)}")
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            
            # 尝试直接提取文本
            text = page.get_text()
            
            if text and text.strip():
                lines = text.split('\n')
                valid_lines = 0
                for line_num, line in enumerate(lines, 1):
                    if line.strip():
                        text_content.append({
                            'page': page_num + 1,
                            'line': line_num,
                            'text': line.strip()
                        })
                        valid_lines += 1
                
                print(f"第{page_num + 1}页提取了{valid_lines}行文本")
            else:
                print(f"第{page_num + 1}页无法提取文本（可能是扫描版）")
                
                # 尝试获取图像信息
                image_list = page.get_images()
                if image_list:
                    print(f"  - 该页包含 {len(image_list)} 个图像对象")
        
        doc.close()
        
    except Exception as e:
        print(f"PyMuPDF处理出错: {e}")
    
    return text_content

def analyze_disaster_content(text_content):
    """分析灾害相关内容"""
    disaster_keywords = [
        '台风', '暴雨', '洪水', '干旱', '地震', '火灾', '冰雹', '雷电', '大风', 
        '沙尘', '雾霾', '高温', '低温', '冻害', '雪灾', '寒潮', '热浪', '滑坡', 
        '泥石流', '山洪', '内涝', '渍涝', '风灾', '雹灾', '雷击', '灾害', '灾情',
        '受灾', '损失', '死亡', '失踪', '受伤', '倒塌', '损坏', '中断'
    ]
    
    location_keywords = [
        '省', '市', '县', '区', '镇', '乡', '村', '街道', '北京', '天津', '河北', 
        '山西', '内蒙古', '辽宁', '吉林', '黑龙江', '上海', '江苏', '浙江', 
        '安徽', '福建', '江西', '山东', '河南', '湖北', '湖南', '广东', '广西', 
        '海南', '重庆', '四川', '贵州', '云南', '西藏', '陕西', '甘肃', '青海', 
        '宁夏', '新疆'
    ]
    
    time_keywords = ['年', '月', '日', '时', '分']
    
    relevant_lines = []
    
    for entry in text_content:
        text = entry['text']
        
        # 检查是否包含相关关键词
        has_disaster = any(keyword in text for keyword in disaster_keywords)
        has_location = any(keyword in text for keyword in location_keywords)
        has_time = any(keyword in text for keyword in time_keywords)
        
        # 如果包含任何相关信息，则记录
        if has_disaster or has_location or has_time:
            entry_copy = entry.copy()
            entry_copy.update({
                'has_disaster': has_disaster,
                'has_location': has_location,
                'has_time': has_time
            })
            relevant_lines.append(entry_copy)
    
    return relevant_lines

def main():
    """主函数"""
    pdf_path = r"e:\untitled_demo1\disaster\气象灾害年鉴\灾害年鉴分析demo.pdf"
    output_file = r"e:\untitled_demo1\disaster\pymupdf_results.json"
    
    print(f"开始使用PyMuPDF分析: {pdf_path}")
    
    # 提取文本
    text_content = extract_text_with_pymupdf(pdf_path)
    print(f"\n总共提取了 {len(text_content)} 行文本")
    
    if text_content:
        # 分析相关内容
        relevant_lines = analyze_disaster_content(text_content)
        print(f"找到 {len(relevant_lines)} 行相关内容")
        
        # 保存结果
        results = {
            'extraction_method': 'PyMuPDF',
            'total_lines': len(text_content),
            'relevant_lines': len(relevant_lines),
            'sample_text': text_content[:20],  # 前20行作为示例
            'relevant_content': relevant_lines[:10]  # 前10行相关内容
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n结果已保存到: {output_file}")
        
        # 显示示例
        print("\n=== 提取的文本示例 ===")
        for i, entry in enumerate(text_content[:10]):
            print(f"第{entry['page']}页: {entry['text'][:100]}...")
        
        if relevant_lines:
            print("\n=== 相关内容示例 ===")
            for i, entry in enumerate(relevant_lines[:5]):
                print(f"第{entry['page']}页: {entry['text']}")
    else:
        print("\n未能提取到任何文本，这可能是一个纯图像PDF（扫描版）")
        print("建议使用OCR方法处理")

if __name__ == "__main__":
    main()