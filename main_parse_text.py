# -*- coding: utf-8 -*-
# @Date     : 2023-12-14 16:50:56
# @Author   : WangKang
# @Blog     : kang17.xyz
# @Email    : 1686617586@qq.com
# @Filepath : main.py
# @Brief    : main
# Copyright 2023 WANGKANG, All Rights Reserved.
from pdfutils.WkParseText import ParseText
from pdfutils.WkConfig import *
import os

# 用来匹配第N级标题
# 为了提升程序的拓展性，采用用户可自定义方式，一般不会超过5级

# test1
regular_rules_for_titles = [
    r"(^[0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、]+$|前 言$)",
    r"(^[0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
]
match_page_header = r"(第[\d]+页 共[\d]+页|目 次)"
match_parse_start_tag = None
match_parse_start_tag = r"(^前 言$|^1 范围$)"


""" # test2
regular_rules_for_titles = [
    r"(^[0-9]+[.] .+$)",  # 汉字、字母、数字
    r"(^[0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
]
match_page_header = r"([0-9]+ [|]页)"
# match_parse_start_tag = None
match_parse_start_tag = r"(^1. 总则$)" """

""" # test3
regular_rules_for_titles = [
    r"(第.+章 .+|参考文献|一般法律告知|权利声明)",  # 汉字、字母、数字
    r"(^[0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
]
match_page_header = r"(-[\d]+-|联想智慧教育技术白皮书)"
# match_parse_start_tag = None
match_parse_start_tag = r"(^第一章 智慧教育技术的发展背景$)" """

# # test4
# regular_rules_for_titles = [
#     # r"(第.+章 .+|参考文献|一般法律告知|权利声明)",  # 汉字、字母、数字
#     r"(前言|^[0-9]+ .+)",
#     r"(^[0-9]+[.][0-9]+ .+)",
#     r"(^[0-9]+[.][0-9]+[.][0-9]+ .+)",
#     r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
#     r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
#     r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
#     r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
#     r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
# ]
# match_page_header = r"(第[0-9]+页 共[0-9]+页)"
# match_parse_start_tag = r"(^1 范围$)"


def run_in_dir():
    root_dir = "./pdf_out2"
    out_dir = "./pdf_parse2"
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    # file_name = "test1_pdfplumber_without_catalog.txt"
    # file_name = "test1_pdfplumber.txt"
    # file_name = "test2_pdfplumber_without_catalog.txt"
    # file_name = "test2.txt"
    # file_name = "test3_pdfplumber.txt"

    # print(regular_rules_for_titles)

    # file_name = "后缘口盖结构设计规范.txt"
    # file_name = "结构机加件设计要求.txt"
    # file_name = "通用要求.txt"
    file_name = "系统支架结构设计规范.txt"

    app = ParseText(
        os.path.join(root_dir, file_name),
        regular_rules_for_titles,
        match_page_header,
        match_parse_start_tag,
    )
    app.parseText()
    app.save_content_tree(os.path.join(out_dir, f"{file_name.removesuffix('.txt')}.json"))
    unit_texts = app.get_unit_texts_from_content_tree()
    with open(
        os.path.join(out_dir, f"{file_name.removesuffix('.txt')}_unit_texts.txt"),
        "w",
        encoding="utf-8",
    ) as f:
        f.write("\n".join(unit_texts))


def run_in_file():
    # file_path = "./pdf/教科书/八年级上册物理.txt"
    # content_tree_path = "./pdf/教科书/八年级上册物理.json"
    # file_path = "./pdf/教科书/语文六年级上册.txt"
    # content_tree_path = "./pdf/教科书/语文六年级上册.json"
    # file_path = "./pdf/教科书/六年级道德与政治.txt"
    # content_tree_path = "./pdf/教科书/六年级道德与政治.json"
    # file_path = "./output.txt"
    # content_tree_path = "./pdf/教科书/电子教材-工程优化方法-正文.json"
    # file_path = "./pdf_out/教科书/软件工程 (李爱萍 崔冬华 李东生) (Z-Library)(OCR).txt"
    # file_path = "./pdf_out/教科书/数据库系统概论（第5版） (王珊 萨师煊) (Z-Library)(OCR).txt"
    # content_tree_path = (
    #     "./pdf_out/教科书/数据库系统概论（第5版） (王珊 萨师煊) (Z-Library)(OCR).json"
    # )
    # file_path = "./pdf_out/商飞/系统支架结构设计规范.txt"
    file_path = "./tmp/系统支架结构设计规范.txt"
    content_tree_path = "./tmp"
    out_path = "./tmp"
    app = ParseText(file_path=file_path, rule=regular_rules_for_商飞, out_path=out_path, debug=True)
    app.run()
    app.save_content_tree(content_tree_path)
    # unit = app.get_unit_texts_from_content_tree()
    # print(unit)


if __name__ == "__main__":
    # run_in_file()
    # file_path = "./examples/江西省人民政府1.txt"
    file_path = "./tmp/Print_of_CDS2718_A_中文_内部_source_text_after.txt"
    out_path = "./"
    text = open(file_path, "r", encoding="utf-8").read()
    app = ParseText(file_name="output2", text=text, rule=regular_rules_for_商飞, out_path=out_path, debug=False)
    app.run()
    app.save_content_tree(out_path)
