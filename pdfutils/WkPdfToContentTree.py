# -*- coding: utf-8 -*-
# @Date     : 2024-01-24 11:13:06
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : utils\WkPdfToContentTree.py
# @Brief    : 综合之前的解析工作，直接将pdf解析成树形结构，并输出到文件中。
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkLog_new import log
from pdfutils.WkParseText import ParseText
from pdfutils.WkPdfToText import PdfToText
from pdfutils.WkSelectBestRegularRules import SelectBestRegularRules
from pdfutils.WkBaseClass import BaseClass


class PdfToContentTree(BaseClass):
    MinTextNumPerPage = 10

    def __init__(self, pdf_type="auto", **kwargs):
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

        if not self.file_path:
            raise ValueError("file_path cannot be empty")

        if self.file_path and not self.file_path.endswith(".pdf"):
            raise ValueError("file type is not pdf!")

        if not self.rules:
            raise ValueError("rules cannot be empty")

    def run(self) -> dict:
        self.best_rule, self.extract_info = SelectBestRegularRules(
            need_rule=False, **self.kwargs
        ).run()

        text_format = self.extract_info.get("text_format")

        # # 解析pdf文件
        # if self.pdf_type == "normal":
        #     text = self.pdf_to_text()
        # elif self.pdf_type == "ocr":
        #     text = self.pdf_to_text_by_ocr()
        # elif self.pdf_type == "auto":
        #     log.info("自动识别pdf类型中。。。。")
        #     text = self.pdf_to_text()
        #     if (
        #         text.strip().replace(" ", "") == ""
        #         or len(text.strip().replace(" ", ""))
        #         < self.MinTextNumPerPage * self.get_pdf_page_nums()
        #     ):
        #         log.info("自动识别pdf类型为ocr")
        #         text = self.pdf_to_text_by_ocr()
        #     else:
        #         log.info("自动识别pdf类型为normal")
        # else:
        #     raise Exception("pdf类型错误")

        # 解析文本内容
        return self.parse_text(text_format)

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

    def parse_text(self, text: str):
        if not self.parse_text_app:
            self.parse_text_app = ParseText(
                need_format=False, text=text, rule=self.best_rule, **self.kwargs
            )
        return self.parse_text_app.run()

    def get_unit_texts(self, output_dir=None):
        return self.parse_text_app.get_unit_texts()

    def get_pdf_page_nums(self):
        if self.pdf_type == "normal" or self.pdf_type == "auto":
            if self.pdf_to_text_app:
                return self.pdf_to_text_app.get_pdf_page_nums()
            else:
                return -1
        elif self.pdf_type == "ocr":
            if self.pdf_to_text_ocr_app:
                return self.pdf_to_text_ocr_app.page_num
            else:
                return -1
