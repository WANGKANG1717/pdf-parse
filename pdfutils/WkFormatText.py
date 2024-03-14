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
from pdfutils.WkConfig import REGULAR_RULES_FOR_TITLES, MATCH_REDUNDANCY, PARAGRAPH_END_FLAG


# todo: 使用大模型进行文本格式化
class FormatText:
    def __init__(self, debug=False):
        self.debug = debug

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
        text = self.remove_blank(text)
        if self.debug:
            self.save_text(text, "./tmp/tmp_remove_blank.txt")
        text = self.remove_redundancy(text)
        if self.debug:
            self.save_text(text, "./tmp/tmp_remove_redundancy.txt")
        text = self.remove_catalog(text)
        if self.debug:
            self.save_text(text, "./tmp/tmp_remove_catalog.txt")
        text = self.restore_paragraph(text)
        if self.debug:
            self.save_text(text, "./tmp/tmp_restore_paragraph.txt")
        return text

    def remove_blank(self, text):
        """
        :param text: 文本内容
        :return: 清除空行、多余空格、乱码字符后的文本
        """
        text = re.sub(" +", " ", text, flags=re.M)  # 去除多余空格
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
        for match_redundancy in MATCH_REDUNDANCY:
            if self.debug:
                tmp = re.findall(match_redundancy, text, re.M)
                if tmp:
                    log.info(f"{tmp}")
            text = re.sub(match_redundancy, "", text, flags=re.M)
        return text

    def remove_catalog(self, text):
        """
        :param text: 文本内容
        :return: 清除目录信息后的文本
        """
        if self.debug:
            tmp = re.findall(r".*\.{25}.*\r?\n", text, re.M)
            log.info(f"{str(tmp)}")

        text = re.sub(r".*\.{25}.*\r?\n", "", text, flags=re.M)  # 去除目录信息
        return text

    def restore_paragraph(self, text):
        lines = text.split("\n")
        new_lines = []
        new_line = ""
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if self.judge_title(line):  # 标题行
                if new_line:
                    new_lines.append(new_line)
                new_line = ""
                new_lines.append(line)
            elif line[-1] in PARAGRAPH_END_FLAG:  # 句子结束
                new_line += line
                new_lines.append(new_line)
                new_line = ""
            else:  # 句子中间
                new_line += line
        if new_line:
            new_lines.append(new_line)

        return "\n".join(new_lines)

    def judge_title(self, line):
        """
        :param line: 文本行
        :return: 判断是否为标题行
        """
        for regular_rules in REGULAR_RULES_FOR_TITLES:
            for rule in regular_rules:
                if re.search(rule, line):
                    if self.debug:
                        log.info(f"title: {line}")
                    return True
        return False

    def save_text(self, text, path):
        """
        :param text: 文本内容
        :param path: 保存路径
        """
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.write(text)
