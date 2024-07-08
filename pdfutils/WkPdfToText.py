# -*- coding: utf-8 -*-
# @Date     : 2023-12-14 19:26:24
# @Author   : WANGKANG
# @Email    : 1686617586@qq.com
# @Filepath : PdfToText.py
# @Brief    : pdf转txt
# Copyright 2023 WANGKANG, All Rights Reserved.

import os
import traceback
import pymupdf
import random
import re
import uuid

from pdfutils.WkLog_new import log
from pdfutils.WkConfig import FAKE_URL
from pdfutils.WkConfig import get_fake_page_number
from pdfutils.WkBaseClass import BaseClass

""" 
20240705 使用pymupdf重构
"""


class PdfToText(BaseClass):
    # todo 由于page.toimage()导致的pdf尺寸不同，可能导致一些细微的差异，这里需要从长计议
    INVALID_IMG_WIDTH_GAP = 50  # 有效图片的最小宽度差
    INVALID_IMG_HEIGHT_GAP = 50  # 有效图片的最小宽度差
    NAME_IMG_DISTANCE_GAP = 100  # 关联图片和名字的距离差
    IMAGE_MERGE_WIATH_GAP = 50  # 合并两张图片的最小距离宽度差
    IMAGE_MERGE_HEIGHT_GAP = 25  # 合并两张图片的最小距离高度差
    IMAGE_CONTAIN_GAP = 25  # 判断图片是否包含子图片的误差

    # 用以替换文件名中的非法符号
    WINDOWS_RESERVED_SYMBOLS = {
        "\\": "-",
        "/": "-",
        ":": "：",
        "*": "~",
        "?": "？",
        "<": "[",
        ">": "]",
        "|": "!",
    }

    def __init__(self, **kwargs):
        """
        参数请查阅BaseClass
        """
        super().__init__(**kwargs)
        self.page_nums = 0  # 页数

        # 图片提取目录 这里讲提取的图片和提取的表格图片存放到一个文件夹下，不再分开存放，并且将两个提取算法合并
        if self.out_path:
            self.extract_image_dir = os.path.join(self.out_path, "images")
            self.verify_or_make_dir(self.extract_image_dir)
        else:
            self.extract_image_dir = None

        if not self.file_path:
            raise ValueError("file_path cannot be empty")

        if self.file_path and not self.file_path.endswith(".pdf"):
            raise ValueError("file type is not pdf!")

    def run(self):
        """
        运行pdf转txt
        :return: txt内容
        """
        with pymupdf.open(self.file_path) as pdf:
            self.page_nums = pdf.page_count
            log.info(f"{self.file_name_without_suffix}：共{self.page_nums}页")
            text = ""
            page_number = 0
            for page in pdf:
                page_number += 1
                page_text = ""
                if page_number < self.rule.start_page:
                    continue
                log.info(f"正在处理第{page_number}页")
                # 文本提取
                page_text = page.get_textpage().extractText()
                text += self.add_fake_page_number(page_text, page_number)

            if self.debug:
                with open(
                    os.path.join(self.out_path, f"{self.file_name_without_suffix}.txt"),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(text)
            self.text = text
            return text

    def add_fake_page_number(self, text: str, page_number: int) -> str:
        """
        给标题添加页码标记
        """
        for pattern in self.rule.get_match_titles():
            titles = re.findall(pattern, text, re.M)
            # print(titles)
            for title in titles:
                text = text.replace(title, f"{title}\n{get_fake_page_number(page_number)}", 1)

        return text

    def get_pdf_page_nums(self):
        """
        获取pdf页数
        :return: 页数
        """
        return self.page_nums

    def generate_image_url(self, image_id):
        return f"{FAKE_URL}/{image_id}.png"

    def generate_image_html(self, image_url):
        if self.rule.get_image_style():
            return f'<div style="{self.rule.get_image_style()}"><img src="{image_url}"/></div>'
        else:
            return f'<div style="text-align: center"><img src="{image_url}"/></div>'

    def generate_name_html(self, name):
        if self.rule.get_image_name_style():
            return f'<div style="{self.rule.get_image_name_style()}">{name}</div>'
        else:
            return f'<div style="width: 100%; text-align: center">{name}</div>'

    def get_random_str_num_of_n(self, n):
        res = ""
        for i in range(n):
            res += str(random.randint(0, 9))
        return res

    def save_img_file(self, img, name):
        img.save(
            os.path.join(
                self.extract_image_dir,
                self.get_valid_file_str(name),
            ),
            format="PNG",
        )

    def get_valid_file_str(self, filename):
        if not filename:
            return

        for key, value in self.WINDOWS_RESERVED_SYMBOLS.items():
            filename = filename.replace(key, value)

        return filename
