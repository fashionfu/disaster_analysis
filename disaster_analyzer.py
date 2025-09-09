import pypdf
import re
import os

def extract_text_from_pdf(pdf_path):
    """从PDF文件中提取文本"""
    try:
        with open(pdf_path, 'rb') as file:
            reader = pypdf.PdfReader(file)
            text = ""
            for page_num, page in enumerate(reader.pages):
                try:
                    page_text = page.extract_text()
                    text += f"\n--- 第{page_num + 1}页 ---\n{page_text}"
                except Exception as e:
                    print(f"提取第{page_num + 1}页时出错: {e}")
                    continue
            return text
    except Exception as e:
        print(f"读取PDF文件 {pdf_path} 时出错: {e}")
        return None

def search_disaster_content(text):
    """搜索包含省市的灾害信息"""
    # 定义省市关键词
    provinces = [
        '北京', '天津', '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江',
        '上海', '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南',
        '湖北', '湖南', '广东', '广西', '海南', '重庆', '四川', '贵州',
        '云南', '西藏', '陕西', '甘肃', '青海', '宁夏', '新疆', '台湾', '香港', '澳门'
    ]
    
    # 定义灾害关键词
    disasters = [
        '洪水', '洪涝', '干旱', '台风', '暴雨', '暴雪', '冰雹', '雷电',
        '大风', '沙尘暴', '高温', '低温', '冰冻', '霜冻', '雾霾', '地震',
        '滑坡', '泥石流', '风暴潮', '海啸', '森林火灾', '草原火灾',
        '病虫害', '赤潮', '咸潮', '龙卷风', '冰雨', '雪灾', '旱灾', '涝灾'
    ]
    
    results = []
    lines = text.split('\n')
    
    for i, line in enumerate(lines):
        line_clean = line.strip()
        if not line_clean:
            continue
            
        # 检查是否包含省市名称
        has_province = any(province in line_clean for province in provinces)
        
        # 检查是否包含灾害关键词
        has_disaster = any(disaster in line_clean for disaster in disasters)
        
        # 如果同时包含省市和灾害信息
        if has_province and has_disaster:
            # 获取上下文（前后各2行）
            start = max(0, i - 2)
            end = min(len(lines), i + 3)
            context = '\n'.join(lines[start:end])
            
            # 找出具体的省市和灾害类型
            found_provinces = [p for p in provinces if p in line_clean]
            found_disasters = [d for d in disasters if d in line_clean]
            
            results.append({
                'line_number': i + 1,
                'provinces': found_provinces,
                'disasters': found_disasters,
                'content': line_clean,
                'context': context
            })
    
    return results

def analyze_disaster_statistics(results):
    """分析灾害统计信息"""
    province_count = {}
    disaster_count = {}
    
    for result in results:
        # 统计省份出现次数
        for province in result['provinces']:
            province_count[province] = province_count.get(province, 0) + 1
        
        # 统计灾害类型出现次数
        for disaster in result['disasters']:
            disaster_count[disaster] = disaster_count.get(disaster, 0) + 1
    
    return province_count, disaster_count

def main():
    pdf_path = 'e:\\untitled_demo1\\2004.pdf'
    
    if not os.path.exists(pdf_path):
        print(f"文件不存在: {pdf_path}")
        return
    
    print("正在处理: 2004年中国气象灾害年鉴")
    text = extract_text_from_pdf(pdf_path)
    
    if not text:
        print("无法提取PDF文本内容")
        return
    
    print("正在搜索包含省市的灾害信息...")
    results = search_disaster_content(text)
    print(f"找到 {len(results)} 个包含省市灾害信息的条目")
    
    if not results:
        print("未找到相关内容")
        return
    
    # 分析统计信息
    province_count, disaster_count = analyze_disaster_statistics(results)
    
    # 生成报告
    report = "# 2004年中国气象灾害年鉴 - 省市灾害信息分析报告\n\n"
    report += "## 搜索概要\n\n"
    report += f"总共找到 **{len(results)}** 个包含具体省市灾害信息的条目。\n\n"
    
    # 省份统计
    report += "## 省份灾害统计\n\n"
    if province_count:
        sorted_provinces = sorted(province_count.items(), key=lambda x: x[1], reverse=True)
        report += "| 省份 | 出现次数 |\n"
        report += "|------|----------|\n"
        for province, count in sorted_provinces[:20]:  # 显示前20个
            report += f"| {province} | {count} |\n"
        report += "\n"
    
    # 灾害类型统计
    report += "## 灾害类型统计\n\n"
    if disaster_count:
        sorted_disasters = sorted(disaster_count.items(), key=lambda x: x[1], reverse=True)
        report += "| 灾害类型 | 出现次数 |\n"
        report += "|----------|----------|\n"
        for disaster, count in sorted_disasters:
            report += f"| {disaster} | {count} |\n"
        report += "\n"
    
    # 详细条目
    report += "## 详细灾害信息条目\n\n"
    for i, result in enumerate(results[:50], 1):  # 显示前50个条目
        report += f"### 条目 {i}\n\n"
        report += f"**页面行号**: {result['line_number']}\n\n"
        report += f"**涉及省份**: {', '.join(result['provinces'])}\n\n"
        report += f"**灾害类型**: {', '.join(result['disasters'])}\n\n"
        report += f"**内容**: {result['content']}\n\n"
        report += f"**上下文**:\n```\n{result['context']}\n```\n\n"
        report += "---\n\n"
    
    if len(results) > 50:
        report += f"\n*注：由于条目过多，仅显示前50个条目。总共有{len(results)}个条目。*\n\n"
    
    # 保存报告
    report_path = 'e:\\untitled_demo1\\2004年气象灾害省市信息分析报告.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n分析完成！报告已保存到: {report_path}")
    return results

if __name__ == "__main__":
    main()