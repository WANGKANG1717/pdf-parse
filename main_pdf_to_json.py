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

from pdfutils.WkLog_new import log, INFO, ERROR

log.config.level = INFO

if __name__ == "__main__":
    start_time = time.time()
    out_path = "./tmp"
    app = PdfToContentTree(
        file_path="./pdf/商飞/后缘口盖结构设计规范.pdf",
        # file_path="./pdf/扫描件/浙江省人民政府文件.pdf",
        # file_path="./pdf/教科书/八年级上册物理.pdf",
        rules=REGULAR_RULES,
        out_path=out_path,
        debug=True,
    )
    content_tree = app.run()
    with open(f"{out_path}/八年级上册物理.json", "w", encoding="utf-8") as f:
        json.dump(content_tree, f, ensure_ascii=False)
    end_time = time.time()
    print(
        f"Time used: {(end_time - start_time)}s",
    )

    # print(content)
    # print(unit_texts)
