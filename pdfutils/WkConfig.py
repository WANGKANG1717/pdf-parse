# -*- coding: utf-8 -*-
# @Date     : 2024-03-27 13:38:35
# @Author   : WANGKANG
# @Blog     : https://WANGKANG1717.github.io/
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkConfig.py
# @Brief    : 配置文件
# Copyright 2024 WANGKANG, All Rights Reserved.

import re
from pdfutils.WkRegularRules import RegularRules

PAGE_EXTRACT = True  # 是否提取每一页的文本，默认是True

""" 
URL: 获取图片服务url地址
"""
FAKE_URL = r"THIS_IS_FAKE_URL"
TRUE_URL = r"http://127.0.0.1:5080/api/v2/image_get"  # 后面不要加/

""" 
以下是和页码相关的变量和方法
"""
FAKE_PAGE_NUMBER = r"####页数:(\d+)####"  # 标记页数


def get_fake_page_number(page_number):
    if PAGE_EXTRACT:
        return f"####页数:{page_number}####"
    else:
        return ""


def sub_fake_page_number(text):
    return re.sub(FAKE_PAGE_NUMBER, "", text)


def get_page_number(text):
    res = re.search(FAKE_PAGE_NUMBER, text)
    if res:
        return int(res.group(1))
    else:
        return -1


def replace_fake_url(text):
    return re.sub(FAKE_URL, TRUE_URL, text)


""" 正则规则 """
# @Date  : 2024-03-27 16:55:35
# @Author: WANGKANG
# @Brief : 商飞正则规则
regular_rules_for_商飞 = RegularRules(
    rule_name="商飞正则规则",
    match_titles=[
        r"(^[0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/]+$|^前 言$)",  # 1级标题
        r"(^[0-9]+[.][0-9]+ [\u4e00-\u9fa5a-zA-Z0-9]+$)",  # 2级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 3级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 4级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 5级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 6级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 7级标题
    ],
    match_redundancy=[
        r".*[. ]{15}.*\r?\n",  # 用于去除目录
        r"(^第[\d]+页 共[\d]+页\n)",
        r"(^\d+$)",
        r"(^目[ ]*次$)",
    ],  # 目录信息
    match_image_names=[r"(图\d+[\d.-]*[ ]+.+)"],  # 注意这里不要加^和$ 否则会出现找不到图片名称的问题
    match_table_names=[
        r"(表\d+[\d.-]*[ ]+.+)",
    ],
    match_fix_titles=[
        {"before": r"(^\d+[ ]+.+)\n([.]{10,})", "after": r"\g<1>\g<2>"},
        {"before": r"(^[0-9]+[.][0-9]+[ ]+.+)\n([.]{10,})", "after": r"\g<1>\g<2>"},
        {"before": r"(^前言[ ]*.+)\n([.]{10,})", "after": r"\g<1>\g<2>"},
        {"before": r"(^.+)\s*[\n]*([.]{10,})\s*(\d+)\s*$", "after": r"\g<1> \g<2> \g<3>"},
    ],
    image_name_pos="bottom",
    start_page=2,
    image_style=None,  # 为空则使用默认样式 # todo
    image_name_style=None,  # 为空则使用默认样式 # todo
)

