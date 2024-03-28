# -*- coding: utf-8 -*-
# @Date     : 2023-12-14 19:26:24
# @Author   : WANGKANG
# @Email    : 1686617586@qq.com
# @Filepath : PdfToText.py
# @Brief    : pdf转txt
# Copyright 2023 WANGKANG, All Rights Reserved.

import os
import sys
import traceback
import pdfplumber
from pdfplumber.page import Page
import random
import re
import uuid

from pdfutils.WkLog_new import log
from pdfutils.WkConfig_new import REGULAR_RULES, HOST, PORT, PATH


class PdfToText:
    MATCH_IMAGE_NAME = ""  # 使用REGULAR_RULES中的正则表达式匹配图片名称
    MATCH_TABLE_NAME = r"(表\d+[\d.-]*[ ]*[\u4e00-\u9fffa-zA-Z0-9()（）]+)"
    INVALID_IMG_GAP = 100  # 有效图片的最小高度差
    MAX_GAP = 100  # 图片和名字最大的距离差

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

    def __init__(
        self,
        file_path,
        start_page=0,
        extract_table_dir=None,
        extract_image_dir=None,
        debug=False,
    ):
        """
        pdf转txt类
        :param file_path:需要提取的pdf根目录
        :param start_page:开始页码
        :param table_debugger_path:表格debugger目录
        :param image_debugger_path:图片debugger目录
        :param debug:是否开启debug模式
        """
        self.file_path: str = file_path
        self.start_page: int = start_page
        self.extract_table_dir: str = extract_table_dir
        self.extract_image_dir: str = extract_image_dir
        self.debug = debug
        self.page_nums = 0  # 总页数

        if not os.path.exists(self.file_path) or not os.path.isfile(self.file_path):
            raise Exception("文件不存在！")
        if not self.file_path.endswith(".pdf"):
            raise Exception("文件格式有误！")

        self.file_name = os.path.basename(self.file_path)
        self.file_name_without_ext = self.file_name.removesuffix(".pdf")

        self.verify_or_make_dir(extract_table_dir)
        self.verify_or_make_dir(extract_image_dir)

    def run(self, out_text_path: str = None):
        """
        运行pdf转txt
        :param out_text_path: 输出txt路径 如果不指定则默认不输出到txt文件
        :return: txt内容
        """
        with pdfplumber.open(self.file_path) as pdf:
            self.page_nums = len(pdf.pages)
            if self.debug:
                log.info(f"{self.file_name_without_ext}：共{self.page_nums}页")
            text = ""
            for page in pdf.pages:
                if page.page_number < self.start_page:
                    continue
                if self.debug:
                    log.info(f"正在处理第{page.page_number}页")
                # 文本提取
                current_page_text = page.extract_text()
                # 表格提取
                self.extract_tables(page)
                # 图片提取
                urls = self.extract_images(page, current_page_text)

                text += current_page_text + "\n"
                for url in urls:
                    text += self.generate_image_html(url) + "\n"

            if out_text_path:
                self.verify_or_make_dir(out_text_path)
                with open(out_text_path, "w", encoding="utf-8") as f:
                    f.write(text)

            return text

    def get_pdf_page_nums(self):
        """
        获取pdf页数
        :return: 页数
        """
        return self.page_nums

    def extract_tables(self, page: Page):
        try:
            if not self.extract_table_dir:
                return

            tables = page.find_tables()
            if tables:
                img = page.to_image()

                table_bboxs = self.filter_valid_tables(tables, page.bbox)

                table_rects = []
                for table_bbox in table_bboxs:
                    table_rects.append(
                        {
                            "x0": table_bbox[0],
                            "x1": table_bbox[2],
                            "top": table_bbox[1],
                            "bottom": table_bbox[3],
                        }
                    )
                    img.draw_rects(table_rects)
                if table_rects:
                    img.save(
                        os.path.join(
                            self.extract_table_dir,
                            f"{self.file_name_without_ext}_extract_tables_{page.page_number}.png",
                        ),
                        format="PNG",
                    )
        except:
            print(traceback.format_exc())

    def filter_valid_tables(self, tables, page_box):
        res_tables = []
        for table in tables:
            table_bbox = [table.bbox[0], table.bbox[1], table.bbox[2], table.bbox[3]]
            table_bbox[0] = table_bbox[0] if table_bbox[0] >= page_box[0] else page_box[0]
            table_bbox[1] = table_bbox[1] if table_bbox[1] >= page_box[1] else page_box[1]
            table_bbox[2] = table_bbox[2] if table_bbox[2] <= page_box[2] else page_box[2]
            table_bbox[3] = table_bbox[3] if table_bbox[3] <= page_box[3] else page_box[3]
            if (
                abs(table_bbox[1] - table_bbox[3]) <= self.INVALID_IMG_GAP  # 表格高度过小
                or abs(table_bbox[0] - table_bbox[2]) <= self.INVALID_IMG_GAP  # 表格宽度过小
                or (
                    table_bbox[2] <= table_bbox[0] or table_bbox[3] <= table_bbox[1]
                )  # 表格左右或上下越界
            ):
                continue
            if (
                table_bbox[0] <= page_box[0] + self.INVALID_IMG_GAP
                and table_bbox[1] <= page_box[1] + self.INVALID_IMG_GAP
                and table_bbox[2] >= page_box[2] - self.INVALID_IMG_GAP
                and table_bbox[3] >= page_box[3] - self.INVALID_IMG_GAP
            ):
                continue
            res_tables.append(table_bbox)
        return res_tables

    def extract_images(self, page: Page, current_page_text: str):
        """
        解决将一张图片图片截取成多张图片问题的解决办法：
        1. 分别获取每张图片的名字
        2. 精细化调正切割图片的算法，多张子图片合成完整的一张
        这里采用的方法是，如果发现一张图片被识别为多张图片，则程序会采用一定的拼接策略将多张疑似为一张的图片进行拼接，然后再进行下面的步骤
        """
        try:
            if not self.extract_image_dir:
                return []
            if not page.images:
                return []

            img = page.to_image()

            # 可能存在将一张图片识别为多张图片的情况，需要收送合并
            images, image_names = self.merge_images(page)

            if not images:
                return []

            if self.debug:
                img.draw_rects(images)
                self.save_img_file(
                    img,
                    f"{self.file_name_without_ext}_extract_images_{page.page_number}.png",
                )

            image_ids = []
            for image in images:
                crop_page = page.crop((image["x0"], image["top"], image["x1"], image["bottom"]))
                image_id = str(uuid.uuid1()).replace("-", "")
                image_ids.append(image_id)
                self.save_img_file(
                    crop_page.to_image(),
                    # f"{self.file_name_without_ext}_extract_images_{page.page_number}_{image_id}.png",
                    f"{image_id}.png",
                )

            if self.debug:
                log.info(f"image_ids: {image_ids}")

            image_urls = []
            for image_id in image_ids:
                image_urls.append(self.generate_image_url(image_id))
            if self.debug:
                log.info(f"image_urls: {image_urls}")

            return image_urls
            # result = zip(image_names, images)
            # for name, image in result:
            #     # print(image)
            #     crop_page = page.crop((image["x0"], image["top"], image["x1"], image["bottom"]))
            #     self.save_img_file(
            #         crop_page.to_image(),
            #         f"{self.file_name_without_ext}_extract_images_{page.page_number}_{name}.png",
            #     )
            # return result
        except:
            print(traceback.format_exc())
            return []

    def generate_image_url(self, image_id):
        return f"{HOST}:{PORT}{PATH}/{image_id}.png"

    def generate_image_html(self, image_url):
        return f'<p><img src="{image_url}" style="max-width:100%;"><br></p>'

    # todo 算法和名字一一对应算法需要继续完善
    def merge_images(self, page: Page):
        """
        :param page: 需要提取的page对象
        :param current_page_text: 当前页的文本内容
        :return: 名称-图片 列表

        算法设计思想：
        1. 获得图片名称、图片的坐标信息
        2. 由于图片和图片名称是从左向右，从上到下解析，并且，一般来说图片名称上方的一排都是归属于一张图片
           所以可以从图片名称的坐标入手，合并图片坐标
        """
        images = page.images
        page_box = page.bbox
        images = self.filter_valid_images(images, page_box)

        return images, []
        if not images:
            return [], []

        raw_images_names, best_rule = self.get_image_names_from_page(page)
        name_image_dict = {}

        for name in raw_images_names:
            img = page.to_image()
            print(page.bbox)
            img.draw_rects([(name["x0"], name["top"], name["x1"], name["bottom"])])
            for image in images:
                img.draw_rects([(image["x0"], image["top"], image["x1"], image["bottom"])])
            self.save_img_file(img, "22222222222.png")

            image_name_pos = best_rule.get_image_name_pos()
            if image_name_pos == "top":
                name_image_dict = self.link_name_and_image_top()
            elif image_name_pos == "bottom":
                name_image_dict = self.link_name_and_image_bottom(name, images)
            else:
                name_image_dict = self.link_name_and_image_auto()
        print(name_image_dict)
        # for image in images:
        #     res_image_list.append(self.merge_images_coordinate([image]))
        #     res_image_name_list.append(f"unknow_image_name_{self.get_random_str_num_of_n(5)}")

        # if self.debug:
        #     log.info(f"{res_image_list}")
        #     log.info(f"{res_image_name_list}")
        # # sys.exit(0)
        # return res_image_list, res_image_name_list

    def link_name_and_image_top(self, name: dict, images: list):
        """
        名字在图片上方
        """
        name_pos_top = name["top"]
        name_pos_bottom = name["bottom"]
        tmp_images = []
        for image in images:
            if name_pos_top <= image["top"] <= name_pos_bottom + self.MAX_GAP:
                tmp_images.append(image)

        return self.link_name_and_image_res(name, images, tmp_images)

    def link_name_and_image_bottom(self, name: dict, images: list):
        """
        名字在图片下方
        """
        name_pos_bottom = name["bottom"]
        name_pos_top = name["top"]
        tmp_images = []
        for image in images:
            if name_pos_top - self.MAX_GAP <= image["bottom"] <= name_pos_bottom:
                tmp_images.append(image)

        return self.link_name_and_image_res(name, images, tmp_images)

    def link_name_and_image_auto(self, name: dict, images: list):
        """
        自动推测名字位置
        """
        res_top = self.link_name_and_image_top(name, images)
        res_bottom = self.link_name_and_image_bottom(name, images)
        if res_bottom:  # 优先返回bottom
            return res_top
        elif res_top:
            return res_bottom
        else:
            return {}

    def link_name_and_image_res(self, name: dict, images: list, tmp_images: list):
        if not tmp_images:
            return {}
        for image in tmp_images:
            images.remove(image)
        image_after_merge = self.merge_images_coordinate(tmp_images)
        return {name["text"]: image_after_merge}

    def get_image_names_from_page(self, page: Page):
        """
        获得图片名称
        :param page: 需要提取的page对象
        :return: 图片名称列表
        """
        if not page:
            return []

        best_rule = None  # 最佳匹配对象
        best_match_rule = None  # 最佳匹配规则
        best_num = 0
        image_names = []
        for rule in REGULAR_RULES:
            match_rules_for_image = rule.get_match_image_names()
            for match_rule in match_rules_for_image:
                names = page.search(match_rule)
                if len(names) > best_num:
                    best_rule = rule
                    best_match_rule = match_rule
                    best_num = len(names)
                    image_names = self.get_important_attr(names)

        if not image_names:
            if self.debug:
                log.info(f"未找到图片名称")
            return []

        if self.debug:
            log.info(
                f"best_rule_name: {best_rule.get_rule_name()}, best_rule_pattern: {best_match_rule}, best_num: {best_num}, image_names: {image_names}"
            )
        return image_names, best_rule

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

        best_rule = None
        best_num = 0
        image_names = []
        for rule in REGULAR_RULES:
            match_rules_for_image = rule.get_match_image_names()
            for match_rule in match_rules_for_image:
                names = re.findall(match_rule, current_page_text, re.M)
                if len(names) > best_num:
                    best_rule = rule
                    best_num = len(names)
                    image_names = names

        if not image_names:
            if self.debug:
                log.info(f"未找到图片名称")
            return []

        if self.debug:
            log.info(
                f"best_rule_name: {best_rule.get_rule_name()}, best_rule_pattern: {best_rule.get_match_image_names()}, best_num: {best_num}, image_names: {image_names}"
            )

        return image_names

    def filter_valid_images(self, images, page_box):
        res_images = []
        for image in images:
            image["x0"] = image["x0"] if image["x0"] >= page_box[0] else page_box[0]
            image["top"] = image["top"] if image["top"] >= page_box[1] else page_box[1]
            image["x1"] = image["x1"] if image["x1"] <= page_box[2] else page_box[2]
            image["bottom"] = image["bottom"] if image["bottom"] <= page_box[3] else page_box[3]
            if (
                abs(image["top"] - image["bottom"]) <= self.INVALID_IMG_GAP  # 图片高度过小
                or abs(image["x0"] - image["x1"]) <= self.INVALID_IMG_GAP  # 图片宽度过小
                or (
                    image["x1"] <= image["x0"] or image["bottom"] <= image["top"]
                )  # 图片左右或上下越界
            ):
                continue
            res_images.append(image)
        return res_images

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

    def save_img_file(self, img, img_name):
        img.save(
            os.path.join(
                self.extract_image_dir,
                self.get_valid_file_str(img_name),
            ),
            format="PNG",
        )

    def get_valid_file_str(self, filename):
        if not filename:
            return

        for key, value in self.WINDOWS_RESERVED_SYMBOLS.items():
            filename = filename.replace(key, value)

        return filename
