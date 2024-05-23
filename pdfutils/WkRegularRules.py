# -*- coding: utf-8 -*-
# @Date     : 2024-03-27 13:49:31
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkRegularRules.py
# @Brief    : Regular rules for pdf parsing.
# Copyright 2024 WANGKANG, All Rights Reserved.

""" 
Regular rules for pdf parsing.
for example:
match_titles = ["regular_rule_for_title1", 
                "regular_rule_for_title2", 
                "regular_rule_for_title3", 
                "regular_rule_for_title4"]
match_redundancy = ["regular_rule_for_redundancy1", "regular_rule_for_redundancy2"]
rules = RegularRules(match_titles, match_redundancy)

对于match_titles[0]中的每一个元素，如果可以匹配到某个元素，则认为该元素为当前级数标题
"""
from pdfutils.WkLog_new import log


class RegularRules:
    # 规则名称
    rule_name = "WkRegularRules"
    # 分级匹配标题信息
    match_titles: list[str] = []
    # 冗余信息去除 包含页头、页尾等信息
    match_redundancy: list[str] = []
    # 匹配图片信息（图片名字）
    match_image_names: list[str] = []
    # 匹配表格信息（表格名字）
    match_table_names: list[str] = []
    match_fix_titles: list[str] = []  # 用于修复格式错误的标题 比如 1\n第一章这种的
    image_name_pos = "auto"  # 图片名字位置，默认在图片下方 bottom/top/auto
    table_name_pos = "auto"  # 表格名字位置，默认在表格下方 bottom/top/auto
    start_page = 1  # 开始页码
    pdf_type = "auto"
    image_style = None  # todo 暂时不打算做
    image_name_style = None  # todo

    def __init__(
        self,
        rule_name: str,
        match_titles: list[str],
        match_redundancy: list[str],
        match_image_names: list[str] = [],
        match_table_names: list[str] = [],
        match_fix_titles: list[str] = [],
        image_name_pos="auto",
        table_name_pos="auto",
        start_page=0,
        pdf_type="auto",
        image_style=None,
        image_name_style=None,
    ):
        self.rule_name = rule_name
        self.match_titles = match_titles
        self.match_redundancy = match_redundancy
        self.match_image_names = match_image_names
        self.match_table_names = match_table_names
        self.match_fix_titles = match_fix_titles
        self.image_name_pos = image_name_pos
        self.table_name_pos = table_name_pos
        self.start_page = start_page
        self.pdf_type = pdf_type
        self.image_style = image_style
        self.image_name_style = image_name_style

        if self.image_name_pos not in ["bottom", "top", "auto"]:
            log.warning(f"image_name_pos should be bottom/top/auto, but got {self.image_name_pos}")
            self.image_name_pos = "auto"

        if self.table_name_pos not in ["bottom", "top", "auto"]:
            log.warning(f"table_name_pos should be bottom/top/auto, but got {self.table_name_pos}")
            self.table_name_pos = "auto"

        if self.pdf_type not in ["auto", "normal", "ocr"]:
            log.warning(f"pdf_type should be auto/normal/table, but got {self.pdf_type}")
            self.pdf_type = "auto"

        if self.start_page < 0:
            log.warning(f"start_page should be >= 0, but got {self.start_page}")
            self.start_page = 0

    def get_rule_name(self):
        return self.rule_name

    def get_match_titles(self):
        return self.match_titles

    def get_match_redundancy(self):
        return self.match_redundancy

    def get_match_image_names(self):
        return self.match_image_names

    def get_match_table_names(self):
        return self.match_table_names

    def get_match_fix_titles(self):
        return self.match_fix_titles

    def get_start_page(self):
        return self.start_page

    def get_image_name_pos(self):
        return self.image_name_pos

    def get_table_name_pos(self):
        return self.table_name_pos

    def get_pdf_type(self):
        return self.pdf_type

    def get_image_style(self):
        return self.image_style

    def get_image_name_style(self):
        return self.image_name_style

    def __str__(self) -> str:
        return f"RegularRules(rule_name={self.rule_name})"
