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
from pdfutils.WkFormatText import FormatText

""" 
20240705 使用pymupdf重构
"""


class PdfToText(BaseClass):
    # todo 由于page.toimage()导致的pdf尺寸不同，可能导致一些细微的差异，这里需要从长计议
    INVALID_IMG_WIDTH_GAP = 50  # 有效图片的最小宽度差
    INVALID_IMG_HEIGHT_GAP = 50  # 有效图片的最小宽度差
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
        text = ""
        pdf = pymupdf.open(self.file_path)
        self.page_nums = pdf.page_count
        log.info(f"{self.file_name_without_suffix}：共{self.page_nums}页")
        page_number = 0
        for page in pdf:
            page_number += 1
            if page_number < self.rule.start_page:
                continue
            log.info(f"正在处理第{page_number}页")
            # 文本提取
            image_list = page.get_images(full=True)
            for img in image_list:
                if not img[7].startswith("Im"):
                    continue
                print(img)
                # img_name = f"{self.file_name_without_suffix}_{page.number}_{img[7]}.jpg"
                img_name = f"{str(uuid.uuid4()).replace('-', '')}.jpg"
                try:
                    img_rect_list = page.get_image_rects(img, transform=False)
                    print(img_rect_list)
                    # xref = img[0]
                    # img_rect = page.get_image_bbox(xref)
                    # img_rect = page.get_image_bbox(img[7])
                    # 可以直接利用pymupdf直接保存图片
                    for img_rect in img_rect_list:
                        if (
                            img_rect.width < self.INVALID_IMG_WIDTH_GAP
                            or img_rect.height < self.INVALID_IMG_HEIGHT_GAP
                        ):
                            continue
                        pix = page.get_pixmap(clip=img_rect)
                        pix.save(f"{self.out_path}/images/{img_name}")
                        new_img_rect = pymupdf.Rect(
                            (
                                img_rect.x0 - 5,
                                img_rect.y0 - 5,
                                img_rect.x1 + 5,
                                img_rect.y1 + 5,
                            )
                        )
                        page.add_redact_annot(new_img_rect)
                        page.apply_redactions()
                        img_info = self.generate_image_html(img_name)

                        page.insert_textbox(img_rect, img_info, fontsize=8, color=(0, 0, 0))
                except Exception as e:
                    log.error(f"提取图片：{img_name} 失败：{e}")
                    log.error(traceback.format_exc())
                    continue
                # page.insert_textbox(
                #     img_rect,
                #     img_info,
                #     fontsize=12,
                #     encoding="utf-8",
                #     color=(0, 0, 0),
                # )
            page_text = page.get_textpage().extractText(True)
            page_text_format = FormatText(
                file_path=self.file_path,
                out_path=self.out_path,
                text=page_text,
                rule=self.rule,
                debug=self.debug,
            ).run()
            page_text_format = self.add_fake_page_number(page_text_format, page_number)
            text += page_text_format

        # 总处理
        all_text_format = FormatText(
            file_path=self.file_path,
            out_path=self.out_path,
            text=text,
            rule=self.rule,
            debug=self.debug,
        ).run()
        self.text = all_text_format

        if self.debug:
            with open(
                os.path.join(self.out_path, f"{self.file_name_without_suffix}.txt"),
                "w",
                encoding="utf-8",
            ) as f:
                f.write(self.text)
            pdf.save(f"{self.out_path}/{self.file_name_without_suffix}_after.pdf")
        pdf.close()
        return self.text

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

    def generate_image_html(self, img_name):
        img_url = f"{FAKE_URL}/{img_name}"
        if self.rule.get_image_style():
            return f'<div style="{self.rule.get_image_style()}"><img src="{img_url}"/></div>'
        else:
            return f'<div style="text-align: center"><img src="{img_url}"/></div>'
