# -*- coding: utf-8 -*-
# @Date     : 2024-05-09 19:19:27
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : kfs\api\pdf_parse.py
# @Brief    : pdf解析接口 / 自动化构建接口
# Copyright 2024 WANGKANG, All Rights Reserved.

import traceback
from flask import current_app, request
from kfs.bps import v2_bp
from kfs.config import UPLOAD_FILE_DIR, REMOTE_LLM_HOST, REMOTE_LLM_PORT
from pdfutils.WkPdfToContentTree2 import PdfToContentTree
import json
import time
import requests
import threading
from kfs.api.course_v2 import fliter_topic
from pdfutils.WkLog_new import log
from pdfutils.WkConfig import REGULAR_RULES
import re
from random import randint
import os
import requests
import uuid
from tqdm import tqdm
import pymupdf
from urllib.parse import unquote
import igraph

from pdfutils.WkConfig import regular_rules_for_商飞
from pdfutils.new import get_dependency as get_dependency_new

REMOTE_URL = ""
MIN_INVALID_FRAGMENT_LEN = 20  # 小于这个长度的文本将不会插入数据库


def set_file_path(file_id):
    return f"{UPLOAD_FILE_DIR}/{file_id}.pdf"


def get_file_path(fileid: str):
    files = os.listdir(UPLOAD_FILE_DIR)
    # print(files)
    for file in files:
        if file.endswith(".pdf") and file.startswith(fileid):
            return os.path.join(UPLOAD_FILE_DIR, file)
    return None


