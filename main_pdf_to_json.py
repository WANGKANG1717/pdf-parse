# -*- coding: utf-8 -*-
# @Date     : 2024-01-24 11:24:49
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_pdf_to_json.py
# @Brief    : 测试 WkPdfToContentTree
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkPdfToContentTree import PdfToContentTree

if __name__ == "__main__":
    app = PdfToContentTree(pdf_path="./pdf/商飞/结构机加件设计要求.pdf", debug=False)
    app.run("./output")
    content = app.get_content_tree(output_dir="./output")
    unit_texts = app.get_unit_texts(output_dir="./output")

    # print(content)
    # print(unit_texts)
