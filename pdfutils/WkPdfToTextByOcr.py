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
from pdfutils.WkBaseClass import BaseClass


class PdfToTextByOcr(BaseClass):
    """
    使用cnOcr库将pdf转为文本文件
    总体思路是: 1. 将pdf转为png图片 2. 调用cnOcr库进行文字识别 3. 输出结果
    """

    def __init__(self, save_image: bool = False, **kwargs):
        """
        save_image: 是否保存图片
        kwargs: 其他参数
        参数请查阅BaseClass
        """
        super().__init__(**kwargs)
        self.save_image = save_image

        if self.file_path and not self.file_path.endswith(".pdf"):
            raise ValueError("file type is not pdf!")

        self.save_image_dir = os.path.join(self.out_path, "pdf_to_images")
        if self.save_image:
            self.verify_or_make_dir(self.save_image_dir)

        self.page_num = -1  # pdf页数
        self.ocr = CnOcr()

    def pdfToImage(self):
        """
        将pdf文件转为图片
        """
        if self.debug:
            log.info("开始转换pdf为图片...")
            start_time = time.time()

        from pdfplumber import open

        pdf = open(self.file_path)
        self.page_num = len(pdf.pages)

        bbox = pdf.pages[0].bbox
        width = bbox[2]
        height = bbox[3]

        if self.debug:
            log.info(f"pdf页面大小：{width}x{height}，总页数为：{self.page_num}")

        pdfToImage = PdfToImage(self.file_path, size=(width, height))  # 实例化PdfToImage类

        if self.debug:
            end_time = time.time()
            log.info(f"转化成功！ 耗时：{end_time - start_time:.2f}")

        if self.save_image:
            for i in range(1, pdfToImage.total + 1):
                path = os.path.join(
                    self.save_image_dir, self.file_name_without_suffix + "_" + str(i) + ".png"
                )

                if self.debug:
                    log.info(f"正在保存第{i}张图片...")
                # 保存图片
                pdfToImage.save(i, path)

        if self.debug:
            log.info("pdf转图片成功！")

        return pdfToImage.get_images()

    def imageToText(self, pdf_image_list):
        """
        图片转为文本
        """
        if self.debug:
            log.info("开始图片转文本...")
            start_time = time.time()

        text = ""
        for idx, image in enumerate(pdf_image_list):
            if self.debug:
                log.info("正在处理第{}张图片...".format(idx + 1))

            out = self.ocr.ocr(image)
            for line in out:
                text += line["text"] + "\n"

        if self.debug:
            end_time = time.time()
            log.info(f"图片转文本成功！ 耗时：{end_time - start_time:.2f}")

        return text

    def run(self) -> str:
        self.pdf_image_list = self.pdfToImage()
        text = self.imageToText(self.pdf_image_list)

        return text
