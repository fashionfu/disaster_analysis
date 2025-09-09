# POI类型映射脚本详细说明文档

## 概述

这是一个用于将POI（兴趣点）数据的类型字段映射到标准代码的Python脚本。该脚本能够处理电子地图数据规范样式表，将非标准的POI类型名称映射到标准化的代码体系。

## 脚本基本信息

- **文件名**: POI类型映射脚本 - 0908版本
- **主要功能**: 根据电子地图数据规范样式表，将POI数据的type列内容映射到标准代码
- **修复问题**: csv模块导入问题和其他编码问题

## 导入模块详解

```python
import os                    # 操作系统接口，用于文件路径操作
import pandas as pd          # 数据处理库，用于CSV文件读取和DataFrame操作
import re                    # 正则表达式库，用于解析映射文件中的表格格式
import csv                   # CSV文件处理库，用于更精细的CSV读取控制
from typing import Dict, List, Tuple, Optional  # 类型提示，提高代码可读性
from io import StringIO      # 字符串IO，用于将字符串转换为文件对象
import difflib               # 字符串差异比较库，用于模糊匹配
```

## 配置路径设置

```python
# 配置路径
BASE_DIR = r"E:\demo\数据更改"  # 基础目录路径
POI_FOLDER = os.path.join(BASE_DIR, "333（SJZSJ 333-2025）全国 POI 兴趣点数据分享")  # POI数据文件夹
MAPPING_CSV = os.path.join(BASE_DIR, "电子地图样式表0908.csv")  # 映射规则文件
OUTPUT_FOLDER = os.path.join(BASE_DIR, "POI_标准化数据_0908")  # 输出文件夹
```

## POITypeMapper类详解

### 类初始化

```python
class POITypeMapper:
    def __init__(self, mapping_csv_path: str):
        self.mapping_csv_path = mapping_csv_path  # 映射文件路径
        self.code_mapping: Dict[str, Tuple[str, str, str]] = {}  # 精确映射字典
        self.fuzzy_mapping: Dict[str, Tuple[str, str, str]] = {}  # 模糊匹配缓存
        self.load_mapping_data()  # 加载映射数据
```

**数据结构说明**:
- `code_mapping`: 存储精确映射关系，格式为 `{中文名: (代码, 英文名, 描述)}`
- `fuzzy_mapping`: 存储模糊匹配的缓存结果，避免重复计算

### load_mapping_data() 方法详解

这是核心方法之一，负责从规范样式表CSV文件中加载映射数据。

#### 文件读取部分

```python
def load_mapping_data(self):
    """从规范样式表CSV文件中加载映射数据"""
    if not os.path.exists(self.mapping_csv_path):
        print(f"[ERROR] 映射文件不存在: {self.mapping_csv_path}")
        return
    
    try:
        # 首先尝试UTF-8编码
        with open(self.mapping_csv_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except:
        try:
            # 如果UTF-8失败，尝试GB18030编码
            with open(self.mapping_csv_path, 'r', encoding='gb18030') as f:
                content = f.read()
        except Exception as e:
            print(f"[ERROR] 无法读取映射文件: {e}")
            return
```

**编码处理策略**:
1. 优先使用UTF-8编码
2. 如果失败，回退到GB18030编码
3. 确保能够处理中文内容的文件

#### 正则表达式解析

```python
# 使用正则表达式解析表格格式的映射数据
# 匹配格式: | 代码 | 英文名称 | 中文名称 |
pattern = r'\|\s*(\d{4})\s*\|\s*([a-zA-Z][a-zA-Z0-9_]*)\s*,?\s*\|\s*([^,|\n]+?)\s*,?\s*\|'
matches = re.findall(pattern, content)
```

**正则表达式详解**:
- `\|\s*(\d{4})\s*\|`: 匹配4位数字代码，前后有管道符和可能的空格
- `\s*([a-zA-Z][a-zA-Z0-9_]*)\s*,?\s*\|`: 匹配英文名称（字母开头，可包含数字和下划线）
- `\s*([^,|\n]+?)\s*,?\s*\|`: 匹配中文名称（不包含逗号、管道符和换行符）

#### 数据存储

```python
for code, en_name, zh_name in matches:
    # 清理中文名称
    zh_name = zh_name.strip()
    en_name = en_name.strip()
    code = code.strip()
    
    # 过滤掉表头和无效数据
    if zh_name and zh_name not in ['代码', '英文名称', '中文名称', '样式推荐类型', '比例尺', '描述']:
        self.code_mapping[zh_name] = (code, en_name, f"{code}|{en_name}|{zh_name}")
        print(f"[DEBUG] 添加映射: {zh_name} -> {code} ({en_name})")
```

**数据处理逻辑**:
1. 清理字符串两端的空白字符
2. 过滤掉表头行和无效数据
3. 将映射关系存储到字典中
4. 输出调试信息

