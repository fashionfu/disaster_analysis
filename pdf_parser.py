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

def search_vector_tile_content(text, pdf_name):
    """搜索矢量切片相关内容"""
    # 定义搜索关键词
    keywords = [
        '矢量切片', '矢量瓦片', 'vector tile', 'vector tiles',
        '切片服务', '瓦片服务', 'tile service',
        'mvt', 'pbf', 'mapbox vector tile',
        '发布服务', '服务发布', 'publish service',
        '切片发布', '瓦片发布'
    ]
    
    results = []
    lines = text.split('\n')
    
    for i, line in enumerate(lines):
        for keyword in keywords:
            if keyword.lower() in line.lower():
                # 获取上下文（前后各2行）
                start = max(0, i - 2)
                end = min(len(lines), i + 3)
                context = '\n'.join(lines[start:end])
                
                results.append({
                    'keyword': keyword,
                    'line_number': i + 1,
                    'context': context,
                    'line': line.strip()
                })
                break  # 避免同一行匹配多个关键词
    
    return results

def main():
    pdf_files = [
        ('e:\\untitled_demo1\\GeoScene 5.1白皮书_V1.0 (1).pdf', 'GeoScene 5.1白皮书'),
        ('e:\\untitled_demo1\\GeoScene Pro 5.1 单机版安装及许可操作手册.pdf', 'GeoScene Pro 5.1 安装手册')
    ]
    
    all_results = {}
    
    for pdf_path, pdf_name in pdf_files:
        if os.path.exists(pdf_path):
            print(f"正在处理: {pdf_name}")
            text = extract_text_from_pdf(pdf_path)
            if text:
                results = search_vector_tile_content(text, pdf_name)
                all_results[pdf_name] = results
                print(f"在 {pdf_name} 中找到 {len(results)} 个相关条目")
            else:
                print(f"无法提取 {pdf_name} 的文本内容")
        else:
            print(f"文件不存在: {pdf_path}")
    
    # 生成报告
    report = "# GeoScene 矢量切片服务相关内容分析报告\n\n"
    report += "## 搜索概要\n\n"
    
    total_found = sum(len(results) for results in all_results.values())
    report += f"总共在两个PDF文件中找到 **{total_found}** 个与矢量切片服务相关的条目。\n\n"
    
    for pdf_name, results in all_results.items():
        report += f"### {pdf_name}\n\n"
        if results:
            report += f"找到 {len(results)} 个相关条目：\n\n"
            for i, result in enumerate(results, 1):
                report += f"#### 条目 {i}\n\n"
                report += f"**关键词**: {result['keyword']}\n\n"
                report += f"**行号**: {result['line_number']}\n\n"
                report += f"**内容**:\n```\n{result['context']}\n```\n\n"
                report += "---\n\n"
        else:
            report += "未找到相关内容。\n\n"
    
    # 保存报告
    report_path = 'e:\\untitled_demo1\\GeoScene矢量切片服务分析报告.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n分析完成！报告已保存到: {report_path}")
    return all_results

if __name__ == "__main__":
    main()