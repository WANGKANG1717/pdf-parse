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
    def __init__(self, pdf_path, debug=False):
        self.pdf_path = pdf_path
        self.debug = debug

        self.pdf_name = os.path.basename(pdf_path)
        self.pdf_name_without_ext = self.pdf_name.split(".")[0]

        self.parseTextApp = None

    def verify_or_make_dir(self, path: str):
        if not path:
            raise Exception("路径为空")
        dirname = os.path.dirname(path)
        if not os.path.exists(dirname):
            os.makedirs(dirname)

    def run(self, output_dir=None):
        # 解析pdf文件
        if output_dir:
            self.verify_or_make_dir(output_dir)
            text = PdfToText(
                self.pdf_path,
                f"{output_dir}/{self.pdf_name_without_ext}.txt",
                f"{output_dir}/extract_table/",
                f"{output_dir}/extract_image/",
                debug=self.debug,
            ).run()
        else:
            text = PdfToText(
                self.pdf_path,
                debug=self.debug,
            ).run()

        # 解析文本内容
        self.parseTextApp = ParseText(debug=self.debug)
        self.parseTextApp.run(text=text, file_name_without_ext=self.pdf_name_without_ext)

    def get_content_tree(self, output_dir=None):
        if output_dir:
            self.verify_or_make_dir(output_dir)
            self.parseTextApp.save_content_tree(f"{output_dir}/{self.pdf_name_without_ext}.json")
        return self.parseTextApp.content_tree

    def get_unit_texts(self, output_dir=None):
        if output_dir:
            self.verify_or_make_dir(output_dir)
            unit_texts = self.parseTextApp.get_unit_texts_from_content_tree()
            with open(f"{output_dir}/{self.pdf_name_without_ext}_unit_texts.txt", "w", encoding="utf-8") as f:
                for unit_text in unit_texts:
                    f.write(unit_text + "\n")

        return unit_texts