#### CSV格式兼容处理

```python
# 额外处理一些特殊格式的数据
# 匹配另一种格式: 代码,英文名称,中文名称,描述,样式推荐类型
lines = content.split('\n')
for line in lines:
    if ',' in line and not line.startswith('|'):
        parts = [p.strip() for p in line.split(',')]
        if len(parts) >= 3:
            # 检查第一部分是否为4位代码
            if parts[0].isdigit() and len(parts[0]) == 4:
                code = parts[0]
                en_name = parts[1] if len(parts) > 1 else ""
                zh_name = parts[2] if len(parts) > 2 else ""
                
                if zh_name and zh_name not in ['代码', '英文名称', '中文名称']:
                    self.code_mapping[zh_name] = (code, en_name, f"{code}|{en_name}|{zh_name}")
                    print(f"[DEBUG] 添加映射(CSV格式): {zh_name} -> {code} ({en_name})")
```

**兼容性处理**:
- 支持表格格式（管道符分隔）
- 支持CSV格式（逗号分隔）
- 自动识别4位数字代码
- 处理不同列数的数据

### find_best_match() 方法详解

这是模糊匹配的核心方法，用于查找最佳匹配的标准类型。

#### 方法签名和参数

```python
def find_best_match(self, poi_type: str, threshold: float = 0.6) -> Optional[Tuple[str, str, str, float]]:
    """使用模糊匹配查找最佳匹配的标准类型"""
```

**参数说明**:
- `poi_type`: 待匹配的POI类型字符串
- `threshold`: 匹配阈值，默认0.6（60%相似度）

**返回值**:
- 成功匹配: `(代码, 英文名, 原始类型, 匹配分数)`
- 无匹配: `None`

#### 精确匹配检查

```python
if not poi_type or poi_type.strip() == '':
    return None

poi_type = poi_type.strip()

# 首先尝试精确匹配
if poi_type in self.code_mapping:
    code, en_name, desc = self.code_mapping[poi_type]
    return (code, en_name, poi_type, 1.0)
```

**精确匹配逻辑**:
1. 检查输入是否为空
2. 去除首尾空白字符
3. 在映射字典中查找完全匹配
4. 如果找到，返回100%匹配度

#### 缓存检查

```python
# 检查缓存
if poi_type in self.fuzzy_mapping:
    code, en_name, desc = self.fuzzy_mapping[poi_type]
    return (code, en_name, desc, 0.8)  # 缓存的匹配度设为0.8
```

**缓存机制**:
- 避免重复计算相同的模糊匹配
- 提高处理效率
- 缓存匹配度设为0.8

#### 模糊匹配算法

```python
# 模糊匹配
best_match = None
best_score = 0.0

for std_name in self.code_mapping.keys():
    # 使用不同的匹配策略
    scores = []
    
    # 1. 序列匹配
    seq_score = difflib.SequenceMatcher(None, poi_type, std_name).ratio()
    scores.append(seq_score)
    
    # 2. 包含关系匹配
    if poi_type in std_name or std_name in poi_type:
        contain_score = 0.8
        scores.append(contain_score)
    
    # 3. 关键词匹配
    poi_chars = set(poi_type)
    std_chars = set(std_name)
    if poi_chars & std_chars:  # 有交集
        keyword_score = len(poi_chars & std_chars) / len(poi_chars | std_chars)
        scores.append(keyword_score)
    
    # 取最高分
    max_score = max(scores) if scores else 0.0
    
    if max_score > best_score and max_score >= threshold:
        best_score = max_score
        best_match = (std_name, max_score)
```

**多策略匹配算法**:

1. **序列匹配** (`difflib.SequenceMatcher`):
   - 计算两个字符串的相似度
   - 基于最长公共子序列算法
   - 返回0-1之间的相似度分数

2. **包含关系匹配**:
   - 检查一个字符串是否包含另一个
   - 如果包含，给予0.8的固定分数
   - 处理部分匹配的情况

3. **关键词匹配**:
   - 计算字符集合的交集与并集比例
   - 公式: `交集大小 / 并集大小`
   - 衡量字符级别的相似度

4. **分数选择策略**:
   - 取三种策略中的最高分
   - 只有超过阈值的匹配才被接受
   - 选择分数最高的匹配结果

### process_type_hierarchy() 方法详解

处理分层级的类型字符串，支持用分号分隔的多级类型。

```python
def process_type_hierarchy(self, type_str: str) -> Tuple[str, str, str, float]:
    """处理分层级的类型字符串（用分号分隔）"""
    if pd.isna(type_str) or not type_str:
        return '', '', '', 0.0
    
    # 分割类型层级
    types = [t.strip() for t in str(type_str).replace('；', ';').split(';') if t.strip()]
    
    # 从最具体的类型开始匹配（通常是最后一个）
    for type_item in reversed(types):
        match_result = self.find_best_match(type_item)
        if match_result:
            return match_result
    
    # 如果都没匹配到，返回原始的第一个类型
    first_type = types[0] if types else ''
    return '', '', first_type, 0.0
```