# @Date  : 2024-03-27 16:55:44
# @Author: WANGKANG
# @Brief : 联想正则规则1
regular_rules_for_联想1 = RegularRules(
    rule_name="联想正则规则1",
    match_titles=[
        r"(^[0-9]+[.]+ [\u4e00-\u9fa50-9、‘’“”《》（）：；？！\\/ ]+$)",
        r"(^[0-9]+[.][0-9]+ [\u4e00-\u9fa5a-zA-Z0-9&/ ]+$)",  # 2级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 3级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 4级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 5级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 6级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 7级标题
    ],
    match_redundancy=[
        r".*[. ]{15}.*\r?\n",
        r"(^目[ ]*次\n)",
        r"(^目[ ]*录\n)",
        r"(^[\d]+ \|页\n)",
        r"(^生效日期 \d+ 年 \d+ 月 \d+ 日$)",
        r"(^联想全球差旅政策$)",
        r"(^-[ ]*\d+[ ]*-$)",
        r"(^联想智慧教育技术白皮书$)",
        r"(^（\d+[ ]*版）$)",
    ],
    match_fix_titles=[
        {
            "before": r"(^\d+\.)[ ]*[\n]*(.+)[\n]*([.]{10,})[ ]*[\n]*(\d+)",
            "after": r"\g<1> \g<2> \g<3> \g<4>",
        },
        {"before": r"(^\d+\.\d+)[ ]*\n(.+)[\n]*([.]{10,})[ ]*", "after": r"\g<1> \g<2> \g<3>"},
        {
            "before": r"(^[0-9]+[.]+)[\s]*\n([\u4e00-\u9fa50-9、‘’“”《》（）：；？！\\/ ]+$)",
            "after": r"\g<1> \g<2>",
        },
        {"before": r"(^.+)\s*[\n]*([.]{10,})\s*(\d+)\s*$", "after": r"\g<1> \g<2> \g<3>"},
    ],
)

# @Date  : 2024-03-27 16:55:53
# @Author: WANGKANG
# @Brief : 联想正则规则2
regular_rules_for_联想2 = RegularRules(
    rule_name="联想正则规则2",
    match_titles=[
        r"(^第[零一二三四五六七八九十]+章[.、 ]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！ ]+$|^参考文献$|^一般法律告知$|^权利声明$)",
        r"(^[0-9]+[.][0-9]+ [\u4e00-\u9fa5a-zA-Z0-9&/ ]+$)",  # 2级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 3级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 4级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 5级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 6级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 7级标题
    ],
    match_redundancy=[
        r".*[. ]{15}.*\r?\n",
        r"(^目[ ]*次\n)",
        r"(^目[ ]*录\n)",
        r"(^[\d]+ \|页\n)",
        r"(^生效日期 \d+ 年 \d+ 月 \d+ 日$)",
        r"(^联想全球差旅政策$)",
        r"(^-[ ]*\d+[ ]*-$)",
        r"(^联想智慧教育技术白皮书$)",
        r"(^（\d+[ ]*版）$)",
    ],
    match_fix_titles=[
        {
            "before": r"(^第[零一二三四五六七八九十]+章)\s*[\n]*(.+)[\n]*([.]{10,})\s+\n(\d+)",
            "after": r"\g<1> \g<2> \g<3> \g<4>",
        },
        {
            "before": r"(^\d+\.\d+)[ ]*[\n]*(.+)[\n]*([.]{10,})[ ]+[\n]*(\d+)[ ]*",
            "after": r"\g<1> \g<2> \g<3> \g<4>",
        },
        {"before": r"(^.+)\s*[\n]*([.]{10,})\s*(\d+)\s*$", "after": r"\g<1> \g<2> \g<3>"},
    ],
)

regular_rules_for_八年集上册物理 = RegularRules(
    rule_name="八年集上册物理正则",
    match_titles=[
        r"(^第[零一二三四五六七八九十 ]+章[ ]+.+$|^走进物理$)",
        r"(^第[零一二三四五六七八九十 ]+节[ ]+.+$)",
        r"(^观察与实验$|^想想议议$|^科学世界$|^科学 技术 社会$|^相关链接$|^动手动脑学物理$|^做中学$|^学到了什么$)",
    ],
    match_redundancy=[
        r"(.*[. ]{15}.*\r?\n)",
        r"(^第[零一二三四五六七八九十]+节[. ]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！ ]+ [\d]+$)",
        r"(^[\d]+ 第[零一二三四五六七八九十]+章[.、 ]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！ ]+$)",
        r"(^\d+ 走进物理$)",
        r"(^走进物理[ ]*\n\d+$)",
        r"(^第[零一二三四五六七八九十 ]+节[ ]+.+\n\d+$)",
        r"(^第[零一二三四五六七八九十 ]+章[ ]+.+\n\d+$)",
        r"(^目[ ]*录$)",
    ],
    match_fix_titles=[
        {"before": r"(^.+)\s*[\n]*([.]{10,})\s*(\d+)\s*$", "after": r"\g<1> \g<2> \g<3>"},
        {"before": r"(.+)\s*[\n]*(第[零一二三四五六七八九十 ]+章)", "after": r"\g<2> \g<1>"},
    ],
)

