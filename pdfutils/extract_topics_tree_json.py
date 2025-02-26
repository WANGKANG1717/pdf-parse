import json
import re
# import GLM4_api
from pdfutils.get_similarity import similarity_score
import traceback
import time
import random

def extract_titles_with_regex(lines, only_content=False):
    """
    使用正则表达式提取标题及其层次结构，并清理标题内容。
    """
    # title_pattern = re.compile(r'^(第[一二三四五六七八九十百千\d\s]{1,6}(?:章|节|小节|章节)|第\d{1,2}(?:\.\d{1,2}){0,3}(?:节|小节)?|\d{1,2}\s?(?:\.\s?\d{1,2}){1,3}(?:节|小节)?|[一二三四五六七八九十]{1,2}、|（[一二三四五六七八九十]{1,2}）)\s*(.+)')
    
    title_pattern = re.compile(r'^(第[一二三四五六七八九十百千\d\s]{1,6}(?:章|节|小节|章节)|第\d{1,2}(?:\.\d{1,2}){0,3}(?:节|小节)|\d{1,2}\s?(?:\.\s?\d{1,2}){1,3}(?:节|小节)?|（[一二三四五六七八九十]{1,2}）)\s*(.+)')
    titles = []

    for i, line in enumerate(lines):
        line = line.strip().replace('\ufeff', '')  # 去除 BOM 字符
        # line = line.replace('\ufeff', '')  # 去除 BOM 字符
        # 打印每行的内容，查看是否有问题
        # print(f"Line {i}: {repr(line)}")  # 打印调试信息

        # 使用 re.search() 替代 re.match()
        match = title_pattern.search(line)  # 改用 search 来允许在整行中查找
        if match:
            # print(match.group(1))
            # 计算层级：数字标题的小数点数量 + 1
            level = len(match.group(1).split('.')) if '.' in match.group(1) else 1
            # 清理标题内容，去除无意义字符（如 <br /> 和末尾的 .）
            title_content = re.sub(r'<br\s*/?>', '', match.group(2)).strip()  # 去除 <br />
            title_content = re.sub(r'[.·]$', '', title_content).strip()  # 去除末尾的 . 和 ·

            # 长标题截断：超过50个字的标题跳过
            if len(title_content) > 50:
                continue

            full_title = f"{match.group(1)} {title_content}"

            # 如果启用仅读目录功能，并且满足条件，则终止提取
            if only_content and len(titles) > 30:
                again_title_pattern = re.compile(r'^(第\s*[一1]\s*(?:章|节|小节|章节)|1(\.1){1,2})\s{1,}(.+)')
                again_match = again_title_pattern.match(full_title.strip())
                if again_match:
                    break

            titles.append({
                "line": i,  # 使用全局行号
                "level": level,
                "title": full_title,
                # "body_line":i,
                "children": []
            })
        # else:
            # 如果没有匹配到标题，可以选择记录警告或继续
            # print(f"Line {i} did not match: {line}")  # 打印未匹配的行
    return titles

def build_hierarchy(titles,file_end_line,lines):
    """
    根据标题的层次级别，构建嵌套的层次结构。
    """
    stack = []
    root = []
    
    # 按照行号排序
    # titles.sort(key=lambda x: x["line"])
    # print("titles--------------------------------------")
    # print(titles)
    # print("--------------------------------------")
    
    for i in range(len(titles)):
        if i + 1 < len(titles):
            # 当前标题的end_line是下一项标题的line
            titles[i]["end_line"] = titles[i + 1]["line"]
            start_line = titles[i]["line"]
            end_line = titles[i]["end_line"]
            content = extract_content_between_lines(lines, start_line+1, end_line)
            titles[i]['content'] = content
        else:
            # 最后一项的end_line是文件的最后一行
            titles[i]["end_line"] = file_end_line
            start_line = titles[i]["line"]
            end_line = titles[i]["end_line"]
            content = extract_content_between_lines(lines, start_line+1, end_line)
            titles[i]['content'] = content
    
    
    for title in titles:
        # 弹出栈中层级大于等于当前标题的项
        while stack and stack[-1]["level"] >= title["level"]:
            stack.pop()
        
        if stack:
            # 将当前标题添加到栈顶标题的 children 中
            stack[-1]["children"].append(title)
        else:
            # 如果栈为空，将当前标题添加到根节点
            root.append(title)
        
        # 将当前标题压入栈中
        stack.append(title)
    
    return root

