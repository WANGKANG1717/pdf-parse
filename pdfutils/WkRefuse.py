# 格式什么的之后再改，总之先能跑再说
# 使用时调用isRefuseAnalysis，输入json文件路径和限制，应当拒绝解析的返回True，不拒绝的返回False
# 目前的默认限制是树深度小于等于2，最大宽度小于等于5，可能会有漏掉的和错杀的，但可以调

import os
import json
from pdfutils.WkFormatText import FormatText
from pdfutils.WkLog_new import log
from pdfutils.WkParseText import ParseText
from pdfutils.WkPdfToText import PdfToText
from pdfutils.WkBaseClass import BaseClass

def findDepthAndWidth(content, deep = 0, wide = 0):
    if isinstance(content, dict):
        content_key = list(content.keys())
        # print(content_key)
        if len(content_key) > wide:
            wide = len(content_key)
        
        layer_deep = deep
        for key in content_key:
            # print(key)
            if isinstance(content[key], list):
                for item in content[key]:
                    # print(item)
                    if isinstance(item, dict):
                        # print(item)
                        tmp_deep, tmp_wide = findDepthAndWidth(item, deep + 1, wide)
                        # print(tmp_deep, tmp_wide)
                        if tmp_deep > layer_deep:
                            layer_deep = tmp_deep
                        if tmp_wide > wide:
                            wide = tmp_wide
            if isinstance(content[key], dict):
                tmp_deep, tmp_wide = findDepthAndWidth(content[key], deep + 1, wide)
                # print(tmp_deep, tmp_wide)
                if tmp_deep > layer_deep:
                    layer_deep = tmp_deep
                if tmp_wide > wide:
                    wide = tmp_wide
    deep = layer_deep

    return deep, wide

def isRefuseAnalysis(content, limit_deep= 2, limit_wide = 5):
    # print(file_path)
    # with open(file_path, 'r', encoding='utf-8') as file:
    #     content = json.load(file)
    # print(content)
    deep, wide = findDepthAndWidth(content)
    print(deep, wide)

    if deep <= limit_deep and wide <= limit_wide:
        return True
    else:
        return False
