# -*- coding: utf-8 -*-
# @Date     : 2024-03-08 14:19:30
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkImageToText.py
# @Brief    : image to text
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkPdfToImage import PdfToImage
from cnocr import CnOcr
import os
from pdfutils.WkLog_new import log
import time


class PdfToTextByOcr:
    """
    使用cnOcr库将pdf转为文本文件
    总体思路是: 1. 将pdf转为png图片 2. 调用cnOcr库进行文字识别 3. 输出结果
    """

    def __init__(self, pdf_path, tmp_images_dir="./tmp/images", debug=False):
        self.pdf_path = pdf_path  # pdf文件路径
        self.tmp_images_dir = tmp_images_dir  # 输出目录
        self.pdf_image_list = []  # 存放pdf转化后的图片路径列表
        self.debug = debug  # 是否输出调试信息
        self.page_num = -1  # pdf页数
        self.ocr = CnOcr()

        if not os.path.exists(self.pdf_path) or not os.path.isfile(self.pdf_path):
            raise Exception("文件不存在！")
        if not self.pdf_path.endswith(".pdf"):
            raise Exception("文件格式有误！")

        self.file_name = os.path.basename(self.pdf_path)
        self.file_name_without_ext = self.file_name.removesuffix(".pdf")

        self.verify_or_make_dir(self.tmp_images_dir)

    def verify_or_make_dir(self, path: str):
        if not path:
            return
        dirname = os.path.dirname(path)
        if not os.path.exists(dirname):
            os.makedirs(dirname)

    def pdfToImage(self):
        """
        将pdf文件转为图片
        """
        pdf_image_list = []
        if self.debug:
            log.info("开始转换pdf为图片...")
            start_time = time.time()

        from pdfplumber import open

        pdf = open(self.pdf_path)
        self.page_num = len(pdf.pages)

        bbox = pdf.pages[0].bbox
        width = bbox[2]
        height = bbox[3]

        if self.debug:
            log.info(f"pdf页面大小：{width}x{height}，总页数为：{self.page_num}")

        pdfToImage = PdfToImage(self.pdf_path, size=(width, height))  # 实例化PdfToImage类

        if self.debug:
            end_time = time.time()
            log.info(f"转化成功！ 耗时：{end_time - start_time:.2f}")

        for i in range(1, pdfToImage.total + 1):
            path = os.path.join(
                self.tmp_images_dir, self.file_name_without_ext + "_" + str(i) + ".png"
            )
            pdf_image_list.append(path)

            if self.debug:
                log.info(f"正在保存第{i}张图片...")
            # 保存图片
            pdfToImage.save(i, path)

        if self.debug:
            log.info("pdf转图片成功！")

        return pdf_image_list

    def imageToText(self, pdf_image_list):
        """
        图片转为文本
        """
        if self.debug:
            log.info("开始图片转文本...")
            start_time = time.time()

        text = ""
        for idx, path in enumerate(pdf_image_list):
            if self.debug:
                log.info("正在处理第{}张图片...".format(idx + 1))

            out = self.ocr.ocr(path)
            for line in out:
                text += line["text"] + "\n"

        if self.debug:
            end_time = time.time()
            log.info(f"图片转文本成功！ 耗时：{end_time - start_time:.2f}")

        return text

    def run(self, text_save_path=None):
        self.pdf_image_list = self.pdfToImage()
        text = self.imageToText(self.pdf_image_list)
        log.info("扫描件pdf转文本成功！")

        if text_save_path:
            self.verify_or_make_dir(text_save_path)
            with open(
                f"{text_save_path}/{self.file_name_without_ext}.txt", "w", encoding="utf-8"
            ) as f:
                f.write(text)
            log.info("文本文件保存成功！")

        return text
