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


class RegularRules:
    # 规则名称
    rule_name = "WkRegularRules"
    # 分级匹配标题信息
    match_titles: list[str] = []
    # 冗余信息去除 包含页头、页尾等信息
    match_redundancy: list[str] = []

    def __init__(self, rule_name: str, match_titles: list[str], match_redundancy: list[str]):
        self.rule_name = rule_name
        self.match_titles = match_titles
        self.match_redundancy = match_redundancy

    def get_rule_name(self):
        return self.rule_name

    def get_match_titles(self):
        return self.match_titles

    def get_match_redundancy(self):
        return self.match_redundancy