def get_file_from_url(file_url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0"}
    resp = requests.get(url=file_url, headers=headers, stream=True)
    filesize = int(resp.headers["Content-Length"])
    file_url = unquote(file_url)
    log.info(f"file_url: {file_url}, filesize: {filesize}")
    # file_id = str(uuid.uuid1()).replace("-", "_")
    filename = str(uuid.uuid1()).replace("-", "_") + "_"
    try:
        tmp_file_name = re.search(r"/auto_build/(?P<file_name>.*?)\?", file_url, re.S).group("file_name")
    except:
        tmp_file_name = ""
    filename += tmp_file_name
    with tqdm(total=filesize, leave=False) as pbar:
        with open(set_file_path(filename), "wb") as file:
            for chunk in resp.iter_content(chunk_size=1024):
                file.write(chunk)
                pbar.update(1024)
    return filename


# 单纯的pdf解析接口
@v2_bp.route("/pdf_parse", methods=["POST"])
def pdf_parse():
    global REMOTE_URL
    try:
        REMOTE_URL = current_app.config.get("REMOTE_URL")
        form_json = request.get_json()
        print(form_json)
        """ 
        file_list: [
            {file_url: "", file_id: ""}, # 如果存在file_url，则下载文件，否则使用file_id
            {file_url: "", file_id: ""},
            {file_url: "", file_id: ""},
        ]
        """
        for file_obj in form_json.get("file_list"):
            file_url = file_obj.get("file_url")
            if file_url:  # 如果存在file_url，则下载文件，否则使用file_id
                file_id = get_file_from_url(file_url)
                file_obj["file_id"] = file_id

        threading.Thread(target=parse_pdf_thread, args=(form_json,)).start()

        estimated_time_pdf_parse, sum_pages = get_estimated_time_pdf_parse(form_json.get("file_list"))

        return {
            "code": 200,
            "msg": "success",
            "estimated_time": estimated_time_pdf_parse,
            "sum_pages": sum_pages,
            "course_id": form_json.get("course_id"),
        }
    except:
        print(traceback.format_exc())
        return {"code": 501, "msg": "error"}


def get_estimated_time_pdf_parse(file_list):
    sum_pages = 0
    for file in file_list:
        file_id = file.get("file_id")
        file_path = get_file_path(file_id)
        doc = pymupdf.open(file_path)
        sum_pages += doc.page_count
        doc.close()
    estimated_parse_time = 0.02 * sum_pages  # 50页/s
    # estimated_dependency_time = len(file_list) ** 2 * 2.5 * 3.8628 #期望每次调用2.5遍，每次平均3.8628s
    estimated_dependency_time = 3.8628  # 现在只调用一遍，算一遍的时间即可
    return estimated_parse_time + estimated_dependency_time + randint(5, 10), sum_pages


def parse_pdf_thread(form_json: list):
    print("parse_pdf_thread")
    try:
        start_time = time.time()
        # 开始解析
        file_list = form_json.get("file_list")
        file_ids_list = []
        for file in file_list:
            file_id = file.get("file_id")
            file_ids_list.append(file_id)
        print(file_ids_list)

        name = form_json.get("name")  # {知识库名称:[文件内容树...]}
        file_courses = []
        for fileid in file_ids_list:
            file_path = get_file_path(fileid)
            file_name = os.path.basename(file_path)
            file_name_without_suffix = file_name.split("_")[-1].removesuffix(".pdf").removesuffix(".pdf")
            print(file_path)
            print(file_name_without_suffix)

            # app = PdfToContentTree (
            #     file_path=file_path,
            #     file_name=file_name,  # 改回用id_filename的形式，尽最大可能减少工作量
            #     rules=regular_rules_for_商飞,
            #     out_path=UPLOAD_FILE_DIR,
            #     debug=True,
            # )
            # app.file_name_without_suffix = file_name_without_suffix
            # course = app.run()
            # print(f"course:{course}")
            os.system(f"bash -c 'source /data/zys/anaconda3/etc/profile.d/conda.sh && conda activate /data/zys/.conda/envs/kfs2 && CUDA_VISIBLE_DEVICES=6 python /data/zys/KFSBackEnd/pdfutils/call_ContentTree.py --file_path={file_path} --file_name={file_name} --out_path={UPLOAD_FILE_DIR}'")
            with open(f"{UPLOAD_FILE_DIR}/{os.path.splitext(file_name)[0]}.json", "r", encoding="utf-8") as f:
                file_content = f.read()
                course = json.loads(file_content)
            print(f"course:{len(course)}")
            ###################################################################
            course = {
                file_name_without_suffix: course
            }
            ###################################################################
            """ 根据页数判断是否需要将建树的层级下移一级 暂定阈值为40页 """
            topics = fliter_topic(course)
            # print(topics)
            # print("topics type=========", type(topics))
            file_courses.extend(topics)
            # file_courses.append(course)
            # if app.get_pdf_page_nums() > 40:
            #     topics = fliter_topic(course)
            #     # print(topics)
            #     # print("topics type=========", type(topics))
            #     file_courses.extend(topics)
            # else:
            #     file_courses.append(course)
        total_course = {name: file_courses}
        # print(total_course)

        res_path = f"{UPLOAD_FILE_DIR}/total_course_{file_name}.json"
        json.dump(total_course, open(res_path, "w", encoding="utf-8"), ensure_ascii=False)

        result = extract_course_info(total_course, form_json.get("course_id"))

        json.dump(
            result,
            open(f"{UPLOAD_FILE_DIR}/result_{file_name}.json", "w", encoding="utf-8"),
            ensure_ascii=False,
        )

        end_time = time.time()
        print(f"pdf_parse time: {end_time - start_time}s")

        # with open(r"D:\zys_data\LAB\Project\KnowledgeForest-master\kfs\api\extract_医疗.json", 'r', encoding='utf-8') as file:
        #     result[name] = json.load(file)

        log.info("parse_pdf_thread 发送请求中。。。")
        resp = requests.post(
            "{}/api/v1/courses/{}/auto-build/topics".format(REMOTE_URL, form_json.get("course_id")),
            json=result, # result
            headers={"Content-Type": "application/json"},
        )

        # resp = requests.post(f"{REMOTE_URL}/api/v1/courses/{form_json.get("course_id")}/auto-build/topics", data=result)
        log.info(f"url: {resp.url}; status_code: {resp.status_code}; text: {resp.text}")
        
        keys = list(total_course.keys())
        log.info(f"keys: {keys}")
        
        course__ = total_course[keys[0]]
        
        get_dependency(course__, form_json.get("course_id"))

    except Exception as e:
        print(traceback.format_exc())
        return traceback.format_exc()


""" 
{
    "course_name": [
        {
            "topic_name1": [
                {"facet_name1": "fragment content 1 ---- text"},
                {"facet_name2": "fragment content 2 ---- text"},
                {"facet_name3": "fragment content 3 ---- text"},
            ]
        },
        {
            "topic_name2": [
                {"facet_name1": "fragment content 1 ---- text"},
                {"facet_name2": "fragment content 2 ---- text"},
                {"facet_name3": "fragment content 3 ---- text"},
            ]
        },
    ]
}
"""


def extract_course_info(total_course, course_id) -> dict:
    if not total_course:
        return {}
    if len(total_course.keys()) > 1:
        log.warn("more than one course in total_course, only the first one will be used")
    course_name = list(total_course.keys())[0]
    result = {course_name: [], "course_id": course_id}
    res = []
    for topic in total_course[course_name]:
        topic_name = list(topic.keys())[0]
        facet_fragments = []
        get_facet_fragments(topic.get(topic_name), topic_name, facet_fragments)
        result[course_name].append({topic_name: facet_fragments})
        # result[course_name].extend(facet_fragments)
    return result


def get_facet_fragments(content_tree, facet_name, result) -> list:
    if type(content_tree) == str:
        if len(content_tree.strip()) <= MIN_INVALID_FRAGMENT_LEN:  # 内容比较短，直接忽略 如：本章节不适用。
            return

        facet_name__ = facet_name.split(" ", 1)[1] if " " in facet_name and len(facet_name) > 3 else facet_name

        if "_" in facet_name__:
            facet_name__ = facet_name__.split("_")[-1]
        result.append({facet_name__: content_tree})
    elif type(content_tree) == list:
        for item in content_tree:
            get_facet_fragments(item, facet_name, result)
    else:
        for key in content_tree.keys():
            get_facet_fragments(content_tree.get(key), key, result)


def get_dependency(content_tree: dict, cousre_id):
    """
    函数版本：v1.0
    逻辑：对于n个topic names，有n(n-1)/2条边，穷举判断这些边的关系。
        对于A和B，先判断A→B是否成立，再判断B→A是否成立，若恰好一是一否，则直接返回学习关系；
        若两个是则问AB是否有关系，有则返回A→B，没有则无关系；若两个否则无关系
    质量评估：在某些特定情形还行，一般或多或少都能输出一些关系；但关系判断偶尔还有成环，会导致前端拒绝展示
    时间评估：巨慢，O(n^2)很不友好
    """
    # 找到包含知识库名称的键
    # course_name_key = list(content_tree.keys())[0]

    # topic_names = []
    # for topic_dict in content_tree[course_name_key]:
    #     topic_names.extend([i.split("_")[-1] for i in list(topic_dict.keys())])

    # print(topic_names)  # 输出: ['机翼结构通用设计要求', '系统支架结构设计规范']

    # dependence = []

    # for i in range(len(topic_names)):
    #     for j in range(i + 1, len(topic_names)):
    #         first_to_second = get_denpendency_by_topic_name(
    #             first=topic_names[i], second=topic_names[j], course_name=course_name_key
    #         )
    #         second_to_first = get_denpendency_by_topic_name(
    #             first=topic_names[i], second=topic_names[j], course_name=course_name_key
    #         )
    #         if first_to_second and second_to_first:
    #             if mutual_have_connection(
    #                 first=topic_names[i], second=topic_names[j], course_name=course_name_key
    #             ):
    #                 dependence.append(f"{i}_{j}")
    #             else:
    #                 pass
    #         elif first_to_second and not second_to_first:
    #             dependence.append(f"{i}_{j}")
    #         elif not first_to_second and not second_to_first:
    #             dependence.append(f"{j}_{i}")
    #         else:
    #             pass

    """
    函数版本：v2.0
    逻辑：对于n个topic names，尝试让模型输出一条链状学习关系；如A→B→C→D→E
        好处是只要调用模型一次，坏处是只能生成一条链状的学习关系
    质量评估：对于标题有第一章、第二章等数字的效果极好，非常符合逻辑；没有数字的情况下也表现不错。
        但是面对数量大的n（n>12）无能为力，会在那里胡说八道，可能是模型性能问题
    时间评估：巨快，O(1)不能更快了
    """
    # 找到包含知识库名称的键
    # course_name_key = list(content_tree.keys())[0]

    # topic_names = []
    # for topic_dict in content_tree[course_name_key]:
    #     topic_names.extend([i.split("_")[-1] for i in list(topic_dict.keys())])

    # print(topic_names)  # 输出: ['机翼结构通用设计要求', '系统支架结构设计规范']

    # dependence = []

    # topic_names_index = {value: index for index, value in enumerate(topic_names)}

    # log.info("get_dependency：执行线性关系抽取")
    # dependence_str = get_denpendency_by_topic_name_within_linear(topic_names, course_name_key)
    # dependence_str = dependence_str.split('→')
    # for i in range(1, len(dependence_str)):
    #     try:
    #         dependence.append(f"{topic_names_index[dependence_str[i-1]]}_{topic_names_index[dependence_str[i]]}")
    #     except Exception as e:
    #         pass

    # if len(topic_names) >= 2 and len(dependence) == 0:
    #     log.info("get_dependency：没有抽取到任何关系！")
    #     dependence = ["0_1"]

    """
    函数版本：v3.0
    逻辑：对于n个topic names，每个name都带有一份“引用文件”的string，利用引用关系直接表示学习关系
        好处是在质量和时间效率上都达到了近乎巅峰，效率快且质量上乘
        坏处是局限性太大，交给其他项目时务必回退到v1.0或v2.0，否则抽不到任何学习关系
    质量评估：只要pdf解析不出问题，效果几乎是最好的，但是该方法没有排除成环情况
    时间评估：巨快，虽然是O(n)，但是不需要调用LLM，所以速度近乎是O(1)
    """
    # # 找到包含知识库名称的键
    # course_name_key = list(content_tree.keys())[0]

    # topic_references = {}
    # for topic_dict in content_tree[course_name_key]:
    #     topic_name_key = list(topic_dict.keys())[0]
    #     topic_name_key_simplified = topic_name_key.split("_")[-1]
    #     for facets in topic_dict[topic_name_key]:
    #         for facet_name, facet_value in facets.items():
    #             if "引用文件" in facet_name:
    #                 # 现在默认1 facet = 1 fragment，若之后变了还要再调
    #                 topic_references[topic_name_key_simplified] = facet_value
    #                 log.info("get_dependency：" + topic_name_key_simplified)
    #                 log.info("get_dependency：" + facet_value)
    #                 break
    #         if topic_name_key_simplified in topic_references:
    #             break
    #     topic_references.setdefault(topic_name_key_simplified, "")

    # log.info("get_dependency：" + str(topic_references))

    # res = extract_topic_and_dependency_from_references(topic_references)

    '''
    函数版本：v4.0
    逻辑：
    '''
    # course_name_key = list(content_tree.keys())[0]
    # content_tree = content_tree[course_name_key]
    # print(content_tree)
    
    res = get_dependency_new(content_tree=content_tree)
    
    log.info("get_dependency：" + str(res))

    log.info("get_dependency：发送请求中。。。")
    resp = requests.post(
        "{}/api/v1/courses/{}/auto-build/topics-references".format(REMOTE_URL, cousre_id),
        json=res,
        headers={"Content-Type": "application/json"},
    )

    log.info(f"url: {resp.url}; status_code: {resp.status_code}; text: {resp.text}")


def get_denpendency_by_topic_name(first: str, second: str, course_name: str): # course_name_key = list(content_tree.keys())[0]
    if first.count(" ") > 0 and second.count(" ") > 0:  # 处理类似输入：“第一章 机械运动”
        automatic_prompt = (
            "你是一名教师，负责教授《"
            + course_name
            + "》课程。现有一名你的学生，他在没有学习“"
            + first.split(" ", 1)[1]
            + "”这个知识点的情况下，可以先学习“"
            + second.split(" ", 1)[1]
            + "”这个知识点吗？你只用回答“可以”或“不可以”。"
        )
    else:
        automatic_prompt = (
            "你是一名教师，负责教授《" + course_name + "》课程。现有一名你的学生，他在没有学习“" + first + "”这个知识点的情况下，可以先学习“" + second + "”这个知识点吗？你只用回答“可以”或“不可以”。"
        )
    url = f"http://{REMOTE_LLM_HOST}:{REMOTE_LLM_PORT}/chat"  # 替换为实际的服务器地址和端口
    data = {
        # 知识库文件
        "question": automatic_prompt,  # 输入的问题
        "history": [],
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, headers=headers, data=json.dumps(data))
    result = response.json()
    model_response = result["response"]
    model_response = model_response.split("。", 1)[0]
    return True if model_response == "可以" else False


def mutual_have_connection(first: str, second: str, course_name: str):
    url = f"http://{REMOTE_LLM_HOST}:{REMOTE_LLM_PORT}/chat"  # 替换为实际的服务器地址和端口
    data = {
        # 知识库文件
        "question": "现在你是《" + course_name + "》知识库的授课老师，“" + first + "”和“" + second + "”这两个知识点有必然的先后学习关系吗？",  # 输入的问题
        "history": [],
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, headers=headers, data=json.dumps(data))
    result = response.json()
    glm_response = result["response"]
    if re.match("(.*)没有必然(.*)", glm_response) == None:
        return False
    else:
        return True


def get_denpendency_by_topic_name_within_linear(topic_names: list[str], course_name: str):
    if len(topic_names) <= 1:
        return ""
    automatic_prompt = (
        "你是一名教师，请根据《"
        + course_name
        + "》课程教材的知识点，制定一个科学、合理、能够引导学生理解的教学顺序。请只输出知识点和箭头，不要输出其他任何内容。\n输入：透镜、望远镜、光现象\n输出：光现象→透镜→望远镜\n输入："
        + "、".join(topic_names[:])
        + "\n输出："
    )

    log.info("get_denpendency_by_topic_name_within_linear：prompt为：\n" + str(automatic_prompt))

    url = f"http://{REMOTE_LLM_HOST}:{REMOTE_LLM_PORT}/chat"  # 替换为实际的服务器地址和端口
    data = {
        # 知识库文件
        "question": automatic_prompt,  # 输入的问题
        "history": [],
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, headers=headers, data=json.dumps(data))
    result = response.json()
    model_response = result["response"]
    log.info("get_denpendency_by_topic_name_within_linear：回答结果为：\n" + str(model_response))
    return model_response


def extract_topic_and_dependency_from_references(references: dict):
    topic_names = []
    relation = {}
    dependence = []

    for key in references.keys():
        topic_names.append(key)
        relation[key] = []
    patterna = r"适用于本文件。(.*?)$"
    patternb = r"本章节不适用。"
    for key in references.keys():
        match = re.search(patterna, references[key], re.DOTALL)
        if match:
            remaining_text = match.group(1).strip()
            references[key] = remaining_text
        match = re.search(patternb, references[key], re.DOTALL)
        if match:
            references[key] = ""
        log.info("extract_topic_and_dependency_from_references：" + key)
        log.info("extract_topic_and_dependency_from_references：" + references[key])

    graph = igraph.Graph(directed=True)  # 检查是否成环
    graph.add_vertices(len(topic_names))  # 节点编号从0到len-1

    # 使用正则表达式匹配每行中的汉字部分
    pattern = r"<br/>(.*?)(?=<br/>)|<br/>(.*)$"
    for key in references.keys():
        matches = re.finditer(pattern, references[key])
        # 提取文件名
        filenames = []
        for match in matches:
            filenames.append(match.group().strip())
        processed_filenames = []
        cleaned_filename = ""
        for filename in filenames:
            # 移除行首的 <br/>
            cleaned_filename = filename.replace("<br/>", "").strip()
            cleaned_filename = re.sub(r"[^\u4e00-\u9fa5\s\(]+", "", cleaned_filename).strip()
            # 再次使用正则表达式移除开头的非汉字字符
            cleaned_filename = re.sub(r"^[^a-zA-Z\u4e00-\u9fa5]*", "", cleaned_filename).strip()
        if cleaned_filename in topic_names:
            processed_filenames.append(cleaned_filename)
        relation[key] = processed_filenames
        array = relation[key]
        # 插入dependence里并返回
        if len(array) != 0:
            for element in array:
                graph.add_edge(topic_names.index(key), topic_names.index(element))
                # 检查图是否仍然是无环的
                if graph.is_dag():
                    dependence.append(str(topic_names.index(key)) + "_" + str(topic_names.index(element)))
                else:
                    # 如果形成环，撤销添加边的操作
                    graph.delete_edges([topic_names.index(key), topic_names.index(element)])
                    log.warn("extract_topic_and_dependency_from_references：插入" + key + "-" + element + "失败，存在相互引用")

    if len(dependence) == 0 and len(topic_names) >= 2:
        log.info("extract_topic_and_dependency_from_references：没有抽取到任何关系！")
        dependence.append("0_1")
    res = {"topics": topic_names, "dependence": dependence}
    return res
