# -*- coding: utf-8 -*-
# @Date     : 2024-05-21 14:25:11
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : test_fake_url.py
# @Brief    : 测试fake_url
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkConfig import replace_fake_url

# text = "https://www.baidu.com     ------&&&&&&&<THIS IS A FAKE_URL>#######------"
# new_text = replace_fake_url(text)
# print(new_text)
with open("./pdf_out/商飞/系统支架结构设计规范.txt", "r", encoding="utf-8") as f:
    text = f.read()
    new_text = replace_fake_url(text)
    print(new_text)
