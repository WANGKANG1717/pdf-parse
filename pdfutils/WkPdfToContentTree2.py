# -*- coding: utf-8 -*-
# @Date     : 2024-01-24 11:13:06
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : utils\WkPdfToContentTree.py
# @Brief    : 综合之前的解析工作，直接将pdf解析成树形结构，并输出到文件中。
# Copyright 2024 WANGKANG, All Rights Reserved.

import os
import json
from flask import g
from pdfutils.WkFormatText import FormatText
from pdfutils.WkLog_new import log
from pdfutils.WkParseText import ParseText
from pdfutils.WkPdfToText import PdfToText
from pdfutils.WkBaseClass import BaseClass
from pdfutils.WkRefuse import isRefuseAnalysis

import pdfutils.extract_topics_tree_json as Tree
# from pdfutils.new import get_dependency
import pymupdf


class PdfToContentTree(BaseClass):
    def __init__(self, pdf_type="auto", enable_refuse=True, limit_deep= 2, limit_wide = 5, **kwargs):
        """
        参数请查阅BaseClass
        """
        super().__init__(**kwargs, need_rule=False)
        self.pdf_type = pdf_type
        self.kwargs = kwargs
        self.pdf_to_text_app = None
        self.pdf_to_text_ocr_app = None
        self.parse_text_app = None
        self.best_rule = None
        self.extract_info = None
        self.page_num = -1
        self.enable_refuse = enable_refuse
        self.refuse_limit_deep = limit_deep
        self.refuse_limit_wide = limit_wide

        if not self.file_path:
            raise ValueError("file_path cannot be empty")

        if self.file_path and not self.file_path.endswith(".pdf"):
            raise ValueError("file type is not pdf!")

        # if not self.rules:
        #     raise ValueError("rules cannot be empty")

    def run(self) -> dict:
        text = PdfToText(file_path=self.file_path, out_path=self.out_path, debug=self.debug, need_rule=False).run()
        text_format = self.format_text(text)
        with open(os.path.join(self.out_path, f"{self.file_name_without_suffix}_format.txt"), "r", encoding="utf-8",errors='ignore') as f:
            lines = f.readlines()
        # 解析文本内容
        json_text = Tree.run(lines)
        with open(os.path.join(self.out_path, f"{self.file_name_without_suffix}_format.json"), "w", encoding="utf-8") as f:
                json.dump(json_text, f, ensure_ascii=False)

        # 关系抽取
        # get_dependency(json_text, f"{self.out_path}/{self.file_name_without_suffix}")

        pdf_valid = True
        if self.enable_refuse:
            pdf_valid = not isRefuseAnalysis(json_text, self.refuse_limit_deep, self.refuse_limit_wide)
        return json_text, pdf_valid

    def get_content_tree(self):
        return self.parse_text_app.get_content_tree()

    def pdf_to_text(self) -> str:
        if not self.pdf_to_text_app:
            self.pdf_to_text_app = PdfToText(rule=self.best_rule, **self.kwargs)
        text = self.pdf_to_text_app.run()
        return text

    def pdf_to_text_by_ocr(self) -> str:
        from pdfutils.WkPdfToTextByOcr import PdfToTextByOcr

        if not self.pdf_to_text_ocr_app:
            self.pdf_to_text_ocr_app = PdfToTextByOcr(rule=self.best_rule, **self.kwargs)
        text = self.pdf_to_text_ocr_app.run()
        return text

    def format_text(self, text):
        text_format = FormatText(
            file_path=self.file_path,
            out_path=self.out_path,
            text=text,
            rule=self.rule,
            debug=self.debug,
        ).run()

        if True:
            with open(os.path.join(self.out_path, f"{self.file_name_without_suffix}_format.txt"), "w", encoding="utf-8") as f:
                f.write(text_format)
        return text_format

    def parse_text(self, text: str):
        if not self.parse_text_app:
            self.parse_text_app = ParseText(need_format=False, text=text, **self.kwargs)
        return self.parse_text_app.run()

    def get_unit_texts(self, output_dir=None):
        return self.parse_text_app.get_unit_texts()

    def get_pdf_page_nums(self):
        if self.page_num == -1:
            try:
                with pymupdf.open(self.file_path) as pdf:
                    self.page_num = pdf.page_count
            except Exception as e:
                log.error(f"获取pdf页数失败：{e}")
                self.page_num = -1
        return self.page_num
