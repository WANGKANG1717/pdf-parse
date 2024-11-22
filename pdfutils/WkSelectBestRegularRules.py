# -*- coding: utf-8 -*-
# @Date     : 2024-11-22 16:49:02
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkSelectBestRegularRules.py
# @Brief    : 最优正则选择算法
# Copyright 2024 WANGKANG, All Rights Reserved.

import pymupdf
from pdfutils.WkRegularRules import RegularRules
from pdfutils.WkFormatText import FormatText
from pdfutils.WkBaseClass import BaseClass
import re
from pdfutils.WkLog_new import log
import os


class SelectBestRegularRules(BaseClass):
    MinTextNumPerPage = 10  # 最小的文本页数 用来判断pdf类型

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.page_nums = 0
        self.pdf_type = None
        self.format_text = None
        self.source_text = None
        self.kwargs = kwargs

        if not self.rules:
            log.error("No rules provided")
            raise ValueError("No rules provided")

    def pdf_to_text_normal(self, file_path) -> str:
        doc = pymupdf.open(file_path)
        self.page_nums = doc.page_count
        log.info(f"pdf page nums: {self.page_nums}")

        text = ""
        for page in doc:
            text += page.get_text()
        return text

    def pdf_to_text_by_ocr(self, file_path) -> str:
        from pdfutils.WkPdfToTextByOcr import PdfToTextByOcr

        text = PdfToTextByOcr(file_path=file_path, debug=self.debug, need_rule=False).run()
        return text

    def get_source_text(self):
        log.info("自动识别pdf类型中。。。。")
        text = self.pdf_to_text_normal(self.file_path)
        if text.strip().replace(" ", "") == "" or len(text.strip().replace(" ", "")) < self.MinTextNumPerPage * self.page_nums:
            log.info("自动识别pdf类型为ocr")
            self.pdf_type = "ocr"
            text = self.pdf_to_text_by_ocr(self.file_path)
        else:
            log.info("自动识别pdf类型为normal")
            self.pdf_type = "normal"
        return text

    def get_format_text(self, text: str, rule: RegularRules):
        return FormatText(text=text, rule=rule, **self.kwargs).run()

    def get_match_title_res(self, text: str, rule: RegularRules):
        nums = []
        titles_list = []
        MATCH_TITLES = rule.get_match_titles()
        for match_title in MATCH_TITLES:
            titles = re.findall(match_title, text, re.M)
            titles_list.append(titles)
            num = len(titles)
            nums.append(num)
        return nums, titles_list

    def get_match_image_names(self, text: str, rule: RegularRules):
        names = []
        MATCH_IMAGE_NAMES = rule.get_match_image_names()
        for match_image_name in MATCH_IMAGE_NAMES:
            names.extend(re.findall(match_image_name, text, re.M))
        return len(names), names

    def get_match_table_names(self, text: str, rule: RegularRules):
        names = []
        MATCH_TABLE_NAMES = rule.get_match_table_names()
        for match_table_name in MATCH_TABLE_NAMES:
            names.extend(re.findall(match_table_name, text, re.M))
        return len(names), names

    def remove_right_zeros(self, arr):
        """
        用来移除右边的0
        """
        right = len(arr) - 1
        while right >= 0 and arr[right] == 0:
            right -= 1
        return arr[: right + 1]

    def remove_both_sides_zeros(self, arr):
        """
        用来移除两边的0
        """
        right = len(arr) - 1
        while right >= 0 and arr[right] == 0:
            right -= 1
        left = 0
        while left < len(arr) and arr[left] == 0:
            left += 1
        return arr[left : right + 1]

    def run(self) -> list[RegularRules, dict]:
        self.source_text = self.get_source_text()

        match_res_list: list[dict] = []
        for idx, rule in enumerate(self.rules):
            log.debug(rule.get_rule_name())
            if self.debug:
                with open(
                    os.path.join(self.out_path, f"{self.file_name_without_suffix}_source_text.txt"),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(self.source_text)
            text_format = self.get_format_text(self.source_text, rule)

            if self.debug:
                with open(
                    os.path.join(
                        self.out_path,
                        f"{self.file_name_without_suffix}_format_{rule.get_rule_name()}.txt",
                    ),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(text_format)

            res_match_titles_num, res_titles_list = self.get_match_title_res(text_format, rule)
            res_match_titles_num = self.remove_right_zeros(res_match_titles_num)
            res_level = len(self.remove_both_sides_zeros(res_match_titles_num))
            res_match_image_names, res_image_names = self.get_match_image_names(text_format, rule)
            res_match_table_names, res_table_names = self.get_match_table_names(text_format, rule)

            match_res_list.append(
                {
                    "rule_idx": idx,
                    "rule_name": rule.get_rule_name(),
                    "res_level": res_level,
                    "match_titles": res_match_titles_num,
                    "match_image_names": res_match_image_names,
                    "match_table_names": res_match_table_names,
                    "text_format": text_format,
                    "res_titles_list": res_titles_list,
                    "res_image_names": res_image_names,
                    "res_table_names": res_table_names,
                    "pdf_type": self.pdf_type,
                }
            )

        for match_res in match_res_list:
            log.info(
                f"""
    Rule: {match_res.get('rule_name')} 
    Level: {match_res.get('res_level')} 
    Match titles: {match_res.get('match_titles')} 
    Match image names: {match_res.get('match_image_names')} 
    Match table names: {match_res.get('match_table_names')}"""
            )

        best_rule = max(
            match_res_list,
            key=lambda x: [
                x["res_level"],
                x["match_titles"],
                x["match_image_names"],
                x["match_table_names"],
            ],
        )
        log.info(f"Best rule: {best_rule.get('rule_name')}")

        return self.rules[best_rule.get("rule_idx")], best_rule
