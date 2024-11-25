# -*- coding: utf-8 -*-
# @Date     : 2024-11-19 15:45:27
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkUtils.py
# @Brief    : 一些有用的工具
# Copyright 2024 WANGKANG, All Rights Reserved.
import json
import uuid
import re


# @Date   : 2024-11-25 14:44:49
# @Author : WANGKANG
# @Brief  : 提取引用关系依赖关键词
def extract_yinyong_info_from_text(text):
    """提取引用关系依赖关键词"""
    res = re.findall("\n([\w-]+\d+\s[\u4e00-\u9fa5a-zA-Z0-9 ,]+)", text)
    res_list = []
    for i in res:
        res_list.append(i.replace("\n", " "))
    return res_list


# @Date   : 2024-11-25 14:45:12
# @Author : WANGKANG
# @Brief  : 解析json文件，生成可供前端渲染的树形结构数据。
def parse_json(total_course: dict):
    """解析json文件，生成可供前端渲染的树形结构数据。"""
    course_name = list(total_course.keys())[0]
    course_info_list = total_course.get(course_name)
    # print(course_info_list)

    res = []
    for course_info in course_info_list:
        course_name = list(course_info.keys())[0]
        course_content = list(course_info.values())[0]
        if type(course_content) == list:
            res.extend(parse_json_(course_content, course_name, 0))
        else:
            parse_res = {
                "key": str(uuid.uuid4()),
                "label": course_name,
                "content": "",
                "level": 0,
                "children": parse_json_(course_content, course_name, 1),
            }
            res.append(parse_res)

    return res


def parse_json_(course_info_list: list | dict | str, name, level):
    """递归子方法"""
    if type(course_info_list) == list:
        parse_res = {
            "key": str(uuid.uuid4()),
            "label": name,
            "content": course_info_list[0],
            "level": level,
            "children": parse_json_(course_info_list[1], name, level + 1),
        }
        return [parse_res]
    elif type(course_info_list) == dict:
        res = []
        for key, value in course_info_list.items():
            if type(value) == str:
                parse_res = {
                    "key": str(uuid.uuid4()),
                    "label": key,
                    "content": value,
                    "level": level,
                    "children": [],
                }
                res.append(parse_res)
            elif type(value) == list:
                parse_res = parse_json_(value, key, level)
                res.extend(parse_res)
            elif type(value) == dict:
                parse_res = {
                    "key": str(uuid.uuid4()),
                    "label": key,
                    "content": "",
                    "level": level,
                    "children": parse_json_(value, key, level + 1),
                }
                res.append(parse_res)
        return res
    # elif type(course_info_list) == str:
    #     parse_res = {
    #         "key": str(uuid.uuid4()),
    #         "label": name,
    #         "content": course_info_list,
    #         "children": [],
    #     }
    #     return [parse_res]


##################################  以下为插入数据库方法  ######################################################

from WkMysql import WkMysql
from WkMysql.WkMysql import _log
from WkLog import DEBUG, INFO
import json

_log.level = DEBUG

DB = WkMysql(host="10.181.234.182", user="root", password="root", database="kfs_dev")
TABLE = "comac_kf_base"

DB.set_table(TABLE).create_table(
    {
        "id": "int NOT NULL AUTO_INCREMENT PRIMARY KEY",
        "key": "varchar(255) NOT NULL",
        "label": "varchar(255) NOT NULL",
        "content": "TEXT NOT NULL",
        "level": "int NOT NULL",
        "parent_id": "int NOT NULL",
        "root_id": "int NOT NULL",
    },
    delete_if_exists=False,
)


# @Date   : 2024-11-25 14:46:22
# @Author : WANGKANG
# @Brief  : 按照路径读取json文件，并插入数据库
def insert_data_by_path(path: str):
    """按照路径读取json文件，并插入数据库"""
    content = json.loads(open(path, "r", encoding="utf-8").read())
    insert_data_by_content(content)


# @Date   : 2024-11-25 14:46:51
# @Author : WANGKANG
# @Brief  : 插入字典到数据库
def insert_data_by_content(content: dict):
    """插入字典到数据库"""
    # json_data = json.loads(open("input_out.json", "r").read())
    for item in content:
        insert_(item, -1, 0, root_id=-1)


def insert_(item, parent_id, level, root_id=-1):
    flag = DB.set_table(TABLE).exists({"key": item["key"]})
    if flag:
        print(f"key={item.get('key')} - {item.get('label')} 已存在，插入失败！")
        return
    DB.set_table(TABLE).insert_row(
        {
            "key": item["key"],
            "label": item["label"],
            "content": item["content"],
            "level": level,
            "parent_id": parent_id,
            "root_id": root_id,
        }
    )
    item_id = DB.set_table(TABLE).select_one(key=item["key"]).get("id")
    if root_id == -1:
        DB.set_table(TABLE).update({"id": item_id}, {"root_id": item_id})
        root_id = item_id
    if "children" in item:
        if not item["children"]:
            return
        for child in item["children"]:
            insert_(child, item_id, level + 1, root_id)


if __name__ == "__main__":
    ###############################################################################################
    # input_path = "./input.json"
    # output_path = "./output.json"
    # input_json = json.load(open(input_path, "r", encoding="utf-8"))
    # # print(input_json)
    # res = parse_json(input_json)
    # json.dump(res, open(output_path, "w", encoding="utf-8"), ensure_ascii=False, indent=4)

    ###############################################################################################
    # insert_data_by_path(r"test\input_out.json")

    ###############################################################################################
    import os
    import json

    input_dir = "./tmp"
    output_dir = "./tmp/out"
    merge_json = {}
    course_name = "test"
    res_list = []
    for file in os.listdir(input_dir):
        if file.endswith(".json"):
            input_json = json.load(open(os.path.join(input_dir, file), "r", encoding="utf-8"))
            res_list.append(input_json)

    merge_json[course_name] = res_list
    json.dump(merge_json, open(os.path.join(output_dir, "merge.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=4)

    parse_res = parse_json(json.load(open("./tmp/out/merge.json", "r", encoding="utf-8")))
    json.dump(parse_res, open(os.path.join(output_dir, "parse_res.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=4)

    insert_data_by_content(parse_res)
