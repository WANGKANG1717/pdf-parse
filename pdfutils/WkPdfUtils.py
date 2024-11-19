# -*- coding: utf-8 -*-
# @Date     : 2024-11-19 15:45:27
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkUtils.py
# @Brief    : 一些有用的工具
# Copyright 2024 WANGKANG, All Rights Reserved.
import re


def extract_yinyong_info_from_text(text):
    res = re.findall("\n([\w-]+\d+\s[\u4e00-\u9fa5a-zA-Z0-9 ,]+)", text)
    res_list = []
    for i in res:
        res_list.append(i.replace("\n", " "))
    return res_list