def chunk_text_and_process(lines, chunk_size=100, directory_titles=None):
    """
    将文本分块，并结合LLM处理疑似标题。
    """
    results = []
    processed_lines = set()  # 记录已经处理过的行号
    # 400
    for i in range(0, len(lines), chunk_size):
        chunk = lines[i:i + chunk_size]
        try:
            titles = extract_titles_with_regex(chunk)
            
            # 修正行号：加上分块的偏移量
            for title in titles:
                title["line"] += i
                # print(title)
            
            # 调用LLM仅处理正则未匹配的段落
            # unmatched_lines = [
            #     {"line": i + j, "content": line} 
            #     for j, line in enumerate(chunk) 
            #     if not any(title["line"] == i + j for title in titles)
            # ]

            # for line_aa in unmatched_lines:
            #     print(line_aa)
            # exit(0)
            
            # if unmatched_lines:
            #     prompt = create_llm_prompt(unmatched_lines)
            #     llm_results = call_llm_to_extract_titles(prompt)
            #     titles.extend(llm_results)
            
            # 过滤已经处理过的标题
            titles = [title for title in titles if title["line"] not in processed_lines]
            results.extend(titles)
            
            # 记录已经处理过的行号
            processed_lines.update(title["line"] for title in titles)
        
        except Exception:
            print(f"处理分块 {i}-{i + chunk_size} 时发生错误：\n{traceback.format_exc()}")
            continue  # 跳过该分块，继续处理下一块
        
    # 合并目录和正文的标题结构
    if directory_titles:
        results = merge_titles(directory_titles, results)   

    # 按照行号排序
    results.sort(key=lambda x: x["line"])
    # print("results:-----------------------------------------------------")
    # print(results)
    return results

# def create_llm_prompt(unmatched_lines):
#     """
#     创建适合LLM的Prompt，用于进一步提取标题。
#     """
#     content = "\n".join(f"行号 {line['line']}: {line['content']}" for line in unmatched_lines)
#     return f"以下是未匹配的文本内容，请提取标题并标明行号：\n{content}"


# def call_llm_to_extract_titles(prompt):
#     """
#     调用LLM提取标题，仅在必要时调用。
#     """
#     # print(prompt)
#     print("花Q")
#     return []
#     try:
#         response = GLM4_api.get_ai_response(prompt).content
#         print(response)
#         return json.loads(response)
#     except json.JSONDecodeError:
#         print("JSON 解码错误，返回空列表。")
#         return []
#     except Exception as e:
#         print(f"调用 LLM 时发生错误：{e}")
#         return []


