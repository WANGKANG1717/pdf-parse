# -*- coding: utf-8 -*-
# @Date     : 2024-01-24 11:24:49
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_pdf_to_json.py
# @Brief    : 测试 WkPdfToContentTree
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkPdfToContentTree import PdfToContentTree
from pdfutils.WkConfig import *
import time
import json
import os

from pdfutils.WkLog_new import log, INFO, ERROR, DEBUG

log.config.level = DEBUG


def run_in_one_file(file_path, debug=False):
    out_path = "./tmp"
    file_name = os.path.basename(file_path)
    file_name_without_ext = os.path.splitext(file_name)[0]
    app = PdfToContentTree(
        file_path=file_path,
        rule=regular_rules_for_商飞,
        out_path=out_path,
        debug=debug,
    )
    content_tree = app.run()
    with open(f"{out_path}/{file_name_without_ext}.json", "w", encoding="utf-8") as f:
        json.dump(content_tree, f, ensure_ascii=False)


def run_in_folder(folder_path, debug=False):
    file_list = os.listdir(folder_path)
    for file_name in file_list:
        file_path = os.path.join(folder_path, file_name)
        if os.path.isfile(file_path):
            run_in_one_file(file_path, debug)


def run_in_folder_No_PDF2TXT(folder_path, out_folder="json_out", debug=False):
    from pdfutils.WkFormatText import FormatText
    from pdfutils.WkParseText import ParseText
    from pdfutils.WkConfig import regular_rules_for_商飞

    dir_list = os.listdir(folder_path)
    for dir_name in dir_list:
        dir_name:str
        if os.path.isfile(os.path.join(folder_path, dir_name)) and dir_name.endswith(".md"):
            file_path = os.path.join(folder_path, dir_name)
            dir_name=dir_name.removesuffix(".md")
        else:
            if not os.path.isdir(os.path.join(folder_path, dir_name)):
                continue
            file_path = os.path.join(folder_path, dir_name, dir_name + ".md")
            if not os.path.exists(file_path):
                continue

        text = open(file_path, "r", encoding="utf-8").read()
        format_app = FormatText(text=text, rule=regular_rules_for_商飞, debug=debug)
        format_text = format_app.run()
        parse_text = ParseText(text=format_text, file_name=dir_name, rule=regular_rules_for_商飞, debug=debug)
        content_tree = parse_text.run()
        with open(f"./{out_folder}/{dir_name}.json", "w", encoding="utf-8") as f:
            json.dump(content_tree, f, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    start_time = time.time()
    # run_in_folder("./pdf/20240612_内部标准液压10份", debug=True)
    # run_in_one_file("./pdf/20240612_内部标准液压10份/CDS2289_A_民用飞机液压管路连接件选用及安装规范.pdf", debug=True)
    # run_in_one_file("pdf/20240612_内部标准液压10份/CDS2203_B_民用飞机液压电动泵安装设计准则.pdf", debug=True)
    # run_in_folder("./pdf/机体标准规范10份", debug=True)
    # run_in_one_file("./pdf/机体标准规范10份/CDS2178_B民用飞机电搭接规范.pdf", debug=True)
    # run_in_one_file("./pdf/机体标准规范10份/CDS5070_B_民用飞机结构公差要求.pdf", debug=True)
    # run_in_one_file("./pdf/机体标准规范10份/CDS2178_B民用飞机电搭接规范.pdf", debug=True)
    # run_in_one_file("./pdf/机体标准规范10份/CDS0148_B_民用飞机密封材料选用要求.pdf", debug=True)
    # Print_of_CDS2718_A_中文_内部
    # CDS5823_A_民用飞机短舱结构防火密封设计要求
    # 第12册(飞行控制系统和液压系统设计)
    # run_in_folder("./pdf/商飞", debug=True)
    # run_in_one_file("./pdf/商飞/CDS5823_A_民用飞机短舱结构防火密封设计要求.pdf", debug=True)
    # run_in_one_file("./pdf/商飞/后缘口盖结构设计规范.pdf", debug=True)
    # run_in_one_file("./pdf/商飞/CDS5324_B_民用飞机短舱和吊挂结构防火设计规范.pdf", debug=True)
    # run_in_folder("./pdf/商飞新问题", debug=True)
    # run_in_one_file(r"pdf/商飞/CDS0148_B_民用飞机密封材料选用要求.pdf", debug=True)
    # run_in_folder(r"pdf\液压设计CDS\all_pdf", debug=True)
    # run_in_one_file("./pdf/西交6份/CDS5324_B_民用飞机短舱和吊挂结构防火设计规范.pdf", debug=True)
    # run_in_one_file("./pdf/all/后缘口盖结构设计规范.pdf", debug=True)
    run_in_folder_No_PDF2TXT(r"pdf\液压设计CDS\all_pdf", out_folder="json_out_all_tmp", debug=True)
    end_time = time.time()
    print(
        f"Time used: {(end_time - start_time)}s",
    )

    # print(content)
    # print(unit_texts)
    # 后缘口盖结构设计规范
    # CDS0148_B_民用飞机密封材料选用要求
    # CDS5324_B_民用飞机短舱和吊挂结构防火设计规范
