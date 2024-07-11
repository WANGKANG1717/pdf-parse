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
from pdfutils.WkBaseClass import BaseClass


# todo: 使用大模型进行文本格式化
class FormatText(BaseClass):
    def __init__(self, **kwargs):
        """
        参数请查阅BaseClass
        """
        super().__init__(**kwargs)

    def run(self) -> str:
        """
        :return: 格式化后的文本
        """
        if not self.text:
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    self.text = f.read()
            except Exception as e:
                log.error(f"读取文件失败: {e}")
                raise Exception(f"读取文件失败: {e}")
        text = self.fix_title(self.text)
        text = self.remove_blank(text)
        text = self.remove_redundancy(text)
        text = self.remove_blank(text)
        text = self.fix_html(text)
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
            log.debug(f"match_redundancy: {match_redundancy}")
            text = re.sub(match_redundancy, "", text, flags=re.M)
        return text

    def fix_title(self, text):
        """
        修正多级标题 # todo
        """
        MATCH_FIX_TITLES = self.rule.get_match_fix_titles()
        for rule in MATCH_FIX_TITLES:
            text = re.sub(rule["before"], rule["after"], text, flags=re.M)
        # if self.debug:
        #     with open(
        #         os.path.join(
        #             self.out_path,
        #             f"{self.file_name}_fix_title_by_rule_{self.rule.get_rule_name()}.txt",
        #         ),
        #         "w",
        #         encoding="utf-8",
        #     ) as f:
        #         f.write(text)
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

    def fix_html(self, text):
        """
        将多行html转为一行
        """
        text = re.sub(
            r"(<div[\w\W]*?</[div\s]{3}>)",
            lambda m: re.sub(r"\n+", "", m.group(0)),
            text,
            re.DOTALL,
        )
        text = text.replace("<div", "<div ").replace("<img", "<img ")
        # if self.debug:
        #     with open(
        #         os.path.join(
        #             self.out_path,
        #             f"{self.file_name}_fix_html_by_rule_{self.rule.get_rule_name()}.txt",
        #         ),
        #         "w",
        #         encoding="utf-8",
        #     ) as f:
        #         f.write(text)
        return text