def merge_titles(directory_titles, body_titles):
    """
    合并目录和正文的标题结构。

    todo:
    如果正文的标题优于目录，应替代它。
    具体来说，在“机器学习导论”书中，标题解析如下：

    197     10 ..推广线性模型29
    199     10 ....两.·题·.3
    200     10.3 ...·题..
    201     10 .逐..32
    202     10 ..数判别式的进步讨1.33
    203     10 ..·下降
    204     10 ...斯别式1.3
    205     10.7.1 两类问题.135
    206     10.7.2 多类问题·.137
    207     10 ..…回·· 141
    208     10.9 支持向量，… 142
    209     10.9.1 最佳分离超平面142
    210     10.9.2 不可分情况：软边缘超平面144
    212     10.9.4 用于回归的支持向量机,…147

    而正文解析如下：
    2519    10.3.2 多类问题
    2530    10.4 逐对分离
    2549    10.5 参数判别式的进一步讨论
    2582    10.6 梯度下降
    2597    10.7 逻辑斯谛判别式
    2598    10.7.1 两类问题
    2646    10.7.2 多类问题
    2707    10.8 回归判别式
    2758    10.9 支持向量机
    2759    10.9.1 最佳分离超平面
    2821    10.9.2 不可分情况：软边缘超平面
    2837    10.9.3 核函数

    此时应把正文向标题合并，一种方法是首先找到两个匹配的标题，比如询问LLM：
    你是一位教材的编写者。以下两个标题中，第一个标题比第二个好，对吗？请只回答“是”或“否”。
    标题1：{title1}。标题2：{title2}。
    """
    merged_titles = []
    directory_titles_dict = {title["line"]: title for title in directory_titles}
    
    # for a in directory_titles:
    #     print(f'{a["line"]}\t{a["title"]}')
    # print("\n\n\n\nn\\n\n\n\n\n\nn\n\n")
    # for a in body_titles:
    #     print(f'{a["line"]}\t{a["title"]}')
    
    # for title in body_titles:
    #     if title["line"] in directory_titles_dict:
    #         # 优先使用目录中的标题信息
    #         merged_titles.append(directory_titles_dict[title["line"]])
    #     else:
    #         merged_titles.append(title)
    # # print(merged_titles)
    # return merged_titles
    
    # 记录已经添加的目录标题的line（避免重复添加）
    appended_titles = set()

    # 合并正文标题和目录标题
    for title in body_titles:
        if title["line"] in directory_titles_dict:
            # 如果正文标题与目录标题的line相同，优先使用正文标题
            merged_titles.append(directory_titles_dict[title["line"]])
            appended_titles.add(title["line"])
        else:
            merged_titles.append(title)

    ################################################################################
    # 添加所有level=1且未添加的目录标题
    for title in directory_titles_dict.values():
        if title["level"] == 1 and title["line"] not in appended_titles:
        # if title["line"] not in appended_titles:
            merged_titles.append(title)
    # print(directory_titles_dict)
    return merged_titles

    
    # merged_titles = []
    # # # 目录标题索引，使用标题的line作为字典的键
    # # directory_titles_dict = {title["line"]: title for title in directory_titles}
    # is_Merged = False
    # for title in body_titles:
    #     for directory_title in directory_titles:
    #     # 如果题目名称相同 合并正文和题目
    #         if title["title"] == directory_title["title"]:
    #             # print("------------ = ---------------")
    #             # print(title)
    #             # print("---------------------------------")
    #             # directory_title["line"] = title["line"]
    #             title["level"] = directory_title["level"]
    #             title["children"] = directory_title["children"]
    #             merged_titles.append(title)
    #             is_Merged = True
    #             break
            
    #         if title["line"] == directory_title["line"]:
    #             # 优先使用目录中的标题信息
    #             merged_titles.append(directory_title)
    #             # print("------------ line ---------------")
    #             # print(title["title"])
    #             # print("---------------------------------")
    #             is_Merged = True
    #             break
        
    #     if is_Merged == False:
    #         merged_titles.append(title)
    # # # 去重
    # # for title in body_titles:          
    # #     if title["line"] in directory_titles_dict:
    # #         # 优先使用目录中的标题信息
    # #         merged_titles.append(directory_titles_dict[title["line"]])
    # #         print("------------ line ---------------")
    # #         print(title["title"])
    # #         print("---------------------------------")

    # #     else:
    # #         merged_titles.append(title)
    # print(merged_titles)
    # return merged_titles



# def remove_duplicate_level1_titles(hierarchy):
#     """
#     删除重复的 level=1 标题及其之前的所有标题。
#     """
#     seen_titles = set()
#     new_hierarchy = []
#     delete_before_index = None
    
