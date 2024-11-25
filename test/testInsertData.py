# -*- coding: utf-8 -*-
# @Date     : 2024-11-22 13:31:43
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : test.py
# @Brief    : 测试树形结构
# Copyright 2024 WANGKANG, All Rights Reserved.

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
    # insert_data()
    pass
insert_data_by_path(r"test\input_out.json")
