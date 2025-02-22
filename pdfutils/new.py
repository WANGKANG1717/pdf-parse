import json
import os
import numpy as np 
import re
import requests
import itertools
from kfs.config import REMOTE_LLM_HOST, REMOTE_LLM_PORT
#from zhipuai import ZhipuAI
#import GLM3

# 用于存储所有键的主题
topics = []
processed_topics = []

# def get_ai_response_glm4(prompt):
#     # 初始化智谱AI客户端
#     client = ZhipuAI(api_key="")  # 请替换成您的APIKey

#     # 调用智谱AI的同步接口
#     response = client.chat.completions.create(
#         model="glm-4",  # 指定模型名称
#         messages=[
#             {"role": "user", "content": prompt},
#         ]
#     )

#     # 返回AI生成的内容
#     return response.choices[0].message
# tokenizer = AutoTokenizer.from_pretrained("/data/xietao/TX/ChatGLM3/chatglm3-6b", trust_remote_code=True)
# model = AutoModel.from_pretrained("/data/xietao/TX/ChatGLM3/chatglm3-6b", trust_remote_code=True, device='cuda')
# model = model.eval()
#response, history = model.chat(tokenizer, "你好\n\n", history=[])
#print(response)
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
    topics = []
    if isinstance(data, dict):
      for key in data.keys():
        topics.append(key)
        # 使用正则表达式匹配并提取有效内容
        # 匹配模式：第n章 或 n. 或 第[中文数字]章
        #cleaned_key = re.sub(r'^第\d+章\s*|^\d+\.\s*|第[一二三四五六七八九十百千万]+章\s*', '', key)
        # cleaned_key = re.sub(r'^第\s*\d+\s*章\s*', '', key)
        # # 如果提取后的内容不为空，则添加到 topics 列表中
        # if cleaned_key.strip():
        #     topics.append(cleaned_key.strip())
    elif isinstance(data, list):
        for data_ in data:
            topics.extend(extract_keys(data_))
            
    return topics

def remove_empty_elements(topics):
    """
    使用列表推导式去除列表中的空元素。
    """
    return [topic for topic in topics if topic.strip()]  # 去除空字符串和只包含空格的元素

#检测关系是否成环并处理
# def detect_cycle_and_remove_edge(dependence):
#     """
#     检测依赖关系列表中是否存在环，并删除环中的最小序号和最大序号之间的依赖关系。
#     """
#     # 将依赖关系转换为图的邻接表表示
#     graph = {}
#     for dep in dependence:
#         start, end = map(int, dep.split('_'))
#         if start not in graph:
#             graph[start] = []
#         if end not in graph:
#             graph[end] = []
#         graph[start].append(end)

#     # 检测环并记录路径
#     visited = set()
#     recursion_stack = set()
#     cycle_path = []

#     def dfs(node, path):
#         visited.add(node)
#         recursion_stack.add(node)
#         path.append(node)
        
#         if node in graph:
#             for neighbor in graph[node]:
#                 if neighbor not in visited:
#                     if dfs(neighbor, path):
#                         return True
#                 elif neighbor in recursion_stack:
#                     # 发现环，记录环的路径
#                     cycle_start = path.index(neighbor)
#                     cycle_path.extend(path[cycle_start:])
#                     return True
        
#         recursion_stack.remove(node)
#         return False

#     # 遍历所有节点检测环
#     for node in graph:
#         if node not in visited:
#             path = []
#             if dfs(node, path):
#                 break

#     # 如果检测到环，处理环中的依赖关系
#     if cycle_path:
#         min_node = min(cycle_path)
#         max_node = max(cycle_path)
#         edge_to_remove = f"{min_node}_{max_node}"
#         dependence.remove(edge_to_remove)
#         print(f"检测到环并删除依赖关系: {edge_to_remove}")
#     else:
#         print("未检测到环，无需删除依赖关系。")

#     return dependence

