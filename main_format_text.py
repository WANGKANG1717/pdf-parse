# -*- coding: utf-8 -*-
# @Date     : 2024-03-09 08:39:35
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_format_text.py
# @Brief    : 测试FormatText类
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkFormatText import FormatText
from pdfutils.WkConfig import *

if __name__ == "__main__":
    app = FormatText(file_path="./后缘口盖结构设计规范.md", rule=regular_rules_for_商飞)
    text = app.run()
    with open("./后缘口盖结构设计规范.txt", "w", encoding="utf-8") as f:
        f.write(text)
    # with open("./后缘口盖结构设计规范.txt", "r", encoding="utf-8") as f:
    #     text = f.read()