#     for i, title in enumerate(hierarchy):
#         if title["level"] == 1:
#             title_key = title["title"]
#             if title_key in seen_titles:
#                 # 找到第一个重复的 level=1 标题
#                 delete_before_index = i
#                 break
#             else:
#                 seen_titles.add(title_key)
    
#     if delete_before_index is not None:
#         # 删除第一个重复 level=1 标题及其之前的所有标题
#         new_hierarchy = hierarchy[delete_before_index:]
#     else:
#         # 如果没有重复的 level=1 标题，保留所有标题
#         new_hierarchy = hierarchy
    
#     return new_hierarchy


def remove_non_readable_char_at_title(directory_titles):
    """
    将所有title尾部非可读的乱码删除
    随后，如果结尾是.....30这样的页码，也删除
    """
    for item in directory_titles:
        this_title = item['title']
        # print(this_title)
        # while not re.match(r'^[\u4e00-\u9fff\w\s\.,;:\-!?()\[\]\{\}]+$', this_title):
        while not re.match(r'^[\u4e00-\u9fff\w\s\.,;:\-!?()\[\]\{\}、（）]+$', this_title):
            this_title = this_title[:-1]

        page_num_pattern = r'[.\s]*\d{1,4}$'
        this_title = re.sub(page_num_pattern, '', this_title).strip()

        item['title'] = this_title
        # print(this_title)


def keep_title_only_match_content(results,directory_titles):
    """
    删除由正则表达式错误捕捉、不符合递增顺序的章节
    首先使用一种究极暴力的方法：直接删除所有形如“3 .”的标题，也就是数字+空格+点
    然后只保留章节名与目录中任一名字相似度超过0.55的内容
    该方法误杀率和【目录解析质量】有很大关系，大约在5%-20%
    杀掉的典型例子为“3 . 入侵容忍策略”，是诸如8.2节下不起名“8.2.3”，而起名“3.某某某”的类型
    """
    # for a in directory_titles:
    #     print(a["title"])
    print(results)
    print("--------------------------------")
    print(directory_titles)
    kept_result = []
    for result in results:
        title_pattern = re.compile(r'^\d [.．]') # 全角点和半角点
        match = title_pattern.match(result["title"].strip())
        if match:
            # print(f'\t\t\t\t{result["title"]}')
            pass

        should_keep = any(similarity_score(result["title"], d_title["title"]) >= 0.55 for d_title in directory_titles)
        if should_keep:
            kept_result.append(result)
            print(result["title"])
        else:
            # print(f'\t\t\t\t{result["title"]}')
            pass

    return kept_result

# def traverse_tree(tree,lines):
#     for node in tree:
#         # 打印当前节点的标题和行号
#         print(f"标题: {node['title']}, 行号: {node['line']},结束行号：{node['end_line']}")
#         start_line = node['line']
#         end_line = node['end_line']
#         content = extract_content_between_lines(lines, start_line, end_line)
#         node['content'] = content
        
#         # 如果当前节点有子节点，递归调用traverse_tree
#         if 'children' in node and node['children']:
#             traverse_tree(node['children'],lines)
            
# def traverse_tree(tree, lines):
#     for node in tree:
#         # 打印当前节点的标题和行号
#         print(f"标题: {node['title']}, 行号: {node['line']}, 结束行号: {node['end_line']}")
#         start_line = node['line']
#         end_line = node['end_line']
        
#         # 提取内容并检查内容是否正确
#         content = extract_content_between_lines(lines, start_line, end_line)
        
#         node['content'] = content
#         # print(f"提取内容: {node['content']}")  # 打印提取的内容
        
#         # 如果当前节点有子节点，递归调用traverse_tree
#         if 'children' in node and node['children']:
#             print(f"递归到子节点，子节点数量: {len(node['children'])}")
#             traverse_tree(node['children'], lines)
            
            
            
