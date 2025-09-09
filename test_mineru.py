#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用MinerU处理PDF文件的简化脚本
"""

import os
import sys
from pathlib import Path

# 设置环境变量使用ModelScope源
os.environ['MINERU_MODEL_SOURCE'] = "modelscope"

# 添加MinerU路径到sys.path
mineru_path = Path("e:/untitled_demo1/disaster/MinerU-master/MinerU-master")
sys.path.insert(0, str(mineru_path))

try:
    from demo.demo import parse_doc
    
    def main():
        # 输入PDF文件路径
        pdf_file = Path("e:/untitled_demo1/disaster/灾害年鉴分析demo.pdf")
        
        # 输出目录
        output_dir = "e:/untitled_demo1/disaster/mineru_output"
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"开始处理PDF文件: {pdf_file}")
        print(f"输出目录: {output_dir}")
        
        # 调用MinerU解析
        parse_doc(
            path_list=[pdf_file],
            output_dir=output_dir,
            lang="ch",  # 中文
            backend="pipeline",  # 使用pipeline模式
            method="auto"
        )
        
        print("PDF处理完成！")
        
except ImportError as e:
    print(f"导入MinerU模块失败: {e}")
    print("请确保MinerU已正确安装")
except Exception as e:
    print(f"处理过程中出现错误: {e}")

if __name__ == "__main__":
    main()