# -*- coding: utf-8 -*-
# @Date     : 2023-12-13 16:24:53
# @Author   : WANGKANG
# @Email    : 1686617586@qq.com
# @Filepath : WkParseText.py
# @Brief    : 通用性更好的txt解析器
# Copyright 2023 WANGKANG, All Rights Reserved.
import os
import re
import json
import sys

from pdfutils.WkLog_new import log
from pdfutils.WkFormatText import FormatText
from pdfutils.WkBaseClass import BaseClass

log.time_format = "%Y-%m-%d %H:%M:%S"


class ParseText(BaseClass):
    NUM_MAP = {
        "零": 0,
        "一": 1,
        "二": 2,
        "三": 3,
        "四": 4,
        "五": 5,
        "六": 6,
        "七": 7,
        "八": 8,
        "九": 9,
        "十": 10,
    }

    def __init__(self, need_format=True, **kwargs) -> None:
        """
        参数请查阅BaseClass
        """
        super().__init__(**kwargs)
        self.fromat_text = FormatText(**kwargs)
        self.content_tree = None
        self.unit_texts = None
        self.need_format = need_format

    def run(self):
        self.content_tree = self.parseText()
        return self.content_tree

    def get_content_tree(self):
        if not self.content_tree:
            return self.run()
        return self.content_tree

    def get_unit_texts(self):
        if not self.unit_texts:
            self.get_unit_texts_from_content_tree(self.content_tree)
        return self.unit_texts

    def save_content_tree(self, path):
        self.verify_or_make_dir(path)
        json.dump(
            self.content_tree,
            open(os.path.join(path, self.file_name_without_suffix + ".json"), "w", encoding="utf-8"),
            ensure_ascii=False,
        )

    def save_unit_texts(self, path):
        self.verify_or_make_dir(path)
        with open(path, "w", encoding="utf-8") as f:
            for unit_text in self.unit_texts:
                f.write(unit_text + "\n")

    def parseText(self) -> dict:
        if self.need_format:
            self.text = self.fromat_text.run()

            if self.debug:
                with open(
                    os.path.join(self.out_path, self.file_name_without_suffix + "_formatted.txt"),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(self.text)
        
        content_tree = {self.file_name_without_suffix: self.parse_text_recursion(self.text, self.file_name_without_suffix, 1)}
        return content_tree

    def get_match_titles_of_level_n(self, text, n):
        if n > len(self.rule.get_match_titles()):  # 超出最大层级
            return ""

        match_rule = self.rule.get_match_titles()[n - 1]
        titles = re.findall(match_rule, text, re.M)
        filtered_titles = []
        for group in titles:
            empty_matches = [item for item in group if not item]  # 过滤掉空字符串
            non_empty_matches = [item for item in group if item]  # 过滤掉空字符串
            if empty_matches:
                filtered_titles.append(non_empty_matches[0])
            else:
                filtered_titles.append(group)
        titles = filtered_titles
        # print(n, titles)

        if titles:
            log.debug(f"match_rule: {match_rule}")
            log.debug(f"not filtered titles of level {n}: {titles}")
            titles = self.filter_titles(titles)  # 过滤掉不符合要求的标题
            log.debug(f"filtered titles of level {n}: {titles}")

        return titles

    def filter_titles(self, titles):  # todo 有待完善
        """
        过滤掉不符合要求的标题
        这里的过滤条件是标题序号连续性，后续可以考虑其他因素

        ```
        设想方法：提取标题的序号，并进行排序
        下面试几个例子
        ["1 a", "2 b", "3 c", "2 d", "4 e"] -> ["1 a", "2 b", "3 c", "4 e"]
        ["1.1 a", "1.2 b", "1.3 c", "1.2 d", "1.4 e"] -> ["1.1 a", "1.2 b", "1.3 c", "1.4 e"]
        ```
        """
        filtered_titles = []
        pre_index = -1
        for title in titles:
            index = re.match(r"(^\d+)", title)
            if not index:  # 标题中没有数字，不进行过滤
                filtered_titles.append(title)
                continue

            index = int(index.group())
            if (pre_index != -1 and (index >= pre_index)) or (pre_index == -1 and index > pre_index):
                filtered_titles.append(title)
                pre_index = index
        return filtered_titles

    def add_br_to_paragraphs(self, text):
        """
        用于纠正一些多余的换行
        """
        # 用于标记段落结束的标志
        PARAGRAPH_END_FLAG = [".", "。", ")", "]", "）", "？", "?", "!", "！", "；", ":"]
        text = re.sub("\n[\n ]*", "\n", text, flags=re.M)
        lines = text.split("\n")

        for i, line in enumerate(lines):
            # 如果行尾是段落结束标志之一，则在行尾添加<br/>
            for tag in PARAGRAPH_END_FLAG:
                if line.endswith(tag):
                    lines[i] = line + "<br/>"
                    break
        return "\n".join(lines)

    # 算法主函数
    def parse_text_recursion(self, text, cur_title, level):
        tmp_tree: list | dict = None
        sub_titles = self.get_match_titles_of_level_n(text, level)

        if not sub_titles:  # 说明没有找到标题，直接返回内容
            # todo 递归叶节点，这里的处理方案是直接压缩成一行，后续考虑使用大模型进行格式化文本
            return self.add_br_to_paragraphs(text)

        log.debug(f"level{level} - {cur_title}: {sub_titles}")
        title_content = self.split_text_by_title(text, sub_titles)

        if isinstance(title_content, list):
            redundant_content, title_content = title_content[0], title_content[1]
            tmp_tree__ = {}
            for title in sub_titles:
                tmp_tree__[title] = self.parse_text_recursion(title_content[title], title, level + 1)
            tmp_tree = [
                # todo 递归叶节点，这里的处理方案是直接压缩成一行，后续考虑使用大模型进行格式化文本
                # 需要一个文本格式化模块
                self.add_br_to_paragraphs(redundant_content),
                tmp_tree__,
            ]
        elif isinstance(title_content, dict):
            tmp_tree = {}
            for title in sub_titles:
                tmp_tree[title] = self.parse_text_recursion(title_content[title], title, level + 1)

        return tmp_tree

    def split_text_by_title(self, text, titles):
        """这里有一个特殊情况，上级标题和当前标题之间还有一段内容，这种情况需要进行特殊判断"""
        title_content = {}
        redundant_content, text = text.split(titles[0], 1)

        # 也就是上级标题和当前标题之间没有多余的文字
        for idx in range(len(titles)):
            if (idx + 1) > len(titles) - 1:
                break
            current_title_name = titles[idx]
            next_title_name = titles[idx + 1]
            content, text = text.split(next_title_name, 1)
            content = content.strip()
            text = text.strip()
            title_content[current_title_name] = content

        last_title_name = titles[-1]
        title_content[last_title_name] = text.strip()

        if not redundant_content.strip():
            return title_content
        else:
            return [redundant_content, title_content]

    def get_index(self, text: str):
        """这个拿到index的算法目前还是有点问题的"""
        if re.match("第(.+)章", text):  # 这里有明显的bug，只考虑了单数的汉字，没有考虑较大的数字
            num_hanzi = re.match("第(.+)章", text).group(1)
            num = self.NUM_MAP[num_hanzi]
            # print(num)
            return num

        num = 0
        if not text[0].isdigit():
            return 0
        for ch in text:
            if ch.isdigit():
                num = num * 10 + int(ch)
            else:
                break
        return num

    def get_unit_texts_from_content_tree(self, content_tree=None, max_content_length=200, alignment_strategy="down", split_char="|") -> list[str]:
        """
        得到可以直接存入数据库中的一级单位文本
        :param max_content_length:最大内容长度（除标题）
        :param alignment_strategy:对齐策略，up:向上对齐 down:向下对齐
        :param split_char:分割符
        """
        if not content_tree:
            content_tree = self.get_content_tree()
        self.unit_texts = self._get_unit_texts_from_content_tree(content_tree, max_content_length, alignment_strategy, split_char)
        return self.unit_texts

    def _get_unit_texts_from_content_tree(self, content, max_content_length, alignment_strategy, split_char):
        """
        仍然是采用递归获得存入向量数据库中的元数据
        """
        unit_texts = []
        if isinstance(content, str):
            if len(content) <= max_content_length:
                return [content]
            else:
                return self.split_content(content, max_content_length, alignment_strategy)
        elif isinstance(content, list):
            return [
                content[0],
                *self._get_unit_texts_from_content_tree(content[1], max_content_length, alignment_strategy, split_char),
            ]
        elif isinstance(content, dict):
            for title in content.keys():
                sub_unit_texts = self._get_unit_texts_from_content_tree(content[title], max_content_length, alignment_strategy, split_char)
                # print(sub_unit_texts)
                for sub_unit_text in sub_unit_texts:
                    unit_texts.append(f"{title}{split_char}{sub_unit_text}")
        return unit_texts

    def split_content(self, content: str, max_content_length, alignment_strategy):
        """这里的最大内容长度并不是很准确，有可能会出现比这个长度更大/小的内容串，但是一般不会出现太大的偏差，并且我认为在这上面较真是不值得的"""
        sub_contents = content.split("。")
        tmp = []
        for con in sub_contents:
            text = con
            while len(text) > int(max_content_length * 1.5):
                tmp.append(text[:max_content_length])
                text = text[max_content_length:]
            if text:
                tmp.append(text)
        sub_contents = tmp
        # print(sub_contents)
        text = ""
        res = []
        if alignment_strategy == "up":
            for con in sub_contents:
                text = text + f"{'。' if text else ''}" + con
                if len(text) > max_content_length:
                    res.append(text + "。")
                    text = ""
            if text:
                res.append(text + "。")
        elif alignment_strategy == "down":
            for con in sub_contents:
                if len(text) + len(con) > max_content_length:
                    res.append(text + "。")
                    text = ""
                text = text + f"{'。' if text else ''}" + con
            if text:
                res.append(text + "。")
        else:
            raise Exception("alignment_strategy is wrong!")
        return res
