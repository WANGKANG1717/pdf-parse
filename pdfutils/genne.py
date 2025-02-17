import json
import os
import numpy as np 
import re

# 用于存储所有键的主题

topics = []
processed_topics=[]
# 递归函数，用于提取所有键
# def extract_keys(data):
    
#     if isinstance(data, dict):
#         for key, value in data.items():
#             print(f"Extracting key: {key}")
#             topics.append(key)
#             extract_keys(value)
#     elif isinstance(data, list):
#         for item in data:
#             extract_keys(item)
#     else:
#         print(f"Skipping non-dict and non-list item: {data}")  # 调试信息
#     return(topics)
#适用于如下格式{"229GD001_C_ARJ21飞机液压能源系统布局定义": ["文件工程指令\n文件名称： <br />\nARJ21 飞机液压能源系统布局定义 <br />\n<div style=\"text-align: center\"><img src=\"THIS_IS_FAKE_URL/915426e65c08fac3feb91a1b31b4131c11d4ad726590fa4be383bb5642127d27.jpg\"/></div> <br />\n<div style=\"text-align: center\"><img src=\"THIS_IS_FAKE_URL/e756f237b590dafd990574452f3f8a1663ec6374b4a2b688e9b822d7ca6b4530.jpg\"/></div> <br />\n发出229GD 001《ARJ21 飞机液压能源系统布局定义》C 版，代替229GD001ARJ21 飞机液压能源系统布局定义》B 版，供ARJ21 飞机设计有关部门使用。229GD001 C 版较B 版作了如下更改： <br />\n1、 根据目前状态，更新了系统的原理图； <br />\n",{"2 、 增加了系统回油压力等系统参数；": ["3、 对文中的文字等细节作了进一步的完善。 <br />\n<div style=\"text-align: center\"><img src=\"THIS_IS_FAKE_URL/06882ad073eed12533b33c4efbf0187aee8cf158fc4628dae1e2d18f29033e56.jpg\"/></div> <br />\n发布日期：2005-06-17前版日期：2004-8-18第1页共9 页 <br />\n文件名称： <br />\nARJ21 飞机液压能源系统布局定义\n1 范围\n2液压能源系统方案描述. <br />\n2.1 概述. <br />\n",{"2.2 液压能源系统方案": "",2.3 液压系统参数指示": "","2.4 电控元件": "","2.5 液压控制逻辑装置": "液压能源系统安装 <br />\n液压能源系统设备清单 <br />\n<div style=\"text-align: center\"><img src=\"THIS_IS_FAKE_URL/1ace7013f7f0d2689817ba71f101481fb431a66cbeca7ac275a387f316db4113.jpg\"/></div> <br />\n新型涡扇支线飞机项目技术报告\n1 范围\n本文给出了ARJ21 飞机液压能源系统的布局定义。 <br />"}],
def extract_keys(data):
    if isinstance(data, dict):
      for key in data.keys():
        # 使用正则表达式匹配并提取有效内容
        # 匹配模式：第n章 或 n. 或 第[中文数字]章
        #cleaned_key = re.sub(r'^第\d+章\s*|^\d+\.\s*|第[一二三四五六七八九十百千万]+章\s*', '', key)
        cleaned_key = re.sub(r'^第\s*\d+\s*章\s*', '', key)
        # 如果提取后的内容不为空，则添加到 topics 列表中
        if cleaned_key.strip():
            topics.append(cleaned_key.strip())
    return topics

def remove_empty_elements(topics):
    """
    使用列表推导式去除列表中的空元素。
    """
    return [topic for topic in topics if topic.strip()]  # 去除空字符串和只包含空格的元素

def get_dependency(content_tree: dict, out_path):
    # 提取所有键作为主题
    topics = extract_keys(content_tree)
    
    # 确定依赖关系
    dependencies = []
    
    # 使用正则表达式去除非汉字字符
    #processed_topics = [re.sub(r'[^\u4e00-\u9fff]', '', topic) for topic in topics]
    # 生成依赖关系列表
    topics=[re.sub(r'^第\d+章\s*|^\d+\.\s*|第[一二三四五六七八九十百千万]+章\s*', '', topic) for topic in topics]
    topics=[re.sub(r'^\d+\s*\.\s*', '', topic) for topic in topics]
    topics=[re.sub(r'^\d+\s*', '', topic)for topic in topics]
    chinese_numbers = "一二三四五六七八九十百千"
    topics=[re.sub(rf'^第[{chinese_numbers}]+节\s*', '', topic)for topic in topics]
    topics=[re.sub(rf'^第\d+节\s*', '', topic)for topic in topics]
    topics = remove_empty_elements(topics)
    dependencies = [f"{i}_{i+1}" for i in range(len(topics)-1)]
    # 生成输出 JSON 文件的内容
    output_data = {
        "topics": topics,
        "dependence": dependencies
    }
    
    # 将输出数据写入 JSON 文件（这里为了演示，直接打印输出数据）
    # 您可以根据需要将其写入文件
    #print(json.dumps(output_data, ensure_ascii=False, indent=4))

    #output_file_name = 'topics.json'
    #folder_path='/data/xietao/TX/xrm/test/output'
    #output_file_path = os.path.join(folder_path, output_file_name)
    #output_file_path = os.path.join(folder_path, file_name)
    with open(f"{out_path}/relation.json", 'w', encoding='utf-8') as output_file:
         json.dump(output_data, output_file, ensure_ascii=False, indent=4)

print(f"所有键已成功提取并保存")






# 示例使用
if __name__ == "__main__":
    # 假设您已经有一个名为 content_tree 的字典，它包含了您的 JSON 数据
    # 这里为了演示，我们使用一个简化的字典结构
   folder_path = '/data/xietao/TX/xrm/test/topic-output'
   #file_name = '计算机网络（第4版）_cleaned_extracted.json'
   #file_name = '机械工程现代控制理论_cleaned_extracted.json'
   #file_name = '机器学习导论_cleaned_extracted.json'
   #file_name = '工程制图（第2版）_cleaned_extracted.json'
   #file_name = '数据库系统概论_cleaned_extracted.json'
   #file_name = '计算影像学超声诊断学_cleaned_extracted.json'
   #file_name = '软件工程_cleaned_extracted.json'
   #file_name = '深度探索 C++ 对象模型_cleaned_extracted.json'
   #file_name = '统计学习方法_cleaned_extracted.json'
   #file_name = '物理治疗学全书_cleaned_extracted.json'
   #file_name = '应用随机过程概率模型导论_cleaned_extracted.json'
   #file_name = '组合数学（原书第4版）Brualdi——计算机科学丛书_cleaned_extracted.json'
   #file_name = 'Modern Operating Systems (第4版)_cleaned_extracted.json'
   file_name = 'python计算机视觉_cleaned_extracted.json'
   file_path = os.path.join(folder_path, file_name)

# 读取JSON文件
with open(file_path, 'r', encoding='utf-8') as file:
    content_tree = json.load(file)
    
    # 调用函数
    get_dependency(content_tree)