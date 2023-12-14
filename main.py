# -*- coding: utf-8 -*-
# @Date     : 2023-12-14 16:50:56
# @Author   : WangKang
# @Blog     : kang17.xyz
# @Email    : 1686617586@qq.com
# @Filepath : main.py
# @Brief    : main
# Copyright 2023 WANGKANG, All Rights Reserved.
from utils.WkParseText import ParseText
import os

# 用来匹配第N级标题
# 为了提升程序的拓展性，采用用户可自定义方式，一般不会超过5级

""" # test1
regular_rules_for_titles = [
    r"(^[0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、]+$|前 言$)",
    r"(^[0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
]
match_page_header = r"(第[\d]+页 共[\d]+页|目 次)"
match_parse_start_tag = None
match_parse_start_tag = r"(^前 言$)"
 """

# test2
regular_rules_for_titles = [
    r"(^[0-9]+[.] .+$)",  # 汉字、字母、数字
    r"(^[0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
]
match_page_header = r"([0-9]+ [|]页)"
# match_parse_start_tag = None
match_parse_start_tag = r"(^1. 总则$)"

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

if __name__ == "__main__":
    root_dir = "./pdf_out"
    out_dir = "./pdf_parse"
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    # file_name = "test1_pdfplumber_without_catalog.txt"
    # file_name = "test1_pdfplumber.txt"
    # file_name = "test2_pdfplumber_without_catalog.txt"
    file_name = "test2_pdfplumber.txt"
    # file_name = "test3_pdfplumber.txt"

    # print(regular_rules_for_titles)

    app = ParseText(
        os.path.join(root_dir, file_name),
        regular_rules_for_titles,
        match_page_header,
        match_parse_start_tag,
    )
    # for i in range(1, 10):
    #     print(f"'{app.get_match_title_levels_of_n(i)}',")
    app.parseText()
    app.save_content_tree(
        os.path.join(out_dir, f"{file_name.removesuffix('.txt')}.json")
    )
    unit_texts = app.get_unit_texts_from_content_tree()
    with open(
        os.path.join(out_dir, f"{file_name.removesuffix('t.xt')}_unit_texts.text"),
        "w",
        encoding="utf-8",
    ) as f:
        f.write("\n".join(unit_texts))