**处理逻辑**:
1. 检查输入是否为空或NaN
2. 统一分号格式（中文分号转英文分号）
3. 按分号分割并清理空白字符
4. 从最具体的类型开始匹配（倒序）
5. 如果找到匹配，立即返回结果
6. 如果都没匹配，返回第一个原始类型

### try_decode_csv() 方法详解

尝试用多种编码读取CSV文件，确保能够处理不同编码的文件。

```python
def try_decode_csv(self, file_path: str) -> Tuple[Optional[pd.DataFrame], str]:
    """尝试用多种编码读取CSV文件"""
    encodings = ['gb18030', 'gbk', 'utf-8', 'utf-8-sig', 'latin1']
    
    for encoding in encodings:
        try:
            # 先读取为字节，再解码
            with open(file_path, 'rb') as f:
                raw_data = f.read()
            
            text_data = raw_data.decode(encoding)
            
            # 使用更健壮的CSV读取参数
            df = pd.read_csv(
                StringIO(text_data), 
                on_bad_lines='skip',
                quoting=csv.QUOTE_NONE,
                engine='python'
            )
            return df, encoding
        except Exception as e:
            continue
```

**编码尝试顺序**:
1. `gb18030`: 中文编码，支持所有中文字符
2. `gbk`: 中文编码的简化版本
3. `utf-8`: 国际标准编码
4. `utf-8-sig`: 带BOM的UTF-8编码
5. `latin1`: 西欧编码，作为最后的备选

**CSV读取参数**:
- `on_bad_lines='skip'`: 跳过有问题的行
- `quoting=csv.QUOTE_NONE`: 不使用引号
- `engine='python'`: 使用Python引擎，更稳定

#### 容错处理

```python
# 如果所有编码都失败，尝试忽略错误并使用更宽松的参数
try:
    with open(file_path, 'rb') as f:
        raw_data = f.read()
    text_data = raw_data.decode('gb18030', errors='ignore')
    
    # 使用最宽松的读取参数
    df = pd.read_csv(
        StringIO(text_data), 
        on_bad_lines='skip',
        quoting=csv.QUOTE_NONE,
        engine='python',
        sep=',',
        quotechar='"',
        doublequote=True,
        escapechar='\\'
    )
    return df, 'gb18030-ignore'
except Exception as e:
    print(f"[ERROR] 无法读取文件 {file_path}: {e}")
    return None, 'failed'
```

**容错策略**:
- 使用`errors='ignore'`忽略解码错误
- 使用最宽松的CSV读取参数
- 如果仍然失败，返回None

### process_poi_file() 方法详解

处理单个POI CSV文件，这是文件处理的核心方法。

#### 文件读取和验证

```python
def process_poi_file(self, input_path: str, output_path: str) -> bool:
    """处理单个POI CSV文件"""
    print(f"[INFO] 开始处理文件: {os.path.basename(input_path)}")
    
    # 读取CSV文件
    df, encoding = self.try_decode_csv(input_path)
    if df is None:
        print(f"[ERROR] 无法读取文件: {input_path}")
        return False
    
    print(f"[INFO] 使用编码 {encoding} 成功读取文件，共 {len(df)} 行数据")
```

#### 类型列查找

```python
# 查找type列
type_col = None
for col in df.columns:
    if 'type' in str(col).lower() or '类型' in str(col):
        type_col = col
        break

if type_col is None:
    print(f"[WARN] 未找到type列，跳过文件: {input_path}")
    return False

print(f"[INFO] 找到类型列: {type_col}")
```

**列查找逻辑**:
- 不区分大小写查找包含"type"的列
- 查找包含"类型"的列
- 如果找不到，跳过该文件

#### 类型映射处理

```python
# 处理类型映射
std_codes = []
std_names_en = []
std_names_zh = []
match_scores = []

for idx, row in df.iterrows():
    type_value = row[type_col]
    code, en_name, zh_name, score = self.process_type_hierarchy(type_value)
    
    std_codes.append(code)
    std_names_en.append(en_name)
    std_names_zh.append(zh_name)
    match_scores.append(score)
    
    # 每1000行打印一次进度
    if (idx + 1) % 1000 == 0:
        print(f"[INFO] 已处理 {idx + 1}/{len(df)} 行")
```

**处理流程**:
1. 遍历每一行数据
2. 调用`process_type_hierarchy`处理类型字符串
3. 收集映射结果到列表中
4. 每1000行显示进度信息

#### 结果保存