regular_rules_for_数据库系统概论 = RegularRules(
    rule_name="数据库系统概论正则",
    match_titles=[
        r"(^第\d+章[.、 ]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！ ]+$)",
        r"(^[*]*[0-9]+[.][0-9]+[ ]*[\u4e00-\u9fa5a-zA-Z0-9- ]+$|^习题$|^本章参考文献$|^实验$)",  # 2级标题
        r"(^[*]*[0-9]+[.][0-9]+[.][0-9]+[ ]*.+$)",  # 3级标题
        r"(^[*]*[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[ ]*.+$)",  # 4级标题
    ],
    match_redundancy=[
        r".*[. ]{15}.*\r?\n",
        r"(^\d+ 第\d+章[.、 ]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！ ]+$)",
        r"(^.+…………………………………….+\d$)",
        r"(^[*]*[0-9]+[.][0-9]+[ ]*[\u4e00-\u9fa5a-zA-Z0-9- ]+ \d+$|^习题 \d+$|^本章参考文献 \d+$|^实验 \d+$)",
        r"(^[*]*[0-9]+[.][0-9]+[.][0-9]+[ ]*.+ \d+$)",
        r"(^[*]*[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[ ]*.+ \d+$)",  # 4级标题
    ],
    match_fix_titles=[
        {"before": r"(^.+)\s*[\n]*([.]{10,})\s*(\d+)\s*$", "after": r"\g<1> \g<2> \g<3>"},
    ],
)

regular_rules_for_软件工程 = RegularRules(
    rule_name="软件工程正则",
    match_titles=[
        r"(^第\d+章[.、 ]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！ ]+$)",
        r"(^[0-9]+[.][0-9]+[ ]*[\u4e00-\u9fa5a-zA-Z0-9 ]+$)",  # 2级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[ ]*.+$)",  # 3级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[ ]*.+$)",  # 4级标题
    ],
    match_redundancy=[
        r".*[. ]{15}.*\r?\n",
        r"(-*\d+\n^第\d+章[.、 ]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！ ]+$)",
        r"(.*……….*\d.*)",
        r"(-*\d+\n软 件 工 程)",
    ],
    match_fix_titles=[
        {"before": r"(^.+)\s*[\n]*([.]{10,})\s*(\d+)\s*$", "after": r"\g<1> \g<2> \g<3>"},
    ],
    start_page=0,
)

regular_rules_for_江西省人民政府 = RegularRules(
    rule_name="江西省人民政府正则",
    match_titles=[
        r"(^[零一二三四五六七八九十 ]+[、.]+[ ]*.+$)",
        r"(^[(（]{1}[零一二三四五六七八九十 ]+[）)]{1}[ ]*.+$)",  # 2级标题
        r"(^\d+[.]{1}.+。)",  # 3级标题
    ],
    match_redundancy=[
        r"(^[一 -]+[\d ]+[一 -]$)",
    ],
    match_fix_titles=[],
    start_page=0,
)

REGULAR_RULES: list[RegularRules] = [
    regular_rules_for_商飞,
    regular_rules_for_联想1,
    regular_rules_for_联想2,
    regular_rules_for_八年集上册物理,
    regular_rules_for_数据库系统概论,
    regular_rules_for_软件工程,
    regular_rules_for_江西省人民政府,
]
