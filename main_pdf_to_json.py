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
        rules=REGULAR_RULES,
        out_path=out_path,
        debug=debug,
    )
    content_tree = app.run()
    with open(f"{out_path}/{file_name_without_ext}.json", "w", encoding="utf-8") as f:
        json.dump(content_tree, f, ensure_ascii=False)


def run_in_folder(folder_path):
    file_list = os.listdir(folder_path)
    for file_name in file_list:
        file_path = os.path.join(folder_path, file_name)
        if os.path.isfile(file_path):
            run_in_one_file(file_path)


if __name__ == "__main__":
    start_time = time.time()
    # run_in_one_file("pdf\机体标准规范10份\CDS0148_B_民用飞机密封材料选用要求.pdf")
    run_in_folder("./pdf/20240612_内部标准液压10份")
    # run_in_one_file("pdf/20240612_内部标准液压10份/CDS2203_B_民用飞机液压电动泵安装设计准则.pdf", debug=True)
    end_time = time.time()
    print(
        f"Time used: {(end_time - start_time)}s",
    )

    # print(content)
    # print(unit_texts)
