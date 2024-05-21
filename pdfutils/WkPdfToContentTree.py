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
from pdfutils.WkPdfToTextByOcr import PdfToTextByOcr


class PdfToContentTree:
    MinTextNumPerPage = 10  # 最小的文本页数 用来判断pdf类型

    def __init__(
        self, pdf_path, file_name_without_ext=None, pdf_type="auto", debug=False, *args, **kwargs
    ):
        """
        :param: pdf_path: pdf文件路径
        :param: file_name_without_ext: pdf文件名（不含扩展名）
        :param: pdf_type: pdf类型 auto表示自动识别类型 normal表示正常pdf ocr表示需要ocr识别的pdf
        :param: debug: 是否开启debug模式
        """
        self.pdf_path = pdf_path
        self.debug = debug
        self.pdfToTextApp = None  # 解析pdf文件
        self.pdfToTextOcrApp = None  # 解析ocr识别的pdf文件
        self.parseTextApp = None  # 解析文本内容
        self.pdf_type = pdf_type
        self.args = args
        self.kwargs = kwargs

        # print(self.args)
        # print(self.kwargs)

        if not file_name_without_ext:
            self.pdf_name = os.path.basename(pdf_path)
            self.pdf_name_without_ext = self.pdf_name.split(".")[0]
        else:
            self.pdf_name = f"{file_name_without_ext}.pdf"
            self.pdf_name_without_ext = file_name_without_ext

    def verify_or_make_dir(self, path: str):
        if not path:
            raise Exception("路径为空")
        dirname = os.path.dirname(path)
        if not os.path.exists(dirname):
            os.makedirs(dirname)

    def run(self, output_dir=None):
        # 解析pdf文件
        if self.pdf_type == "normal":
            text = self.pdf_to_text(output_dir=output_dir)
        elif self.pdf_type == "ocr":
            text = self.pdf_to_text_by_ocr(output_dir=output_dir)
        elif self.pdf_type == "auto":
            log.warn("自动识别pdf类型中。。。。")
            text = self.pdf_to_text(output_dir=output_dir)
            if (
                text.strip().replace(" ", "") == ""
                or len(text.strip().replace(" ", ""))
                < self.MinTextNumPerPage * self.get_pdf_page_nums()
            ):
                log.warn("自动识别pdf类型为ocr")
                text = self.pdf_to_text_by_ocr(output_dir=output_dir)
            else:
                log.warn("自动识别pdf类型为normal")
        else:
            raise Exception("pdf类型错误")

        # 解析文本内容
        self.parseTextApp = ParseText(debug=self.debug)
        self.parseTextApp.run(text=text, file_name_without_ext=self.pdf_name_without_ext)

    def get_content_tree(self, output_dir=None):
        if output_dir:
            self.parseTextApp.save_content_tree(f"{output_dir}/{self.pdf_name_without_ext}.json")
        return self.parseTextApp.get_content_tree()

    def pdf_to_text(self, output_dir=None) -> str:
        if output_dir:
            self.verify_or_make_dir(output_dir)
            self.pdfToTextApp = PdfToText(
                file_path=self.pdf_path,
                start_page=1,
                extract_table_dir=f"{output_dir}/extract_table/",
                extract_image_dir=f"{output_dir}/extract_image/",
                debug=self.debug,
            )
            text = self.pdfToTextApp.run()
        else:
            self.pdfToTextApp = PdfToText(
                file_path=self.pdf_path,
                debug=self.debug,
            )
            text = self.pdfToTextApp.run()
        return text

    def pdf_to_text_by_ocr(self, output_dir=None) -> str:
        if output_dir:
            self.pdfToTextOcrApp = PdfToTextByOcr(pdf_path=self.pdf_path, debug=self.debug)
            text = self.pdfToTextOcrApp.run(text_save_path=output_dir)
        else:
            app = PdfToTextByOcr(pdf_path=self.pdf_path, debug=self.debug)
            text = app.run()
        return text

    def get_unit_texts(self, output_dir=None):
        if output_dir:
            self.parseTextApp.save_unit_texts(
                f"{output_dir}/{self.pdf_name_without_ext}_unit_texts.txt"
            )

        return self.parseTextApp.get_unit_texts()

    def get_pdf_page_nums(self):
        if self.pdf_type == "normal" or self.pdf_type == "auto":
            if self.pdfToTextApp:
                return self.pdfToTextApp.get_pdf_page_nums()
            else:
                return -1
        elif self.pdf_type == "ocr":
            if self.pdfToTextOcrApp:
                return self.pdfToTextOcrApp.page_num
            else:
                return -1