def traverse_tree(tree, lines):
    for node in tree:
        # print(f"标题: {node['title']}, 行号: {node['line']}, 结束行号: {node['end_line']}")
        
        # 获取行号范围并提取内容
        start_line = node['line']
        end_line = node['end_line']
        if content != "":
            content = extract_content_between_lines(lines, start_line, end_line)
            print("traverse_tree! content != !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n")
        
        # print(f"提取的内容: {content}")
        
        # 更新节点内容
        node['content'] = content
        # print(f"节点内容赋值后: {node['content']}")
        
        # 递归子节点
        if 'children' in node and node['children']:
            # print(f"递归到子节点，子节点数量: {len(node['children'])}")
            traverse_tree(node['children'], lines)
        
        # print(f"递归后节点内容: {node['content']}")
        

##############################################
def extract_content_between_lines(lines, start_line, end_line):
    # print(f"start_line:",{start_line})
    # print(f"end_line:",{end_line})
    return "\n".join(lines[start_line:end_line]).strip()
#######################################################
def create_topic_tree(hierarchy, lines):
    """
    Create a topic tree from the hierarchy and content lines.
    Ensures strict hierarchical structure is maintained.
    
    :param hierarchy: List of tuples (title, level, line_number)
    :param content_lines: List of content lines for each section.
    :return: Topic tree as a nested dictionary
    """
    topic_tree = {}
    stack = []  # Stack to maintain current level of parent nodes

    def insert_content_to_tree(node):
        """
        Inserts the content and children into the topic tree for a given node.
        """
        # 获取该节点标题的内容
        content = extract_content_between_lines(lines, node['line']+1, node.get('end_line', len(lines)))
        
        # 为当前节点构建字典，包括标题和内容
        topic_entry = {
            node['title']: content,
            'children': {}  # 初始化子节点字典
        }

        # 如果当前节点有子节点，则递归处理
        for child in node.get('children', []):
            # 为子节点创建新条目并递归处理
            child_entry = insert_content_to_tree(child)
            # 将处理后的子节点加入当前节点的children
            topic_entry['children'][child['title']] = child_entry

        # 如果是根节点，直接放入topic_tree
        if not stack:
            topic_tree[node['title']] = topic_entry
        else:
            # 如果有父节点，则将当前节点作为子节点添加到父节点
            stack[-1]['children'][node['title']] = topic_entry

        # 返回当前节点条目，以便递归中使用
        return topic_entry

    # 遍历所有的节点
    for node in hierarchy:
        insert_content_to_tree(node)

    return topic_tree



def remove_level1_sign(node_list):
    # 正则表达式：匹配以 "第n章 " 开头的标题，其中 n 是阿拉伯数字
    pattern = re.compile(r'^第\d+章\s+')
    # print(len(node_list))

    for node in node_list:
        # 检查当前 node 的 level 是否为 1
        if node['level'] == 1:
            # print(node['title'])
            # 使用正则表达式替换掉 "第n章 " 部分
            node['title'] = pattern.sub('', node['title'])
            # print(node['title'])
            # print("-----------")
    # print(len(node_list))
    return node_list

# # 从列表嵌套字典嵌套列表 转化为 字典嵌套字典嵌套字典
# def convert_to_nested_dict(node_list):
#     """
#     将列表嵌套字典嵌套列表的结构转换为字典嵌套字典嵌套字典。
#     """
#     result = {}
#     for node in node_list:
#         # 将当前节点转换为字典
#         key = node["title"]  # 使用标题作为键
#         result[key] = {
#             # "line": node["line"],
#             # "level": node["level"],
#             # "end_line": node.get("end_line"),
#             "content": node.get("content", ""),
#             "children": convert_to_nested_dict(node["children"])  # 递归处理子节点
#         }
#     return result

