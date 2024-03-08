# -*- coding: utf-8 -*-
# @Date     : 2024-03-08 14:35:26
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : main_ocr_pdf_to_text.py
# @Brief    : 测试WkPdfToTxtByOCR类
# Copyright 2024 WANGKANG, All Rights Reserved.

from pdfutils.WkPdfToTextByOcr import ImageToText
from pdfutils.WkParseText import ParseText

if __name__ == "__main__":
    file_path = "./pdf/扫描件/浙江省人民政府文件.pdf"
    imageToText = ImageToText(file_path, tmp_images_dir="./pdf/扫描件/images/")
    text = imageToText.run(text_save_path="./tmp/tmp.txt")
    print(text)

    parseText = ParseText(debug=False)
    parseText.run(text=text, file_name_without_ext="浙江省人民政府文件")
    parseText.save_content_tree(path="./tmp/tmp.json")
    parseText.save_unit_texts(path="./tmp/tmp_units.txt")
