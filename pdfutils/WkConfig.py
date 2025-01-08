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
# @Date   : 2024-11-27 14:46:21
# @Author : WANGKANG
# @Brief  : 商飞正则规则
regular_rules_for_商飞 = RegularRules(
    rule_name="商飞正则规则",
    match_titles=[
        r"(^[0-9]+[ ]*[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）()：；？！\\/\- ]{2,}$|^目录$|^目次$|^范[ ]*围$|^前[ ]*言$|^附[ ]*录[ ]*[A-Z]+[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）()：；？！\\/\- ]*$|^参考文献$)",  # 1级标题
        r"(^[0-9]+[.][0-9]+[ ]*[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/\- ]+$)",  # 2级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 3级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 4级标题
    ],
    match_fix_rules=[
        {
            "before": r"^#[ ]*(目[ ]*录|目[ ]*次)[ ]*$\n([\w\W]+?)(?=(^#[ ]*[0-9]+[ ]*[\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/\- ]{2,}$|^#[ ]*前[ ]*言[ ]*$|^#[ ]*前[ ]*言（Foreword）[ ]*$|^#[ ]*范[ ]*围[ ]*$|^#[ ]*新型涡扇支线飞机项目技术规定))",
            "after": lambda m: m.group(0).strip().split("\n", 1)[0] + "\n" + "\n".join([i + "<br />" for i in m.group(0).strip().split("\n", 1)[1].strip().split("\n")]) + "\n",
            "flags": re.M,
            "desc": "目录信息匹配 + 每一行换行",
        },
        {
            "before": r"^#[ ]*(Contents.+?)[ ]*$\n([\w\W]+?)(?=^1[ ]*Scope[ ]*（范围）[ ]*$)",
            "after": lambda m: m.group(0).strip().split("\n", 1)[0] + "\n" + "\n".join([i + "<br />" for i in m.group(0).strip().split("\n", 1)[1].strip().split("\n")]) + "\n",
            "flags": re.M,
            "desc": "英文目录信息匹配 + 每一行换行",
        },
        {
            "before": r"^# (.*)  $",
            "after": r"\g<1>",
            "flags": re.M,
            "desc": "将标题前的#去掉，顺便去掉空格",
        },
        {
            "before": r"^目\s+次",
            "after": r"目次",
            "flags": re.M,
            "desc": "目次标题去除空格",
        },
        {
            "before": r"^目\s+录",
            "after": r"目录",
            "flags": re.M,
            "desc": "目录标题去除空格",
        },
        {
            "before": r"^前\s+言",
            "after": r"前言",
            "flags": re.M,
            "desc": "前言标题去除空格",
        },
        {
            "before": r"^([0-9]+)([\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/\- ]{4,})$",
            "after": r"\g<1> \g<2>",
            "flags": re.M,
            "desc": "一级标题 序号和内容之间添加空格",
        },
        {
            "before": r"(^[0-9]+[.][0-9]+)([\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/\- ]+$)",
            "after": r"\g<1> \g<2>",
            "flags": re.M,
            "desc": "二级标题 序号和内容之间添加空格",
        },
        {
            "before": r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]|^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+|^[0-9]+[.][0-9]+[.][0-9]+)(.+$)(?<![.])",
            "after": r"\g<1> \g<2>",
            "flags": re.M,
            "desc": "三级|四级|五级 标题 序号和内容之间添加空格",
        },
        {
            "before": r"(^[0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/\- ]{2,}$|^目录$|^目次$|^前[ ]*言$|^附[ ]*录[ ]*[A-Z]+ .+$|参考文献)",
            "after": lambda m: m.group(0).strip(),
            "flags": re.M,
            "desc": "去掉一级标题末尾空格",
        },
        {
            "before": r"(^[0-9]+[.][0-9]+)([\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/\- ]+$)",
            "after": lambda m: m.group(0).strip(),
            "flags": re.M,
            "desc": "去掉二级标题末尾空格",
        },
        {
            "before": r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]|^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+|^[0-9]+[.][0-9]+[.][0-9]+)(.+$)(?<![.])",
            "after": lambda m: m.group(0).strip(),
            "flags": re.M,
            "desc": "去掉 三级|四级|五级 标题末尾空格",
        },
        {
            "before": r"(.+?)[ ]+$",
            "after": r"\g<1> <br />",
            "flags": re.M,
            "desc": "末尾添加换行",
        },
        {
            "before": r"([:：])(a\))",
            "after": r"\g<1><br />\n\g<2>",
            "flags": re.M,
            "desc": ":a) ：a) 换行",
        },
    ],
    match_image_names=[
        r"(图\d+[\d.-]*[ ]+.+)",
    ],  # 注意这里不要加^和$ 否则会出现找不到图片名称的问题
    match_table_names=[
        r"(表\d+[\d.-]*[ ]+.+)",
    ],
    image_name_pos="bottom",
    start_page=2,
    image_style=None,  # 为空则使用默认样式 # todo
    image_name_style=None,  # 为空则使用默认样式 # todo
)

REGULAR_RULES: list[RegularRules] = [
    regular_rules_for_商飞,
]
