# -*- coding: utf-8 -*-
# @Date     : 2024-05-21 14:25:11
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : test_fake_url.py
# @Brief    : 测试fake_url
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkConfig import replace_fake_url

text = "https://www.baidu.com     &&&&&&&<FAKE_URL>#######"
new_text = replace_fake_url(text)
print(new_text)
