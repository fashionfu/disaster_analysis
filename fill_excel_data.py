import pandas as pd
import re
from datetime import datetime

def extract_disaster_data_for_excel():
    """从已提取的CSV数据中整理数据，填写到Excel表格中"""
    
    # 读取已提取的灾害事件数据
    csv_file = "灾害事件提取结果.csv"
    df_csv = pd.read_csv(csv_file, encoding='utf-8')
    
    # 准备Excel数据
    excel_data = []
    
    for index, row in df_csv.iterrows():
        # 提取时间信息
        time_info = row['时间']
        start_date = ""
        end_date = ""
        
        # 解析时间范围
        if '月' in time_info and '日' in time_info:
            # 提取月日信息
            if '-' in time_info or '至' in time_info or '到' in time_info:
                # 时间范围
                if '5月10-15日' in time_info:
                    start_date = "2022-05-10"
                    end_date = "2022-05-15"
                elif '6月5-10日' in time_info:
                    start_date = "2022-06-05"
                    end_date = "2022-06-10"
                elif '6月13-21日' in time_info:
                    start_date = "2022-06-13"
                    end_date = "2022-06-21"
                elif '1月20-22日' in time_info:
                    start_date = "2022-01-20"
                    end_date = "2022-01-22"
                elif '7月2日' in time_info:
                    start_date = "2022-07-02"
                    end_date = "2022-07-02"
                elif '7月8日' in time_info:
                    start_date = "2022-07-08"
                    end_date = "2022-07-08"
                elif '7月11日' in time_info:
                    start_date = "2022-07-11"
                    end_date = "2022-07-11"
                elif '8月24日' in time_info:
                    start_date = "2022-08-24"
                    end_date = "2022-08-24"
            else:
                # 单一时间点
                if '7月2日' in time_info:
                    start_date = "2022-07-02"
                    end_date = "2022-07-02"
        
        # 提取受灾区域
        location = row['地点']
        
        # 提取灾损情况
        damage_info = row['重大损失类型'] + ": " + row['详细描述']
        
        # 灾害类型映射
        disaster_type = row['事件类型']
        if '暴雨' in disaster_type or '洪涝' in disaster_type:
            disaster_type = "暴雨洪涝"
        elif '台风' in disaster_type:
            disaster_type = "台风"
        elif '寒潮' in disaster_type:
            disaster_type = "寒潮"
        elif '热带低压' in disaster_type:
            disaster_type = "热带低压"
        
        excel_data.append({
            '序号': index + 1,
            '灾害类型': disaster_type,
            '灾害过程的开始日期': start_date,
            '灾害过程的结束日期': end_date,
            '受灾区域': location,
            '灾损情况': damage_info[:200] + "..." if len(damage_info) > 200 else damage_info,  # 限制长度
            '图片1': "",  # 暂时为空
            '图片2': ""   # 暂时为空
        })
    
    return excel_data

def fill_excel_file():
    """填写Excel文件"""
    excel_file = "气象灾害_已填写.xlsx"
    
    # 获取要填写的数据
    data = extract_disaster_data_for_excel()
    
    # 创建新的Excel文件
    with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
        # 创建DataFrame，包含表头
        df = pd.DataFrame(data)
        
        # 写入Sheet1
        df.to_excel(writer, sheet_name='Sheet1', index=False)
        
        # 创建空的Sheet2和Sheet3以保持原有结构
        pd.DataFrame().to_excel(writer, sheet_name='Sheet2', index=False)
        pd.DataFrame().to_excel(writer, sheet_name='Sheet3', index=False)
    
    print(f"已成功创建并填写Excel文件: {excel_file}")
    print(f"填写了 {len(data)} 条灾害事件记录")
    
    # 显示填写的数据概览
    df = pd.DataFrame(data)
    print("\n填写的数据概览:")
    print(df[['序号', '灾害类型', '灾害过程的开始日期', '灾害过程的结束日期', '受灾区域']].to_string(index=False))

if __name__ == "__main__":
    fill_excel_file()