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
from pdfutils.WkConfig_new import REGULAR_RULES

log.time_format = "%Y-%m-%d %H:%M:%S"


class ParseText:
    REGULAR_RULES_FOR_TITLES = []  # 根据REGULAR_RULES中的规则对象进行变化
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
        debug=False,
    ) -> None:
        """
        :param debug: 是否开启调试模式，默认关闭
        """

        self.debug = debug
        self.raw_text = None
        self.text = None
        self.path = None
        self.file_name = None
        self.file_name_without_ext = None

        # @Date   : 2024-03-27 17:13:57
        # @Author : WANGKANG
        # @Brief  : 下面是最优正则算法的关键变量
        self.max_level = -1  # 最大层级 层级越高，代表匹配效果越好
        self.tmp_max_level = -1  # 临时最优层级
        self.best_rule = None  # 最佳匹配规则
        self.best_level_num = []  # 每一层级，正则匹配到的数量
        self.tmp_level_num = []  # 临时层级，正则匹配到的数量
        self.best_content_tree = {}  # 最佳匹配的树结构
        self.tmp_content_tree = {}  # 使用字典构建的树结构

        self.unit_texts = None  # 单元文本列表

        self.fromat_text = FormatText(debug=debug)

    def run(self, path=None, text=None, file_name_without_ext="unknown", tmp_out_dir="./tmp/"):
        """
        运行解析器，解析txt文本内容，并返回解析结果
        :param path: 待解析的txt文件路径
        :param text: 待解析的txt文本内容，优先级高于path
        :param file_name_without_ext: 文件名（不含扩展名）当path为空时，使用该参数作为文件名
        :param tmp_out_dir: 临时输出目录
        """
        if not path and not text:
            log.error("请指定待解析的txt文件路径或文本内容")
            return

        if path:
            self.path = path
            self.text = self.read_text()
            self.raw_text = self.text
            if file_name_without_ext != "unknown":  # 如果指定了文件名，则使用指定的文件名
                self.file_name = file_name_without_ext + ".txt"
            else:  # 否则使用文件路径的最后一部分作为文件名
                self.file_name = os.path.basename(path)
            self.file_name_without_ext = self.file_name.split(".")[0]
        elif text:
            self.text = text
            self.raw_text = text
            if not file_name_without_ext:
                log.warn("未指定文件名，使用默认文件名: unknown.txt")
            self.file_name = file_name_without_ext + ".txt"
            self.file_name_without_ext = file_name_without_ext
        self.tmp_out_dir = tmp_out_dir

        if self.debug:
            self.verify_or_make_dir(tmp_out_dir)

        self.parseText()
        self.get_unit_texts_from_content_tree()

    def get_content_tree(self):
        return self.best_content_tree

    def get_unit_texts(self):
        return self.unit_texts

    def save_content_tree(self, path):
        self.verify_or_make_dir(path)
        json.dump(
            self.best_content_tree,
            open(path, "w", encoding="utf-8"),
            ensure_ascii=False,
        )

    def save_unit_texts(self, path):
        self.verify_or_make_dir(path)
        with open(path, "w", encoding="utf-8") as f:
            for unit_text in self.unit_texts:
                f.write(unit_text + "\n")

    def verify_or_make_dir(self, path: str):
        if not path:
            raise Exception("路径为空")
        dirname = os.path.dirname(path)
        if not os.path.exists(dirname):
            os.makedirs(dirname)

    def read_text(self):
        with open(self.path, "r", encoding="utf-8") as f:
            text = f.read()
        return text

    def parseText(self):
        self.text = self.fromat_text.run(text=self.text)
        if self.debug:
            with open(
                os.path.join(self.tmp_out_dir, self.file_name_without_ext + "_formatted.txt"),
                "w",
                encoding="utf-8",
            ) as f:
                f.write(self.text)

        # todo 设计算法寻找最优规则
        self.reset_tmp_vars()
        for rule in REGULAR_RULES:
            self.REGULAR_RULES_FOR_TITLES = rule.get_match_titles()
            if self.debug:
                log.info(f"match_rule_name: {rule.get_rule_name()}")
            self.tmp_content_tree = {
                self.file_name_without_ext: self.parse_text_recursion(
                    self.text, self.file_name_without_ext, 1
                )
            }
            if self.tmp_max_level > self.max_level:
                self.update_best_vars(rule)
            elif self.tmp_max_level == self.max_level:  # 最大层级相同
                if self.debug:
                    log.info(
                        f"best_level_num: {self.best_level_num} rule_name: {self.best_rule.get_rule_name()}"
                    )
                    log.info(
                        f"tmp_level_num: {self.tmp_level_num} rule_name: {rule.get_rule_name()}"
                    )

                if len(self.tmp_level_num) > len(self.best_level_num):  # 选择匹配次数多的
                    self.update_best_vars(rule)
                elif len(self.tmp_level_num) == len(self.best_level_num):  # 匹配次数相同
                    for i in range(min(len(self.tmp_level_num), len(self.best_level_num))):
                        if self.tmp_level_num[i] > self.best_level_num[i]:
                            self.update_best_vars(rule)
                            break

            # 重置临时变量
            self.reset_tmp_vars()

        if self.debug:
            log.info("=========================================================")
            log.info(f"best_rule_name: {self.best_rule.get_rule_name()}")
            log.info(f"max_level: {self.max_level}")
            log.info("=========================================================")
        # self.tmp_content_tree = self.parse_text_recursion(self.text, self.file_name_without_ext, 1)

    def reset_tmp_vars(self):
        self.tmp_max_level = -1
        self.tmp_level_num = []
        self.tmp_content_tree = {}

    def update_best_vars(self, rule):
        self.max_level = self.tmp_max_level
        self.best_rule = rule
        self.best_content_tree = self.tmp_content_tree
        self.best_level_num = self.tmp_level_num

    def get_match_titles_of_level_n(self, text, n):
        # todo 完善选择最佳正则机制
        if n > len(self.REGULAR_RULES_FOR_TITLES):  # 超出最大层级
            return []

        match_rule = self.REGULAR_RULES_FOR_TITLES[n - 1]
        titles = re.findall(match_rule, text, re.M)

        if titles:
            self.tmp_level_num.append(len(titles))
            if self.debug:
                log.info(f"match_rule: {match_rule}")
                log.info(f"not filtered titles of level {n}: {titles}")
            titles = self.filter_titles(titles)  # 过滤掉不符合要求的标题
            if self.debug:
                log.info(f"filtered titles of level {n}: {titles}")

        return titles

    def filter_titles(self, titles):  # todo 有待完善
        """
        过滤掉不符合要求的标题
        这里的过滤条件是标题序号连续性，后续可以考虑其他因素

        # 设想方法：提取标题的序号，并进行排序
        # 下面试几个例子
        # ["1 a", "2 b", "3 c", "2 d", "4 e"] -> ["1 a", "2 b", "3 c", "4 e"]
        # ["1.1 a", "1.2 b", "1.3 c", "1.2 d", "1.4 e"] -> ["1.1 a", "1.2 b", "1.3 c", "1.4 e"]
        """
        filtered_titles = []
        pre_index = -1
        for title in titles:
            index = re.match(r"(^\d+)", title)
            if not index:  # 标题中没有数字，不进行过滤
                filtered_titles.append(title)
                continue

            index = int(index.group())
            if (pre_index != -1 and (index >= pre_index)) or (
                pre_index == -1 and index > pre_index
            ):
                filtered_titles.append(title)
                pre_index = index
        return filtered_titles

    # 算法主函数
    def parse_text_recursion(self, text, cur_title, level):
        tmp_tree: list | dict = None
        sub_titles = self.get_match_titles_of_level_n(text, level)

        if not sub_titles:  # 说明没有找到标题，直接返回内容
            # todo 这里是递归叶节点，这里的处理方案是直接压缩成一行，后续考虑使用大模型进行格式化文本
            # 需要一个文本格式化模块
            # return re.sub("\n[\n ]*", "", text, flags=re.M)
            if level > self.tmp_max_level:
                self.tmp_max_level = level
            return text

        if self.debug:
            log.info(f"level{level} - {cur_title}: {sub_titles}")
        title_content = self.split_text_by_title(text, sub_titles)

        if isinstance(title_content, list):
            redundant_content, title_content = title_content[0], title_content[1]
            tmp_tree__ = {}
            for title in sub_titles:
                tmp_tree__[title] = self.parse_text_recursion(
                    title_content[title], title, level + 1
                )
            tmp_tree = [
                # todo 这里是递归叶节点，这里的处理方案是直接压缩成一行，后续考虑使用大模型进行格式化文本
                # 需要一个文本格式化模块
                re.sub("\n[\n ]*", "", redundant_content, flags=re.M),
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

    def get_unit_texts_from_content_tree(
        self, max_content_length=200, alignment_strategy="down", split_char="|"
    ):
        """
        得到可以直接存入数据库中的一级单位文本
        :param max_content_length:最大内容长度（除标题）
        :param alignment_strategy:对齐策略，up:向上对齐 down:向下对齐
        :param split_char:分割符
        """
        self.unit_texts = self._get_unit_texts_from_content_tree(
            self.best_content_tree, max_content_length, alignment_strategy, split_char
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
                return self.split_content(content, max_content_length, alignment_strategy)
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
