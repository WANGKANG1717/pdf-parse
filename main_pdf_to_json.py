# -*- coding: utf-8 -*-
# @Date     : 2024-01-24 11:24:49
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_pdf_to_json.py
# @Brief    : 测试 WkPdfToContentTree
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkPdfToContentTree import PdfToContentTree
import time

if __name__ == "__main__":
    start_time = time.time()
    app = PdfToContentTree(
        # pdf_path="./pdf/商飞_new/翼身连接及中外翼对接静强度分析方法.pdf",
        pdf_path="./pdf/教科书/数据库系统概论.pdf",
        pdf_type="auto",
        debug=True,
    )
    # app = PdfToContentTree(pdf_path="./pdf/教科书/数据库系统概论（第5版） (王珊 萨师煊) (Z-Library)(OCR).pdf", debug=True)
    app.run("./output")
    content = app.get_content_tree(output_dir="./output")
    # unit_texts = app.get_unit_texts(output_dir="./output")
    end_time = time.time()
    print(
        f"Time used: {(end_time - start_time)}s",
    )

    # print(content)
    # print(unit_texts)
