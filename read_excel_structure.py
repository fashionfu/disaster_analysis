#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
读取Excel文件结构脚本
分析气象灾害.xlsx文件的结构，了解需要填写的行列
"""

import pandas as pd
import os

def read_excel_structure(excel_file_path: str):
    """
    读取Excel文件结构
    """
    if not os.path.exists(excel_file_path):
        print(f"错误：找不到文件 {excel_file_path}")
        return
    
    try:
        # 读取所有工作表
        excel_file = pd.ExcelFile(excel_file_path)
        print(f"Excel文件包含的工作表: {excel_file.sheet_names}")
        
        for sheet_name in excel_file.sheet_names:
            print(f"\n=== 工作表: {sheet_name} ===")
            
            # 读取工作表内容
            df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
            
            print(f"行数: {len(df)}")
            print(f"列数: {len(df.columns)}")
            print(f"列名: {list(df.columns)}")
            
            # 显示前几行数据
            print("\n前5行数据:")
            print(df.head())
            
            # 显示数据类型
            print("\n数据类型:")
            print(df.dtypes)
            
            # 检查空值
            print("\n空值统计:")
            print(df.isnull().sum())
            
            print("\n" + "="*50)
            
    except Exception as e:
        print(f"读取Excel文件时出错: {e}")

def main():
    excel_file_path = r'e:\untitled_demo1\disaster\气象灾害.xlsx'
    read_excel_structure(excel_file_path)

if __name__ == '__main__':
    main()