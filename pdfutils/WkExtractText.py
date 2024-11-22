# -*- coding: utf-8 -*-
# @Date     : 2024-11-22 16:46:21
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkExtractText.py
# @Brief    : 提取文本
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkBaseClass import BaseClass
from pdfutils.WkLog_new import log
import pymupdf


class ExtractText(BaseClass):
    MinTextNumPerPage = 10

    def __init__(self, pdf_type="auto", **kwargs):
        """
        参数请查阅BaseClass
        """
        super().__init__(**kwargs)
        self.pdf_type = pdf_type
        self.pdf_to_text_app = None
        self.pdf_to_text_ocr_app = None
        self.kwargs = kwargs
        self.page_nums = None

        if not self.file_path:
            raise ValueError("file_path cannot be empty")

        if self.file_path and not self.file_path.endswith(".pdf"):
            raise ValueError("file type is not pdf!")

    def run(self):
        if self.pdf_type == "normal":
            text = self.pdf_to_text()
            return text 
        elif self.pdf_type == "ocr":
            text = self.pdf_to_text_by_ocr()
            return text 
        elif self.pdf_type == "auto":
            log.info("自动识别pdf类型中。。。。")
            text = self.pdf_to_text()
            if (
                text.strip().replace(" ", "") == ""
                or len(text.strip().replace(" ", ""))
                < self.MinTextNumPerPage * self.get_pdf_page_nums()
            ):
                log.info("自动识别pdf类型为ocr")
                text = self.pdf_to_text_by_ocr()
            else:
                log.info("自动识别pdf类型为normal")
            return text 
        else:
            raise Exception("pdf类型错误")

    def pdf_to_text(self) -> str:
        doc = pymupdf.open(self.file_path)
        self.page_nums = doc.page_count
        log.info(f"pdf page nums: {self.page_nums}")

        text = ""
        for page in doc:
            text += page.get_text()
        return text

    def pdf_to_text_by_ocr(self) -> str:
        from pdfutils.WkPdfToTextByOcr import PdfToTextByOcr

        if not self.pdf_to_text_ocr_app:
            self.pdf_to_text_ocr_app = PdfToTextByOcr(**self.kwargs)
        text = self.pdf_to_text_ocr_app.run()
        return text

    def get_pdf_page_nums(self):
        if not self.page_nums:
            doc = pymupdf.open(self.file_path)
            self.page_nums = doc.page_count
        return self.page_nums
