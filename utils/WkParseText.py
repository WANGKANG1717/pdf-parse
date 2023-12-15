# -*- coding: utf-8 -*-
# @Date     : 2023-12-13 16:24:53
# @Author   : WangKang
# @Blog     : 121.41.110.43
# @Email    : 1686617586@qq.com
# @Filepath : WkParseText.py
# @Brief    : 通用性更好的txt解析器
# Copyright 2023 WANGKANG, All Rights Reserved.
import re
import json


class ParseText:
    MATCH_PAGE_HEADER: list | str = None
    MATCH_PARSE_START_TAG: str = None  # 用来区分从哪里开始解析,可以使用|添加多个条件
    REGULAR_RULES_FOR_TITLES: list = []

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

    def __init__(
        self,
        path,
        regular_rules_for_titles,
        match_page_header,
        match_parse_start_tag=None,  # 如果这个提供，就先以这个分割文本，拿到内容
    ) -> None:
        self.REGULAR_RULES_FOR_TITLES = regular_rules_for_titles
        self.MATCH_PAGE_HEADER = match_page_header
        self.MATCH_PARSE_START_TAG = match_parse_start_tag

        self.raw_text = None
        self.text = None
        self.path = path
        self.content_tree = {}  # 使用字典构建的树结构

        self.read_text()

    def read_text(self):
        with open(self.path, "r", encoding="utf-8") as f:
            self.raw_text = f.read()
            self.text = self.raw_text

    def get_match_title_levels_of_n(self, n):
        # return r"(^[\d]+{} .+)".format(r"[.][\d]+" * (n - 1))
        return self.REGULAR_RULES_FOR_TITLES[n - 1]

    def parseText(self):
        self.remove_blank()
        self.remove_page_header()
        self.remove_catalog()
        self.debug()
        self.content_tree = self.parse_text_recursion(self.text, "root", 1)

    def remove_blank(self):
        self.text = re.sub(" +", " ", self.text, flags=re.M)
        self.text = re.sub("\x0c", "", self.text, flags=re.M)
        self.text = re.sub("\n[\n ]*", "\n", self.text, flags=re.M)

    def remove_page_header(self):
        lines = self.text.split("\n")
        tmp = []
        for line in lines:
            line = line.strip()
            if re.search(self.MATCH_PAGE_HEADER, line) is None:
                tmp.append(line)
        self.text = "\n".join(tmp)

    def remove_catalog(self):
        # print(self.text)
        # print(re.search(self.MATCH_PARSE_START_TAG, self.text, re.M).group(1))
        if self.MATCH_PARSE_START_TAG:
            self.text = "".join(
                re.split(self.MATCH_PARSE_START_TAG, self.text, 1, re.M)[1:]
            )

        self.text = self.text.strip()

    def parse_text_recursion(self, text, cur_title, level):
        tmp_tree: list | dict = None
        match_rule = self.get_match_title_levels_of_n(level)

        sub_titles = re.findall(match_rule, text, re.M)
        if not sub_titles:
            # content = re.sub("\r[\r ]*", "", content, flags=re.M)
            return re.sub("\n[\n ]*", "", text, flags=re.M)

        if level == 1:
            tmp = []
            index = self.get_index(sub_titles[0])
            for sub_title in sub_titles:
                index_cur = self.get_index(sub_title)
                if index == index_cur or index_cur == 0:
                    tmp.append(sub_title)
                    index += 1
            sub_titles = tmp

        print(f"level{level} - {cur_title}: {sub_titles}")
        title_content = self.split_text_by_title(text, sub_titles)
        if isinstance(title_content, list):
            redundant_content, title_content = title_content[0], title_content[1]
            tmp_tree__ = {}
            for title in sub_titles:
                tmp_tree__[title] = self.parse_text_recursion(
                    title_content[title], title, level + 1
                )
            tmp_tree = [
                re.sub("\n[\n ]*", "", redundant_content, flags=re.M),
                tmp_tree__,
            ]

        elif isinstance(title_content, dict):
            tmp_tree = {}
            for title in sub_titles:
                tmp_tree[title] = self.parse_text_recursion(
                    title_content[title], title, level + 1
                )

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

    def save_content_tree(self, path):
        json.dump(
            self.content_tree,
            open(path, "w", encoding="utf-8"),
            ensure_ascii=False,
        )

    def debug(self):
        tmp = {"1": self.text}
        # print(tmp)
        with open("./tmp.txt", "w", encoding="utf-8") as f:
            f.write(self.text)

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

    def get_unit_texts_from_content_tree(
        self, max_content_length=200, alignment_strategy="up", split_char="|"
    ):
        """
        得到可以直接存入数据库中的一级单位文本
        :param max_content_length:最大内容长度（除标题）
        :param alignment_strategy:对齐策略，up:向上对齐 down:向下对齐
        :param split_char:分割符
        """
        return self._get_unit_texts_from_content_tree(
            self.content_tree, max_content_length, alignment_strategy, split_char
        )

    def _get_unit_texts_from_content_tree(
        self, content, max_content_length, alignment_strategy, split_char
    ):
        """
        仍然是采用递归获得存入向量数据库中的元数据
        """
        unit_texts = []
        if isinstance(content, str):
            if len(content) <= max_content_length:
                return [content]
            else:
                return self.split_content(
                    content, max_content_length, alignment_strategy
                )
        elif isinstance(content, list):
            return [
                content[0],
                *self._get_unit_texts_from_content_tree(
                    content[1], max_content_length, alignment_strategy, split_char
                ),
            ]
        elif isinstance(content, dict):
            for title in content.keys():
                sub_unit_texts = self._get_unit_texts_from_content_tree(
                    content[title], max_content_length, alignment_strategy, split_char
                )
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
        # print(res)
        # self.debugger()
        return res

    def debugger(self):
        input("输入任意键继续：")
