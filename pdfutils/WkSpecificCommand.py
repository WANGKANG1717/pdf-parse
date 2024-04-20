# -*- coding: utf-8 -*-
# @Date     : 2024-03-29 09:40:39
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkSpecificCommand.py
# @Brief    : 编写特定prompt，实现特定功能
# Copyright 2024 WANGKANG, All Rights Reserved.
from pdfutils.WkApi import send_msg
import re
import json


def paragraph_reconstruct(text):
    """
    重构段落
    :param paragraph: 待重构段落
    :return: 重构后的段落
    """
    prompt = """
重新排版下面这段话，输出格式为json，样式为{“text”:value}，用排版后的信息替换value，要求如下：
1. 注意需要添加必要的换行符，使用单个换行符表示段落之间的分隔
2. 注意有些行末尾缺失了标点符号，请你补全标点符号
3. 注意，如果多行之间在语义上使连贯的，请合并一条语句
4. 主要，不要遗漏原文中的任何文字


    """
    return send_msg(msg=prompt + text, conversationId=336968)
