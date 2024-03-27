# -*- coding: utf-8 -*-
# @Date     : 2024-03-27 13:38:35
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkConfig_new.py
# @Brief    : 配置文件
# Copyright 2024 WANGKANG, All Rights Reserved.

"""
配置说明
一、目前是打算这样设计的：
    1. 针对一类pdf优化一套正则、这样后续遇到新的类型的pdf时，不需要修改原有的正则，只需要新增一套即可。
    2. 正则规则选择算法，考虑到文本解析的速度，目前是打算使用解析后的深度作为评判标准，深度越深，说明解析效果越好
二、图片提取算法：
    1. 还是要修改一下pdfTotext算法，一页一页的进行解析，直接计算好url嵌入到文本中，后续构建内容树时，
       按照图片url的特点针对性进行提取即可
"""

from pdfutils.WkRegularRules import RegularRules


""" 正则规则 """
regular_rules_for_商飞 = RegularRules(
    match_titles=[
        [r"(^[0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/]+$|^前 言$)"],  # 1级标题
        [r"(^[0-9]+[.][0-9]+ [\u4e00-\u9fa5a-zA-Z0-9]+$)"],  # 2级标题
        [r"(^[0-9]+[.][0-9]+[.][0-9]+ .+$)"],  # 3级标题
        [r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)"],  # 4级标题
        [r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)"],  # 5级标题
        [r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)"],  # 6级标题
        [r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)"],  # 7级标题
    ],
    match_redundancy=[
        r"(^第[\d]+页 共[\d]+页\n)",
    ],
)

regular_rules_for_联想 = RegularRules(
    match_titles=[],
    match_redundancy=[],
)

regular_rules_for_八年集上册物理 = RegularRules(
    match_titles=[],
    match_redundancy=[],
)

REGULAR_RULES: list[RegularRules] = [regular_rules_for_商飞]
