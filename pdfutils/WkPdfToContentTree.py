# -*- coding: utf-8 -*-
# @Date     : 2024-01-24 11:13:06
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : utils\WkPdfToContentTree.py
# @Brief    : 综合之前的解析工作，直接将pdf解析成树形结构，并输出到文件中。
# Copyright 2024 WANGKANG, All Rights Reserved.

import os
from pdfutils.WkLog_new import log
from pdfutils.WkParseText import ParseText
from pdfutils.WkPdfToText import PdfToText


class PdfToContentTree:
    def __init__(self, pdf_path, output_dir, debug=False):
        self.pdf_path = pdf_path
        self.output_dir = output_dir
        self.debug = debug

        self.pdf_name = os.path.basename(pdf_path)
        self.pdf_name_without_ext = self.pdf_name.split(".")[0]

    def run(self):
        # 解析pdf文件
        text = PdfToText(
            self.pdf_path,
            f"{self.output_dir}/{self.pdf_name_without_ext}.txt",
            f"{self.output_dir}/extract_table/",
            f"{self.output_dir}/extract_image/",
            debug=self.debug,
        ).run_2()

        # 解析文本内容
        app = ParseText(path=f"{self.output_dir}/{self.pdf_name_without_ext}.txt", text=text, debug=self.debug)
        app.parseText()
        app.save_content_tree(f"{self.output_dir}/{self.pdf_name_without_ext}.json")
        unit_texts = app.get_unit_texts_from_content_tree()
        with open(f"{self.output_dir}/{self.pdf_name_without_ext}_unit_texts.txt", "w", encoding="utf-8") as f:
            for unit_text in unit_texts:
                f.write(unit_text + "\n")

        log.info(f"解析pdf文件 {self.pdf_path} 成功，输出路径为 {self.output_dir}")
