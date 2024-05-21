# -*- coding: utf-8 -*-
# @Date     : 2024-03-09 08:29:47
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkFormatText.py
# @Brief    : 用于格式化文本，清楚文本中的无用信息
# Copyright 2024 WANGKANG, All Rights Reserved.
import os
import re
from pdfutils.WkLog_new import log
from pdfutils.WkRegularRules import RegularRules


# todo: 使用大模型进行文本格式化
class FormatText:
    def __init__(self, rule: RegularRules, debug=False, debug_path="./tmp"):
        self.rule = rule
        self.debug = debug
        self.debug_path = debug_path

        if not os.path.exists(self.debug_path):
            os.makedirs(self.debug_path)

    def run(self, path: str = None, text: str = None):
        """
        :param path: 文本文件路径
        :param text: 文本内容, 若提供文本内容，则不读取文件
        :return: 格式化后的文本
        """
        if not path and not text:
            raise ValueError("path or text must be provided")
        if path and not os.path.exists(path):
            raise ValueError("path not exists")
        # 格式化文本，清除无用信息
        if path:
            with open(path, "r") as f:
                text = f.read()
        text = self.fix_title(text)
        text = self.remove_blank(text)
        text = self.remove_redundancy(text)
        text = self.remove_blank(text)
        # text = self.restore_paragraph(text)
        return text

    def remove_blank(self, text):
        """
        :param text: 文本内容
        :return: 清除空行、多余空格、乱码字符后的文本
        """
        text = re.sub("[ ]+", " ", text, flags=re.M)  # 去除多余空格
        text = re.sub("\x0c", "", text, flags=re.M)  # 去除乱码字符
        text = re.sub("\n[\n ]*", "\n", text, flags=re.M)  # 去除多余换行符
        text = re.sub(r"^\s+", "", text, flags=re.M)  # 去除开头空行
        text = re.sub(r"\s+$", "", text, flags=re.M)  # 去除结尾空行
        return text

    def remove_redundancy(self, text):
        """
        param text: 文本内容
        return: 清除冗余信息后的文本
        """
        # 去除冗余信息
        MATCH_REDUNDANCY = self.rule.get_match_redundancy()
        for match_redundancy in MATCH_REDUNDANCY:
            if self.debug:
                log.info(f"match_redundancy: {match_redundancy}")
                tmp = re.findall(match_redundancy, text, re.M)
                if tmp:
                    log.info(f"{tmp}")
            text = re.sub(match_redundancy, "", text, flags=re.M)
        return text

    def fix_title(self, text):
        """
        修正多级标题 # todo
        """
        MATCH_FIX_TITLES = self.rule.get_match_fix_titles()
        for rule in MATCH_FIX_TITLES:
            text = re.sub(rule["before"], rule["after"], text, flags=re.M)
        if self.debug:
            with open(
                os.path.join(self.debug_path, f"{self.rule.get_rule_name()}_fix_title.txt"), "w"
            ) as f:
                f.write(text)
        return text

    def save_text(self, text, path):
        """
        :param text: 文本内容
        :param path: 保存路径
        """
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.write(text)