def detect_cycle_and_remove_edge(dependence):
    """
    改进版环检测算法：
    1. 修正环路径记录方式，确保包含完整闭环
    2. 支持双向边检测（无向图特性）
    3. 优化边删除逻辑
    """
    # 构建无向图的邻接表
    graph = {}
    edges = set()  # 使用集合保存原始边关系
    for dep in dependence:
        start, end = sorted(map(int, dep.split('_')))  # 统一边顺序
        if start not in graph:
            graph[start] = []
        if end not in graph:
            graph[end] = []
        graph[start].append(end)
        graph[end].append(start)
        edges.add((start, end))  # 存储规范化的边

    visited = set()
    cycle_path = []

    def dfs(node, parent, path):
        nonlocal cycle_path
        visited.add(node)
        path.append(node)
        
        for neighbor in graph[node]:
            if neighbor == parent:
                continue  # 跳过父节点
            
            if neighbor in path:
                # 发现环，提取完整环路径
                idx = path.index(neighbor)
                cycle = path[idx:] + [neighbor]
                if len(cycle) > 2:  # 确认是有效环（至少3个节点）
                    cycle_path = cycle
                    return True
                continue
            
            if neighbor not in visited:
                if dfs(neighbor, node, path):
                    return True
        
        path.pop()
        return False

    # 遍历所有节点检测环
    for node in graph:
        if node not in visited:
            if dfs(node, -1, []):  # 初始父节点设为-1
                break

    if cycle_path:
        # 提取环中的所有边
        cycle_edges = []
        for i in range(len(cycle_path)-1):
            a, b = sorted([cycle_path[i], cycle_path[i+1]])
            cycle_edges.append((a, b))
        
        # 找出规范化的最小最大边
        min_node = min(cycle_path)
        max_node = max(cycle_path)
        target_edge = tuple(sorted([min_node, max_node]))
        
        # 查找实际存在的边
        for dep in dependence:
            parts = list(map(int, dep.split('_')))
            normalized = tuple(sorted(parts))
            if normalized == target_edge:
                dependence.remove(dep)
                print(f"检测到环并删除边: {dep}")
                return dependence
        
        print("检测到环但未找到目标边")
    else:
        print("未检测到环")

    return dependence

def get_response_from_local_llm(message:str):
    url = f"http://{REMOTE_LLM_HOST}:{REMOTE_LLM_PORT}/chat"  # 替换为实际的服务器地址和端口
    data = {
        # 知识库文件
        "question": message,  # 输入的问题
        "history": [],
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, headers=headers, data=json.dumps(data))
    result = response.json()
    model_response = result["response"]
    return model_response
    
def get_dependency(content_tree: dict, out_path=None):
    # 提取所有键作为主题
    topics = extract_keys(content_tree)
    
    topics__ = [topic for topic in topics]
    
    print("topics = ", topics)
    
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
    #dependencies = [f"{i}_{i+1}" for i in range(len(topics)-1)]
    # 遍历所有可能的主题组合
        #for i, j in itertools.combinations(range(len(topics)), 2):
    for i in range(len(topics)-1):
       topic_a = topics[i]
       topic_b = topics[i+1]
       # 构造判断提示词
       prompt = f"""请判断以下两个主题之间是否存在学习依赖关系？只回答是或否。
    主题1：{topic_a}
    主题2：{topic_b}"""
    
       # 调用大模型API
       answer = get_response_from_local_llm(prompt)
    
       # 解析响应
       if "是" in answer:
           dependencies.append(f"{i}_{i+1}")
           
    # for j in range(len(topics)-2):
    #    topic_c = topics[j]
    #    topic_d = topics[j+2]
    #    # 构造判断提示词
    #    prompt = f"""请判断以下两个主题之间是否存在学习依赖关系？只回答是或否。
    # 主题1：{topic_c}
    # 主题2：{topic_d}"""
    
    #    # 调用大模型API
    #    answer = get_response_from_local_llm(prompt)
    
    #    # 解析响应
    #    if "是" in answer:
    #        dependencies.append(f"{j}_{j+2}")      
           
           
    
    dependencies = detect_cycle_and_remove_edge(dependencies)
    
    # 生成输出 JSON 文件的内容
    output_data = {
        "topics": topics__,
        "dependence": dependencies
    }
    return output_data
    # 将输出数据写入 JSON 文件（这里为了演示，直接打印输出数据）
    # 您可以根据需要将其写入文件
    #print(json.dumps(output_data, ensure_ascii=False, indent=4))

    #output_file_name = 'topics.json'
    #folder_path='/data/xietao/TX/xrm/test/output'
    #output_file_path = os.path.join(folder_path, output_file_name)
    #output_file_path = os.path.join(folder_path, file_name)
    
    
#     with open(f"/data/zys/KFSBackEnd/pdf/relation.json", 'w', encoding='utf-8') as output_file:
#          json.dump(output_data, output_file, ensure_ascii=False, indent=4)

# print(f"所有键已成功提取并保存")


def save_response(output_data):
    with open(f"/data/zys/KFSBackEnd/pdf/relation.json", 'w', encoding='utf-8') as output_file:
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
    #
    #file_name = '深度探索 C++ 对象模型_cleaned_extracted.json'
    #file_name = '统计学习方法_cleaned_extracted.json'
    #file_name = '物理治疗学全书_cleaned_extracted.json'
    #file_name = '应用随机过程概率模型导论_cleaned_extracted.json'
    #file_name = '组合数学（原书第4版）Brualdi——计算机科学丛书_cleaned_extracted.json'
    #file_name = 'Modern Operating Systems (第4版)_cleaned_extracted.json'
    #
    #file_name = 'python计算机视觉_cleaned_extracted.json'
    file_name = 'Python深度学习_cleaned_extracted.json'
    file_path = os.path.join(folder_path, file_name)

    # 读取JSON文件
    with open(file_path, 'r', encoding='utf-8') as file:
        content_tree = json.load(file)
        
        # 调用函数
    response=get_dependency(content_tree)
    save_response(response)
        