```python
# 添加新列
df['std_code'] = std_codes
df['std_name_en'] = std_names_en
df['std_name_zh'] = std_names_zh
df['match_score'] = match_scores

# 保存结果
try:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"[INFO] 成功保存映射结果: {output_path}")
    
    # 统计映射结果
    mapped_count = sum(1 for score in match_scores if score > 0)
    print(f"[INFO] 映射统计: {mapped_count}/{len(df)} 条记录成功映射 ({mapped_count/len(df)*100:.1f}%)")
    
    return True
except Exception as e:
    print(f"[ERROR] 保存文件失败: {e}")
    return False
```

**新增列说明**:
- `std_code`: 标准代码
- `std_name_en`: 标准英文名称
- `std_name_zh`: 标准中文名称
- `match_score`: 匹配分数

### process_all_poi_files() 方法详解

批量处理文件夹中的所有POI CSV文件。

```python
def process_all_poi_files(self, input_folder: str, output_folder: str):
    """处理文件夹中的所有POI CSV文件"""
    if not os.path.exists(input_folder):
        print(f"[ERROR] 输入文件夹不存在: {input_folder}")
        return
    
    # 创建输出文件夹
    os.makedirs(output_folder, exist_ok=True)
    
    # 获取所有CSV文件
    csv_files = [f for f in os.listdir(input_folder) if f.lower().endswith('.csv')]
    
    if not csv_files:
        print(f"[WARN] 在文件夹 {input_folder} 中未找到CSV文件")
        return
    
    print(f"[INFO] 找到 {len(csv_files)} 个CSV文件")
```

**文件发现逻辑**:
1. 检查输入文件夹是否存在
2. 创建输出文件夹
3. 查找所有.csv文件（不区分大小写）
4. 如果没有找到文件，输出警告

#### 批量处理循环

```python
success_count = 0
for i, filename in enumerate(csv_files, 1):
    print(f"\n[INFO] 处理进度: {i}/{len(csv_files)} - {filename}")
    
    input_path = os.path.join(input_folder, filename)
    # 生成输出文件名
    base_name = os.path.splitext(filename)[0]
    output_filename = f"{base_name}_mapped.csv"
    output_path = os.path.join(output_folder, output_filename)
    
    if self.process_poi_file(input_path, output_path):
        success_count += 1

print(f"\n[INFO] 处理完成！成功处理 {success_count}/{len(csv_files)} 个文件")
print(f"[INFO] 输出文件夹: {output_folder}")
```

**处理流程**:
1. 遍历每个CSV文件
2. 生成输出文件名（添加"_mapped"后缀）
3. 调用`process_poi_file`处理单个文件
4. 统计成功处理的文件数量
5. 输出最终统计信息

## 主函数详解

```python
def main():
    """主函数"""
    print("=== POI类型映射工具 - 0908版本 ===")
    print(f"输入文件夹: {POI_FOLDER}")
    print(f"映射文件: {MAPPING_CSV}")
    print(f"输出文件夹: {OUTPUT_FOLDER}")
    
    # 创建映射器
    mapper = POITypeMapper(MAPPING_CSV)
    
    if not mapper.code_mapping:
        print("[ERROR] 未能加载映射数据，程序退出")
        return
    
    # 处理所有文件
    mapper.process_all_poi_files(POI_FOLDER, OUTPUT_FOLDER)
    
    print("\n=== 处理完成 ===")
```

**主函数流程**:
1. 显示配置信息
2. 创建POITypeMapper实例
3. 检查映射数据是否加载成功
4. 调用批量处理方法
5. 显示完成信息

## 脚本特点总结

### 1. 健壮性
- 多编码支持，确保能读取各种编码的文件
- 容错处理，跳过有问题的行
- 详细的错误信息和进度提示

### 2. 灵活性
- 支持多种文件格式（表格格式和CSV格式）
- 支持分层级类型处理
- 可配置的匹配阈值

### 3. 效率
- 模糊匹配缓存机制
- 批量处理支持
- 进度显示

### 4. 准确性
- 多策略匹配算法
- 精确匹配优先
- 匹配分数评估

## 使用建议

1. **映射文件格式**: 确保映射文件包含代码、英文名称、中文名称三列
2. **POI文件格式**: 确保POI文件包含类型列（列名包含"type"或"类型"）
3. **编码问题**: 如果遇到编码问题，脚本会自动尝试多种编码
4. **性能优化**: 对于大文件，脚本会显示处理进度
5. **结果验证**: 检查输出文件中的匹配分数，评估映射质量

## 输出文件说明

处理后的文件将包含以下新增列：
- `std_code`: 标准代码（4位数字）
- `std_name_en`: 标准英文名称
- `std_name_zh`: 标准中文名称
- `match_score`: 匹配分数（0-1之间，1表示完全匹配）

通过检查`match_score`列可以评估映射的质量，分数越高表示匹配越准确。
