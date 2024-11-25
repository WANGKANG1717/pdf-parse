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


def extract_yinyong_info_from_text(text):
    """提取引用关系依赖关键词"""
    res = re.findall("\n([\w-]+\d+\s[\u4e00-\u9fa5a-zA-Z0-9 ,]+)", text)
    res_list = []
    for i in res:
        res_list.append(i.replace("\n", " "))
    return res_list


def parse_json(total_course: dict):
    """解析json文件，生成可供前端渲染的树形结构数据。"""
    course_name = list(total_course.keys())[0]
    course_info_list = total_course.get(course_name)
    print(course_info_list)

    res = []
    for course_info in course_info_list:
        course_name = list(course_info.keys())[0]
        course_content = list(course_info.values())[0]
        if type(course_content) == list:
            res.extend(parse_json_(course_content, course_name))
        else:
            parse_res = {
                "key": str(uuid.uuid4()),
                "label": course_name,
                "content": "",
                "children": parse_json_(course_content, course_name),
            }
            res.append(parse_res)

    return res


def parse_json_(course_info_list: list | dict | str, name):
    if type(course_info_list) == list:
        parse_res = {
            "key": str(uuid.uuid4()),
            "label": name,
            "content": course_info_list[0],
            "children": parse_json_(course_info_list[1], name),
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
                    "children": [],
                }
                res.append(parse_res)
            elif type(value) == list:
                parse_res = parse_json_(value, key)
                res.extend(parse_res)
            elif type(value) == dict:
                parse_res = {
                    "key": str(uuid.uuid4()),
                    "label": key,
                    "content": "",
                    "children": parse_json_(value, key),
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


from WkMysql import WkMysql
import json

DB = WkMysql(host="localhost", user="root", password="123456", database="tmp")
TABLE = "test"

DB.set_table(TABLE).create_table(
    {
        "id": "int NOT NULL AUTO_INCREMENT PRIMARY KEY",
        "key": "varchar(255) NOT NULL",
        "label": "varchar(255) NOT NULL",
        "content": "varchar(255) NOT NULL",
        "level": "int NOT NULL",
        "parent_id": "int NOT NULL",
        "root_id": "int NOT NULL",
    },
    delete_if_exists=False,
)


def insert_data_by_path(path: str):
    content = json.loads(open(path, "r", encoding="utf-8").read())
    insert_data_by_content(content)


def insert_data_by_content(content: dict):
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
        for child in item["children"]:
            insert_(child, item_id, level + 1, root_id)


if __name__ == "__main__":
    insert_data_by_path(r"test\input_out.json")
    # input_path = "./input.json"
    # output_path = "./output.json"
    # input_json = json.load(open(input_path, "r", encoding="utf-8"))
    # # print(input_json)
    # res = parse_json(input_json)
    # json.dump(res, open(output_path, "w", encoding="utf-8"), ensure_ascii=False, indent=4)
