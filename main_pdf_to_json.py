# -*- coding: utf-8 -*-
# @Date     : 2024-01-24 11:24:49
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_pdf_to_json.py
# @Brief    : 测试 WkPdfToContentTree
# Copyright 2024 WANGKANG, All Rights Reserved.

from utils.WkPdfToContentTree import PdfToContentTree

if __name__ == "__main__":
    app = PdfToContentTree(pdf_path="./pdf/商飞/系统支架结构设计规范.pdf", output_path="./pdf/商飞/系统支架结构设计规范.pdf", debug=True)
    app.run()
