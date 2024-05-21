# -*- coding: utf-8 -*-
# @Date     : 2024-03-09 08:39:35
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_format_text.py
# @Brief    : 测试FormatText类
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkFormatText import FormatText

# from pdfutils.WkPdfToText import PdfToText
# from pdfutils.WkPdfToTextByOcr import PdfToTextByOcr

if __name__ == "__main__":
    # text = PdfToText("./pdf/商飞/JY结构通用设计要求.pdf").run()
    # text = PdfToTextByOcr("./pdf/扫描件/浙江省人民政府文件.pdf").run()
    # with open("./output_raw.txt", "w", encoding="utf-8") as f:
    #     f.write(text)
    app = FormatText(debug=True)
    # text = app.run("./pdf/教科书/电子教材-工程优化方法-正文.txt")
    text = app.run("./pdf_out/教科书/软件工程 (李爱萍 崔冬华 李东生) (Z-Library)(OCR).txt")
    with open("./output.txt", "w", encoding="utf-8") as f:
        f.write(text)
