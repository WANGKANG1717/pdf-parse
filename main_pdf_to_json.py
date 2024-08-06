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

from pdfutils.WkLog_new import log, INFO, ERROR, DEBUG

log.config.level = DEBUG

if __name__ == "__main__":
    start_time = time.time()
    out_path = "./tmp"
    app = PdfToContentTree(
        # file_path="pdf/商飞_merge/760.pdf",
        # file_path="pdf\商飞\第12册(飞行控制系统和液压系统设计).pdf",
        # file_path="./pdf/商飞_merge/33.pdf",
        # file_path="./pdf/商飞/机翼结构通用设计要求.pdf",
        # file_path="./pdf/商飞/123123_12312312_123123222_后缘口盖结构设计规范.pdf",
        # file_path="./pdf/商飞/大飞机出版工程——民用飞机总体设计.pdf",
        # file_path="pdf/商飞/结构机加件设计要求.pdf",
        # file_path="pdf/商飞/系统支架结构设计规范.pdf",
        # file_path="pdf/商飞_new/吊挂连接结构静强度分析方法.pdf",
        # file_path="pdf/商飞_new/扰流板悬挂接头设计规范.pdf",
        # file_path="pdf/商飞_new/翼身连接及中外翼对接静强度分析方法.pdf",
        # file_path="pdf/商飞_new/油箱密封设计指南.pdf",
        # file_path="./pdf/扫描件/浙江省人民政府文件.pdf",
        # file_path="./pdf/教科书/八年级上册物理.pdf",
        # file_path="./pdf/教科书/八年级下册物理.pdf",
        # file_path="./pdf/教科书/541c5cb6_2890_11ef_bde0_94e6f75f13d7.pdf",
        # file_path='C:/Users/WANGKANG/Downloads/359bf320_34f0_11ef_b08f_1739602184f5.pdf',
        # file_path="./pdf/教科书/123.pdf",
        # file_path="./pdf/教科书/六年级道德与政治.pdf",
        rules=REGULAR_RULES,
        out_path=out_path,
        debug=True,
    )
    content_tree = app.run()
    with open(f"{out_path}/result.json", "w", encoding="utf-8") as f:
        json.dump(content_tree, f, ensure_ascii=False)
    end_time = time.time()
    print(
        f"Time used: {(end_time - start_time)}s",
    )

    # print(content)
    # print(unit_texts)