# 从列表嵌套字典嵌套列表 转化为 字典嵌套字典嵌套字典
def convert_to_nested_dict(node_list):
    """
    将列表嵌套字典嵌套列表的结构转换为字典嵌套字典嵌套字典。
    """
    result = {}
    for node in node_list:
        # print(node)
        # print(node['title'])
        # print(len(node['content']))
        # # print(node["children"])
        # print(node["children"]== [])
        # print("--------------------------------------------")
        if (len(node['content']) < 200 or len(node['title']) > 20) and node["children"]== [] and node['level']!=1:
            # print(node['title'])
            # print(len(node['content']))
            # print(node["children"])
            # print(node["children"]== [])
            # print("--------------------------------------------")
            pass
        ###### only for 数据库
        elif(len(node['content']) < 10 and node['level']==1):
            # print(node['title'])
            # print(len(node['content']))
            # print(node["children"])
            # print("--------------------------------------------")
            pass
            
        else :
            # 将当前节点转换为字典
            key = node["title"]  # 使用标题作为键
            result[key] = {
                # "line": node["line"],
                # "level": node["level"],
                # "end_line": node.get("end_line"),
                "content": node.get("content", ""),
                "children": convert_to_nested_dict(node["children"])  # 递归处理子节点
            }

        
    return result

def format_json(json_data):
    format_json_data = {}
    content_key = list(json_data.keys())
    for key in content_key:
        if len(json_data[key]["children"]) == 0:
            format_json_data[key] = json_data[key]["content"]
        elif len(json_data[key]["content"]) > 0:
            format_json_data[key] = [json_data[key]["content"], format_json(json_data[key]["children"])]
            # print(json_data[key]["children"])
            # exit(0)
        else:
            format_json_data[key] = format_json(json_data[key]["children"])

    return format_json_data

def run(lines):
    file_end_line = len(lines)
    # print(file_end_line)
    
    # 提取目录中的标题结构
    directory_titles = extract_titles_with_regex(lines[:400],only_content=True)  # 假设目录在前400行
    # print("directory_titles---------------------------------")
    # print(directory_titles)
    # return directory_titles
    remove_non_readable_char_at_title(directory_titles)
    # return directory_titles
    # save_path = "计算机网络（第4版）_extract_cleaned.json" if USE_CLEAN_MODE else "计算机网络（第4版）_extract.json"
    # with open(save_path, "w", encoding="utf-8") as f:
    #     json.dump(directory_titles, f, ensure_ascii=False, indent=4)

    # 分段处理并提取标题层次结构
    results = chunk_text_and_process(lines, chunk_size=100, directory_titles=directory_titles)
    # print("results:----------------------")
    # print(results)
    # return results
    # for a in directory_titles:
    #     print(a["title"])

    # with open(f"{PDF_NAME}_results.json", "w", encoding="utf-8") as f:
    #     json.dump(results, f, ensure_ascii=False, indent=4)
    # exit(0)
    #######################################！！！！！！！！！！！！！！！！
    # kept_results = keep_title_only_match_content(results, directory_titles)
    #####################################################
    # return kept_results
    # print("kept_results")
    # print(kept_results)
    ####################################################
    # 构建层次结构
    # hierarchy_tree = build_hierarchy(kept_results,file_end_line,lines)
    hierarchy_tree = build_hierarchy(results,file_end_line,lines)
    # return hierarchy_tree
    # print("hierarchy_tree")
    # print(hierarchy_tree)
    # # 删除重复的 level=1 标题及其之前的所有标题
    # hierarchy = remove_duplicate_level1_titles(hierarchy)
    
    # topic_tree = traverse_tree(hierarchy_tree,lines)
    
    # topic_tree
    
    # 生成主题树
    # topic_tree = create_topic_tree(hierarchy_tree, lines)
    
    # print("topic_tree:",{topic_tree}) 
    # remove 第 X 章
    hierarchy = remove_level1_sign(hierarchy_tree)
    # return hierarchy
    # print(topic_tree)
    # print("更新后的树结构:", json.dumps(topic_tree, ensure_ascii=False, indent=4))
    # nested_dict = convert_to_nested_dict(hierarchy_tree)
    nested_dict = convert_to_nested_dict(hierarchy)
    # return nested_dict
    nested_dict = format_json(nested_dict)
    # print("nested_dict")
    # print(nested_dict)

    # return nested_dict
    
    return nested_dict

