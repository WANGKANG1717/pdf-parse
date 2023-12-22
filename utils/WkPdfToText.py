# -*- coding: utf-8 -*-
# @Date     : 2023-12-14 19:26:24
# @Author   : WangKang
# @Email    : 1686617586@qq.com
# @Filepath : PdfToText.py
# @Brief    : pdf转txt
# Copyright 2023 WANGKANG, All Rights Reserved.

import os
import sys
import pdfplumber
from pdfplumber.page import Page
import tqdm
import random


class PdfToText:
    MATCH_IMAGE_NAME = r"(图\d+[\d.-]*[ ]*.+)"
    MATCH_TABLE_NAME = r"(表\d+[\d.-]*[ ]*.+)"
    INVALID_IMG_GAP = 10

    def __init__(
        self,
        file_path,
        out_text_path,
        table_debugger_dir=None,
        image_debugger_dir=None,
    ):
        """
        pdf转txt类
        :param file_path:需要提取的pdf根目录
        :param out_text_path:输出txt目录
        :param table_debugger_path:表格debugger目录
        :param image_debugger_path:图片debugger目录
        """
        self.file_path: str = file_path
        self.out_text_path: str = out_text_path
        self.table_debugger_dir: str = table_debugger_dir
        self.image_debugger_dir: str = image_debugger_dir

        if not os.path.exists(self.file_path) or not os.path.isfile(self.file_path):
            raise Exception("文件不存在！")
        if not self.file_path.endswith(".pdf"):
            raise Exception("文件格式有误！")

        self.file_name = os.path.basename(self.file_path)
        self.file_name_without_ext = self.file_name.removesuffix(".pdf")

        self.verify_or_make_dir(out_text_path)
        self.verify_or_make_dir(table_debugger_dir)
        self.verify_or_make_dir(image_debugger_dir)

    def run(self):
        with pdfplumber.open(self.file_path) as pdf:
            text = ""
            for page in pdf.pages:
                self.extract_tables(page)
                self.extract_images(page)

                # img.draw_rects(page.extract_words())
                # img.draw_rects(page.extract_text_lines())
                text += page.extract_text() + "\n"
            with open(self.out_text_path, "w", encoding="utf-8") as f:
                f.write(text)

    def extract_tables(self, page: Page):
        if not self.table_debugger_dir:
            return
        img = page.to_image()
        tables = page.find_tables()
        if tables:
            table_rects = []
            for table in tables:
                table_rects.append(
                    {
                        "x0": table.bbox[0],
                        "x1": table.bbox[2],
                        "top": table.bbox[1],
                        "bottom": table.bbox[3],
                    }
                )
                # print(table.bbox)
                img.draw_rects(table_rects)
            img.save(
                os.path.join(
                    self.table_debugger_dir,
                    f"{self.file_name_without_ext}_extract_tables_{page.page_number}.png",
                ),
                format="PNG",
            )

    def extract_images(self, page: Page):
        """
        这个算法还是有点难度的，需要对page进行精细化调控
        说明这里是将一张图片图片截取成多张图片了，这里有两种解决这个问题的算法：
        1. 分别获取每张图片的名字
        2. 精细化调正切割图片的算法，多张子图片合成完整的一张
        3. 这里采用的方法是，如果发现一张图片被识别为多张图片，则程序会采用一定的拼接策略将多张疑似为一张的图片进行拼接
        然后再进行下面的步骤
        """
        if not self.image_debugger_dir:
            return
        img = page.to_image()
        images = page.images
        if images:
            # img.draw_rects(images)

            # 这里是特殊情况进行单独判断
            images = self.merge_images(page)
            img.draw_rects(images)

            image_names = self.get_img_names(page, len(images))
            for image, name in zip(images, image_names):
                # print(image)
                crop_page = page.crop(
                    (
                        image["x0"],
                        image["top"],
                        image["x1"],
                        image["bottom"],
                    )
                )
                crop_page.to_image().save(
                    os.path.join(
                        self.image_debugger_dir,
                        f"{self.file_name_without_ext}_extract_images_{page.page_number}_{name}.png",
                    ),
                    format="PNG",
                )

            img.save(
                os.path.join(
                    self.image_debugger_dir,
                    f"{self.file_name_without_ext}_extract_images_{page.page_number}.png",
                ),
                format="PNG",
            )

    def get_image_names_num(self, page: Page):
        return len(page.search(self.MATCH_IMAGE_NAME))

    def get_img_names(self, page: Page, target_name_num: int):
        """
        获得图片的名字
        :param page: 页
        :param target_name_num: 预期获得的图片名数量
        """
        raw_images = page.search(self.MATCH_IMAGE_NAME)
        img_names = []

        for raw_image in raw_images:
            img_names.append(raw_image["text"])

        for _ in range(len(raw_images), target_name_num):
            img_names.append(f"unknow_image_name_{self.get_random_str_num_of_n(5)}")
        return img_names

    def merge_images(self, page: Page, max_gap=100):
        """
        :param max_gap: 归为一张图片最大的距离差
        算法设计思想：
        1. 获得图片名称、图片的坐标
        2. 由于图片和图片名称是从左向右，从上到下解析，并且，一般来说图片名称上方的一排都是归属于一张图片
            所以可以从图片名称的坐标入手，合并图片坐标
        """
        images = page.images
        raw_images_names = page.search(self.MATCH_IMAGE_NAME)
        # print(raw_images_names)
        res_images_rect = []
        for image in images:
            if (
                abs(image["top"] - image["bottom"]) <= self.INVALID_IMG_GAP
                or abs(image["x0"] - image["x1"]) <= self.INVALID_IMG_GAP
            ):
                images.remove(image)
                continue
            print([image["x0"], image["top"], image["x1"], image["bottom"]])
        for name in raw_images_names:
            print([name["text"], name["x0"], name["top"], name["x1"], name["bottom"]])
            name_top = name["top"]
            tmp_images = []
            for image in images:
                if (name_top - max_gap) <= image["bottom"] <= name_top:
                    tmp_images.append(image)

            if tmp_images:
                for image in tmp_images:
                    images.remove(image)
                # print(len(images), "*" * 10)
                res_images_rect.append(self.merge_images_coordinate(tmp_images))

        for image in images:
            res_images_rect.append(self.merge_images_coordinate([image]))

        print(res_images_rect)
        print("-" * 50)
        # sys.exit(0)
        return res_images_rect

    def merge_images_coordinate(self, images: list):
        res_rect = {
            "x0": images[0]["x0"],
            "x1": images[0]["x1"],
            "top": images[0]["top"],
            "bottom": images[0]["bottom"],
        }
        for image in images:
            res_rect["x0"] = min(res_rect["x0"], image["x0"])
            res_rect["x1"] = max(res_rect["x1"], image["x1"])
            res_rect["top"] = min(res_rect["top"], image["top"])
            res_rect["bottom"] = max(res_rect["bottom"], image["bottom"])

        return res_rect

    def get_random_str_num_of_n(self, n):
        res = ""
        for i in range(n):
            res += str(random.randint(0, 9))
        return res

    def verify_or_make_dir(self, path: str):
        if not path:
            return
        dirname = os.path.dirname(path)
        if not os.path.exists(dirname):
            os.makedirs(dirname)
