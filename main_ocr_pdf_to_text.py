# -*- coding: utf-8 -*-
# @Date     : 2024-03-08 14:35:26
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_ocr_pdf_to_text.py
# @Brief    : 测试WkPdfToTxtByOCR类
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkPdfToTextByOcr import PdfToTextByOcr
from pdfutils.WkConfig import *
import time

# from pdfutils.WkParseText import ParseText

if __name__ == "__main__":
    # file_path = "./pdf/商飞/后缘口盖结构设计规范.pdf"
    file_path = "pdf/教科书/541c5cb6_2890_11ef_bde0_94e6f75f13d7.pdf"
    start_time = time.time()
    app = PdfToTextByOcr(
        save_image=True, file_path=file_path, rule=regular_rules_for_商飞, debug=True
    )
    res = app.run()
    end_time = time.time()
    print("耗时：", end_time - start_time)
    with open("./tmp.txt", "w", encoding="utf-8") as f:
        f.write(res)

    # parseText = ParseText(debug=False)
    # parseText.run(text=text, file_name_without_ext="数据库系统概论")
    # parseText.save_content_tree(path="./tmp/tmp.json")
    # parseText.save_unit_texts(path="./tmp/tmp_units.txt")
