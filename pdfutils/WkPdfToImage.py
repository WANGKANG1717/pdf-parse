# -*- coding: utf-8 -*-
# @Date     : 2023-12-26 13:20:18
# @Author   : WangKang
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : WkPdfToImage.py
# @Brief    : 二次封装pdf2image，添加画线功能
# Copyright 2023 WANGKANG, All Rights Reserved.


import os
from pdf2image import convert_from_path, convert_from_bytes
from PIL import ImageDraw
from pdfutils.WkLog_new import log


class PdfToImage:
    def __init__(
        self,
        pdf_path: str,
        pdf_bytes: bytes = None,
        first_page: int = None,
        last_page: int = None,
        size: tuple[int, int] = None,
    ) -> None:
        """
        :param pdf_path: pdf文件路径
        :param pdf_bytes: pdf文件字节流 (优先级高于pdf_path)
        :param first_page: 开始页码(包含，从1开始)
        :param last_page: 结束页码(包含，从1开始)
        :param size: 图片大小
        """
        self.pdf_path = pdf_path
        self.pdf_bytes = pdf_bytes
        self.first_page = first_page
        self.last_page = last_page
        self.size = size
        self.images = None
        self.total = None
        self.current_draw_page = -1
        self.draw = None

        if not os.path.exists(self.pdf_path):
            raise Exception("file not exists")

        self.pdf2image()

    def pdf2image(self):
        log.info("pdf2image start")
        if self.pdf_path:
            self.images = convert_from_path(
                pdf_path=self.pdf_path,
                first_page=self.first_page,
                last_page=self.last_page,
                size=self.size,
            )
            self.total = len(self.images)
        elif self.pdf_bytes:
            self.images = convert_from_bytes(
                pdf_bytes=self.pdf_bytes,
                first_page=self.first_page,
                last_page=self.last_page,
                size=self.size,
            )
            self.total = len(self.images)
        else:
            raise Exception("pdf_path and pdf_bytes are both empty!")
        log.info("pdf2image end")

    def get_draw(self, page_number: int):
        if self.current_draw_page == page_number:
            return self.draw
        else:
            self.current_draw_page = page_number
            self.draw = ImageDraw.Draw(self.images[self.current_draw_page - 1])
            return self.draw

    def save(self, page_number: int, out_path: str):
        if page_number < 1 or page_number > self.total:
            raise Exception(f"page_number is wrong! page_number is between 1 and {self.total}")
        if not out_path:
            raise Exception("out_path is empty!")
        if not os.path.exists(os.path.dirname(out_path)):
            os.makedirs(os.path.dirname(out_path))

        self.images[page_number - 1].save(out_path)

    def draw_rectangle(
        self, page_number: int, xy: tuple[float, float, float, float], line_color="red"
    ):
        draw = self.get_draw(page_number)
        draw.rectangle(xy, fill=None, outline=line_color)

    def draw_line(self, page_number: int, xy: tuple[float, float, float, float], line_color="red"):
        draw = self.get_draw(page_number)
        draw.line(xy=xy, fill=line_color)

    def draw_arc(
        self,
        page_number: int,
        xy: tuple[float, float, float, float],
        start: int,
        end: int,
        line_color="red",
    ):
        draw = self.get_draw(page_number)
        draw.arc(xy, start=start, end=end, fill=line_color)

    def get_images(self):
        return self.images

    def width(self):
        return self.images[0].width

    def height(self):
        return self.images[0].height

    def size_(self):
        return (self.width(), self.height())
        # return (self.images[0].width, self.images[0].height)


if __name__ == "__main__":
    """test"""

    app = PdfToImage(pdf_path="./pdf/test1.pdf")
    app.save(out_path="./tmp.jpg", page_number=10)
    app.draw_line(10, (0, 0, 300, 300), "cyan")
    app.draw_rectangle(10, (0, 0, 300, 300))
    app.draw_arc(10, (0, 0, 300, 300), 20, 180, "yellow")
    app.save(10, "./tmp2.jpg")