if __name__ == "__main__":
    
    PDF_NAME = "软件工程"
    # PDF_NAME = "计算影像学超声诊断学"     #!!!!!!!!!!!!!!!!!!!!!!!!!
    # PDF_NAME = "物理治疗学全书"   #!!!!!!!!!!!!!!!!!!!!!11
    # PDF_NAME = "应用随机过程概率模型导论"
    # PDF_NAME = "组合数学（原书第4版）Brualdi——计算机科学丛书"
    # PDF_NAME = "Modern Operating Systems (第4版)"
    # PDF_NAME = "Python深度学习"
    # PDF_NAME = "python计算机视觉"
    # PDF_NAME = "统计学习方法"
    # PDF_NAME = "数据库系统概论"
    # PDF_NAME = "深度探索 C++ 对象模型" # 这本书也烂完了
    # PDF_NAME = "工程制图（第2版）" # 这本书烂完了，解析有大问题
    # PDF_NAME = "机器学习导论"
    # PDF_NAME = "机械工程现代控制理论"
    # PDF_NAME = "计算机网络（第4版）"
    # 假设输入文本已经按行分割成列表
    # /data/xietao/TX/wzq/dataset/College_Textbooks_16/机器学习导论/机器学习导论_format.txt
    # with open("/data/xietao/TX/wzq/dataset/229GD009_L_ARJ21-700飞机液压系统管路的安装设计技术要求_format.txt", "r", encoding="utf-8") as f:
    with open(f"/data/xietao/TX/wzq/dataset/College_Textbooks_16/txt/{PDF_NAME}_format.txt", "r", encoding="utf-8",errors='ignore') as f:
        lines = f.readlines()
       
    file_end_line = len(lines)
    
    # 提取目录中的标题结构
    directory_titles = extract_titles_with_regex(lines[:400],only_content=True)  # 假设目录在前400行

    remove_non_readable_char_at_title(directory_titles)
    
    # save_path = "计算机网络（第4版）_extract_cleaned.json" if USE_CLEAN_MODE else "计算机网络（第4版）_extract.json"
    # with open(save_path, "w", encoding="utf-8") as f:
    #     json.dump(directory_titles, f, ensure_ascii=False, indent=4)

    # 分段处理并提取标题层次结构
    results = chunk_text_and_process(lines, chunk_size=100, directory_titles=directory_titles)
    
    # for a in directory_titles:
    #     print(a["title"])

    # with open(f"{PDF_NAME}_results.json", "w", encoding="utf-8") as f:
    #     json.dump(results, f, ensure_ascii=False, indent=4)
    # exit(0)

    kept_results = keep_title_only_match_content(results, directory_titles)
    # 构建层次结构
    hierarchy_tree = build_hierarchy(kept_results,file_end_line,lines)
    
    # # 删除重复的 level=1 标题及其之前的所有标题
    # hierarchy = remove_duplicate_level1_titles(hierarchy)
    
    # topic_tree = traverse_tree(hierarchy_tree,lines)
    
    # topic_tree
    
    # 生成主题树
    # topic_tree = create_topic_tree(hierarchy_tree, lines)
    
    # print("topic_tree:",{topic_tree}) 

    # print(topic_tree)
    # print("更新后的树结构:", json.dumps(topic_tree, ensure_ascii=False, indent=4))
    
    nested_dict = convert_to_nested_dict(hierarchy_tree)

       

    # 保存结果为JSON文件
    with open(f"/data/xietao/TX/wzq/dataset/output/format_json_txt/{PDF_NAME}_cleaned_extracted.json", "w", encoding="utf-8") as f:
        # json.dump(results, f, ensure_ascii=False, indent=4)
        json.dump(nested_dict, f, ensure_ascii=False, indent=4)