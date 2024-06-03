# -*- coding: utf-8 -*-
# @Date     : 2023-12-14 19:26:24
# @Author   : WANGKANG
# @Email    : 1686617586@qq.com
# @Filepath : PdfToText.py
# @Brief    : pdf转txt
# Copyright 2023 WANGKANG, All Rights Reserved.

import os
import traceback
import pdfplumber
from pdfplumber.page import Page, Table
import random
import re
import uuid

from pdfutils.WkLog_new import log
from pdfutils.WkConfig import FAKE_URL
from pdfutils.WkConfig import get_fake_page_number
from pdfutils.WkBaseClass import BaseClass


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
        with pdfplumber.open(self.file_path) as pdf:
            self.page_nums = len(pdf.pages)
            log.info(f"{self.file_name_without_suffix}：共{self.page_nums}页")
            text = ""
            for page in pdf.pages:
                page_text = ""
                if page.page_number < self.rule.start_page:
                    continue
                log.info(f"正在处理第{page.page_number}页")
                # 文本提取
                current_page_text = page.extract_text()
                ######## 表格提取 ########
                name_url_dict = self.extract_images(
                    page, type="table", name_rule=self.rule.get_match_table_names()
                )
                page_text = self.insert_image_into_text(name_url_dict, current_page_text) + "\n"
                ######## 图片提取 #########
                name_url_dict = self.extract_images(
                    page, type="image", name_rule=self.rule.get_match_image_names()
                )

                page_text = self.insert_image_into_text(name_url_dict, current_page_text) + "\n"
                text += self.add_fake_page_number(page_text, page.page_number)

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

    def insert_image_into_text(self, name_url_dict: dict, text: str) -> str:
        """
        将图片插入到文本中
        :param name_url_dict: 图片名称-图片url 字典
        :param text: 当前页的文本内容
        :return: 插入图片后的文本内容
        """
        for name, image_id in name_url_dict.items():
            html_name = self.generate_name_html(name)
            html_img = self.generate_image_html(self.generate_image_url(image_id))
            html = html_img + "\n" + html_name + "\n"

            if text.find(name) == -1:
                text += "\n" + html + "\n"
            else:
                text = text.replace(name, html, 1)

        return text

    def get_pdf_page_nums(self):
        """
        获取pdf页数
        :return: 页数
        """
        return self.page_nums

    def filter_valid_tables(self, page: Page):
        res_tables = []
        page_box = page.bbox
        if self.debug:
            img = page.to_image()
        tables = page.find_tables()
        for table_ in tables:
            table = {}
            table["x0"] = table_.bbox[0] if table_.bbox[0] >= page_box[0] else page_box[0]
            table["top"] = table_.bbox[1] if table_.bbox[1] >= page_box[1] else page_box[1]
            table["x1"] = table_.bbox[2] if table_.bbox[2] <= page_box[2] else page_box[2]
            table["bottom"] = table_.bbox[3] if table_.bbox[3] <= page_box[3] else page_box[3]
            if (
                abs(table["top"] - table["bottom"]) <= self.INVALID_IMG_HEIGHT_GAP  # 图片高度过小
                or abs(table["x0"] - table["x1"]) <= self.INVALID_IMG_WIDTH_GAP  # 图片宽度过小
                or (
                    table["x1"] <= table["x0"] or table["bottom"] <= table["top"]
                )  # 图片左右或上下越界
            ):
                if self.debug:
                    img.draw_rects([(table["x0"], table["top"], table["x1"], table["bottom"])])
                    log.debug(f"filter_invalid_tables: {table}")
                continue
            res_tables.append(table)
        if self.debug:
            self.save_img_file(
                img,
                f"{self.file_name_without_suffix}_filter_invalid_tables_{page.page_number}.png",
            )
        return res_tables

    def extract_images(self, page: Page, type: str, name_rule: list) -> dict[str, str]:
        """
        解决将一张图片图片截取成多张图片问题的解决办法：
        1. 分别获取每张图片的名字
        2. 精细化调正切割图片的算法，多张子图片合成完整的一张
        这里采用的方法是，如果发现一张图片被识别为多张图片，则程序会采用一定的拼接策略将多张疑似为一张的图片进行拼接，然后再进行下面的步骤
        """
        try:
            if not self.extract_image_dir:
                return {}

            if type == "table":
                if not page.find_tables():
                    return {}
            elif type == "image":
                if not page.images:
                    return {}

            # 可能存在将一张图片识别为多张图片的情况，需要收送合并
            name_image_dict = self.get_name_image_dict_from_page(page, type, name_rule)

            if not name_image_dict:
                return {}

            if self.debug:
                img = page.to_image()
                for image_bbox in name_image_dict.values():
                    # print(image_bbox)
                    img.draw_rects(
                        [
                            (
                                image_bbox["x0"],
                                image_bbox["top"],
                                image_bbox["x1"],
                                image_bbox["bottom"],
                            )
                        ]
                    )
                self.save_img_file(
                    img,
                    f"{self.file_name_without_suffix}_extract_images_{page.page_number}.png",
                )

            # 裁剪图片并保存
            name_id_dict = {}
            for name, image in name_image_dict.items():
                image_id = self.crop_save_img_file_from_page(page, image)
                name_id_dict.update({name: image_id})

            log.info(f"name_id_dict: {name_id_dict}")

            return name_id_dict

        except:
            log.error(traceback.format_exc())
            return {}

    def crop_save_img_file_from_page(self, page: Page, image: dict) -> str:
        """
        裁剪图片并保存
        """
        crop_page = page.crop((image["x0"], image["top"], image["x1"], image["bottom"]))
        image_id = str(uuid.uuid1()).replace("-", "")
        self.save_img_file(
            crop_page.to_image(),
            f"{image_id}.png",
        )
        return image_id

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

    # todo 算法和名字一一对应算法需要继续完善
    def get_name_image_dict_from_page(
        self, page: Page, type: str, name_rule: list
    ) -> dict[str, str]:
        """
        :param page: 需要提取的page对象
        :param type: 图片类型，table或image
        :param name_rule: 图片名称匹配规则
        :return: 名称-图片 列表

        算法设计思想：
        1. 获得图片名称、图片的坐标信息
        2. 由于图片和图片名称是从左向右，从上到下解析，并且，一般来说图片名称上方的一排都是归属于一张图片
           所以可以从图片名称的坐标入手，合并图片坐标
        """
        if type == "table":
            images = self.filter_valid_tables(page)
        elif type == "image":
            images = self.filter_valid_images(page)

        if self.debug:
            log.debug("images before merge:")
            for image in images:
                log.debug(f'{image["x0"]}, {image["top"]}, {image["x1"]}, {image["bottom"]}')

        images = self.merge_images(images)
        if self.debug:
            log.debug("images after merge:")
            for image in images:
                log.debug(f'{image["x0"]}, {image["top"]}, {image["x1"]}, {image["bottom"]}')

        if not images:
            return {}

        raw_image_names = self.get_image_names_from_page(page, name_rule)
        name_image_dict = {}

        if not raw_image_names:
            return {}

        if self.debug and raw_image_names:
            img = page.to_image()
            for name in raw_image_names:
                img.draw_rects([(name["x0"], name["top"], name["x1"], name["bottom"])])
            for image in images:
                img.draw_rects([(image["x0"], image["top"], image["x1"], image["bottom"])])
            self.save_img_file(
                img,
                f"{self.file_name_without_suffix}_merge_images_{page.page_number}.png",
            )

        if type == "table":
            image_name_pos = self.rule.get_table_name_pos()
        elif type == "image":
            image_name_pos = self.rule.get_image_name_pos()

        for name in raw_image_names:
            # 匹配图片名称
            tmp_name_image_dict = self.link_name_and_image(name, images, image_name_pos)

            if tmp_name_image_dict:
                name_image_dict.update(tmp_name_image_dict)

        log.debug(f"name_image_dict: {name_image_dict}")
        log.debug(f"images: {images}")

        for image in images:
            name_image_dict.update({f"unknow_image_name_{self.get_random_str_num_of_n(10)}": image})

        log.debug(f"name_image_dict -- after: {name_image_dict}")
        return name_image_dict

    def merge_images(self, images: list) -> list:
        """
        合并相邻图片
        return: 合并后的图片列表
        """
        #! 使用暴力递归算法合并图片
        if not images:
            return []
        if len(images) == 1:
            return images
        flag = [False for _ in range(len(images))]  # 标记是否已经合并
        res = []
        for i in range(0, len(images)):
            if not flag[i]:
                res_image = self.__merge_images_recursive(images, flag, i)
                if res_image:
                    res.append(res_image)
        return res

    def __merge_images_recursive(self, images: list, flag: list[bool], index=0):
        if index >= len(images):  # 递归结束条件
            return None
        if flag[index]:  # 已经合并过
            return None

        flag[index] = True  # 标记为已经合并
        new_image = self.merge_images_coordinate([images[index]])

        for i in range(index + 1, len(images)):
            if not flag[i]:
                x, y = self.get_x_or_y_distance_of_two_images(new_image, images[i])
                if (
                    x <= self.IMAGE_MERGE_WIATH_GAP  # 宽度符合合并条件
                    or y <= self.IMAGE_MERGE_HEIGHT_GAP  # 高度符合合并条件
                    or self.contain_image(new_image, images[i])  # 合并后图片包含子图片
                ):
                    flag[i] = True
                    new_image = self.merge_images_coordinate([new_image, images[i]])
        return new_image

    def contain_image(self, image1, image2):
        """
        判断image1是否包含image2
        :param image1: 图片1
        :param image2: 图片2
        :return: 包含返回True，否则返回False
        """
        if (
            image1["x0"] - self.IMAGE_CONTAIN_GAP <= image2["x0"]
            and image1["x1"] + self.IMAGE_CONTAIN_GAP >= image2["x1"]
            and image1["top"] - self.IMAGE_CONTAIN_GAP <= image2["top"]
            and image1["bottom"] + self.IMAGE_CONTAIN_GAP >= image2["bottom"]
        ):
            return True
        return False

    def get_x_or_y_distance_of_two_images(self, image1, image2):
        """
        返回两张图片距离
        :param image1: 图片1
        :param image2: 图片2
        :return: x: 左右距离，y: 上下距离
        """
        x = min(abs(image1["x1"] - image2["x0"]), abs(image1["x0"] - image2["x1"]))
        y = min(abs(image1["bottom"] - image2["top"]), abs(image1["top"] - image2["bottom"]))
        return x, y

    def link_name_and_image(self, name: dict, images: list, image_name_pos: str):
        name_pos_top = name["top"]
        name_pos_bottom = name["bottom"]
        tmp_image = None  # 由于前面已经合并过了，所以这里可以省略了
        for image in images:
            if image_name_pos == "top":
                if name_pos_top <= image["top"] <= name_pos_bottom + self.NAME_IMG_DISTANCE_GAP:
                    tmp_image = image
            elif image_name_pos == "bottom":
                if name_pos_top - self.NAME_IMG_DISTANCE_GAP <= image["bottom"] <= name_pos_bottom:
                    tmp_image = image
            elif image_name_pos == "auto":  # 自动推测名字位置
                res_top = self.link_name_and_image(name, images, "top")
                res_bottom = self.link_name_and_image(name, images, "bottom")
                if res_bottom:  # 优先返回bottom
                    return res_top
                elif res_top:
                    return res_bottom
                else:
                    return {}

        if not tmp_image:
            return {}

        images.remove(tmp_image)
        log.debug(f"{tmp_image}")
        return {name["text"]: tmp_image}

    def get_image_names_from_page(self, page: Page, name_rule: list):
        """
        获得图片名称
        :param page: 需要提取的page对象
        :return: 图片名称列表
        """
        if not page:
            return []

        image_names = []
        for match_rule in name_rule:
            names = page.search(match_rule)
            image_names.extend(self.get_important_attr(names))

        if not image_names:
            log.debug(f"未找到图片名称")
        else:
            log.debug(f"image_names: {image_names}")

        if not image_names:
            return []

        return image_names

    def get_important_attr(self, names):
        res = []
        for name in names:
            res.append(
                {
                    "text": name["text"],
                    "x0": name["x0"],
                    "top": name["top"],
                    "x1": name["x1"],
                    "bottom": name["bottom"],
                }
            )
        return res

    # {'text': '图1 机加件特征', ,
    def get_image_names_from_text(self, current_page_text: str):
        """
        获得图片名称
        :param current_page_text: 当前页的文本内容
        :return: 图片名称列表
        """
        if not current_page_text:
            return []

        image_names = []
        match_rules_for_image = self.rule.get_match_image_names()
        for match_rule in match_rules_for_image:
            names = re.findall(match_rule, current_page_text, re.M)
            image_names.extend(names)

        if not image_names:
            log.debug(f"未找到图片名称")
            return []

        return image_names

    def filter_valid_images(self, page):
        images = page.images
        page_box = page.bbox
        res_images = []
        if self.debug:
            img = page.to_image()
        for image_ in images:
            image = {}
            image["x0"] = image_["x0"] if image_["x0"] >= page_box[0] else page_box[0]
            image["top"] = image_["top"] if image_["top"] >= page_box[1] else page_box[1]
            image["x1"] = image_["x1"] if image_["x1"] <= page_box[2] else page_box[2]
            image["bottom"] = image_["bottom"] if image_["bottom"] <= page_box[3] else page_box[3]
            if (
                abs(image["top"] - image["bottom"]) <= self.INVALID_IMG_HEIGHT_GAP  # 图片高度过小
                or abs(image["x0"] - image["x1"]) <= self.INVALID_IMG_WIDTH_GAP  # 图片宽度过小
                or (
                    image["x1"] <= image["x0"] or image["bottom"] <= image["top"]
                )  # 图片左右或上下越界
            ):
                if self.debug:
                    img.draw_rects([(image["x0"], image["top"], image["x1"], image["bottom"])])
                    log.debug(f"filter_invalid_images: {image}")
                continue
            res_images.append(image)
        if self.debug:
            self.save_img_file(
                img,
                f"{self.file_name_without_suffix}_filter_invalid_images_{page.page_number}.png",
            )
        return res_images

    def merge_images_coordinate(self, images: list):
        res_rect = {
            "x0": images[0]["x0"],
            "x1": images[0]["x1"],
            "top": images[0]["top"],
            "bottom": images[0]["bottom"],
        }

        if len(images) == 1:
            return res_rect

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
