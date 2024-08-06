import pymupdf  # PyMuPDF 包的一部分
from pymupdf import Document, Page, Rect
from pdfutils.WkPdfToImage import PdfToImage
import uuid

# file_path = "./pdf/商飞/后缘口盖结构设计规范.pdf"
# file_path = "./tmp.pdf"
# doc = pymupdf.open(file_path)

# text = ""
# all_text = []
# for page in doc:
#     # res = page.get_textpage().extractBLOCKS()
#     res = page.get_textpage().extractText(True)
#     print(res)

# exit(0)
# exit(0)

# 打开PDF文件
pdf_document = "./pdf/商飞/后缘口盖结构设计规范.pdf"
# doc = pymupdf.open(pdf_document)

# 提取表格数据
table_data = []

# for page_index in range(len(doc)):
#     page = doc[page_index]  # get the page
#     tabs = page.find_tables()  # get all tables on the page
#     print(dir(tabs))
#     print(tabs.tables)
#     if tabs.tables:
#         print(len(tabs.tables))
#         print(tabs.tables[0].extract())
#         table_data.append(tabs.tables[0].extract())
#         print(dir(tabs.tables[0]))
#         break
#     # print(f"{len(tabs.tables)} found on {page}") # display number of found tables


#     # if tabs.tables:  # at least one table found?
#     # pprint(tabs[0].extract())  # print content of first table
# print(table_data)
def remove_header_footer(page: Page, header_height_=2, footer_height_=2) -> Rect:
    """
    :param page: pymupdf.Page
    :param header_height: 页眉高度 百分比
    :param footer_height: 页脚高度 百分比
    :return: 裁剪后的页面大小
    """
    page_width = page.rect.width
    page_height = page.rect.height
    header_height = page_height * header_height_ / 100
    footer_height = page_height * footer_height_ / 100
    return Rect(0, header_height, page_width, page_height - footer_height)
    # return Rect(0, 0, page_width, page_height)


file_path = "./pdf/商飞/后缘口盖结构设计规范.pdf"
# file_path = "./pdf/教科书/数据库系统概论.pdf"
# file_path = "./tmp.pdf"
output_path = "./tmp.pdf"
# import pymupdf

# doc = pymupdf.open(file_path)  # open document
# page = doc[0]  # get the 1st page of the document
# page.set_cropbox(pymupdf.Rect(100, 100, 400, 400))  # set a cropbox for the page
# text = page.get_text()
# print(text)
# doc.save("cropped-page-1.pdf")

""" doc = pymupdf.open(file_path)
filtered_text = ""
for page in doc:
    image_list = page.get_images(full=True)
    for img in image_list:
        print(img)
        xref = img[0]
        print(xref)
        if not img[7].startswith("Im"):
            continue
        img_rect = page.get_image_bbox(img[7])
        print(img_rect)
        # 获取页面的文本块
        # print(page.get_text("dict"))
        text_blocks = page.get_text("dict")["blocks"]
# 输出过滤后的文字
print(filtered_text)

exit(0) """
# 打开PDF文件
doc = pymupdf.open(file_path)

text = ""
all_text = []
for page in doc:
    # res = page.get_textpage().extractBLOCKS()
    # print(res)
    # exit(0)

    image_list = page.get_images(full=False)

    # page.get_texttrace

    for img in image_list:
        print(img)
        xref = img[0]
        print(xref)
        if not img[7].startswith("Im"):
            continue
        img_rect = page.get_image_bbox(img[7])
        print(img_rect)
        print(page.rect)
        # 可以直接利用pymupdf直接保存图片
        pix = page.get_pixmap(clip=img_rect)
        pix.save(f"./images/page_{page.number}_{str(uuid.uuid4()).replace('-', '_')}.jpg")
        # exit(0)
        # 删除图片
        page.delete_image(xref)
        text_page = page.get_text("dict")
        # print(text_page)
        new_img_rect = pymupdf.Rect(
            (
                img_rect.x0 - 5,
                img_rect.y0 - 5,
                img_rect.x1 + 5,
                img_rect.y1 + 5,
            )
        )
        page.add_redact_annot(new_img_rect)

        # 删除文字
        # for block in text_page["blocks"]:
        #     if block["type"] == 0:  # 文本块
        #         block_rect = pymupdf.Rect(block["bbox"])
        #         if img_rect.intersects(block_rect):
        #             page.add_redact_annot(block_rect)
        #             # page.draw_rect(block_rect, color=(1, 1, 1), fill=(1, 1, 1))
        page.apply_redactions()
        # # 删除形状
        # shapes = page.get_drawings()
        # for shape in shapes:
        #     for item in shape["items"]:
        #         if item[0] == "l":  # 线条
        #             # print(item)
        #             line_rect = pymupdf.Rect(
        #                 (
        #                     min(item[1][0], item[2][0]),
        #                     min(item[1][1], item[2][1]),
        #                     max(item[1][0], item[2][0]),
        #                     max(item[1][1], item[2][1]),
        #                 )
        #             )
        #             # print(line_rect)
        #             # exit(0)
        #             if img_rect.intersects(line_rect):
        #                 page.draw_rect(line_rect, color=(1, 1, 1), fill=(1, 1, 1))

        # 最后在图片的位置插入文本
        page.insert_textbox(img_rect, f"222222222222222", fontsize=12, color=(0, 0, 0))
        # exit(0)
        # 在图片位置添加标注信息
        # annot = page.add_text_annot((img_rect.x0, img_rect.y0), "12222222222222222222")
        # annot.update()
        """
        text_page = page.get_text("dict")

        # 提取所有文本块并按照坐标排序
        text_blocks = []

        for block in text_page["blocks"]:
            if block["type"] == 0:  # 文本块
                block_rect = pymupdf.Rect(block["bbox"])
                text_blocks.append(
                    (block_rect.y0, block_rect.x0, block["lines"][0]["spans"][0]["text"])
                )

        # 按照 y 坐标和 x 坐标排序
        text_blocks.sort(key=lambda x: (x[0], x[1]))

        # 提取排序后的文本
        page_text = "\n".join([text[2] for text in text_blocks])
        all_text.append(page_text)
        """
        all_text.append(page.get_textbox(remove_header_footer(page, 9, 2)))
text = "\n".join(all_text)

# 保存修改后的PDF文件
doc.save(output_path)
doc.close()

with open("./output.txt", "w", encoding="utf-8") as f:
    f.write(text)
exit(0)


exit(0)
file_path = "./pdf/联想/联想全球差旅政策.pdf"
with pymupdf.open(file_path) as pdf:
    page_nums = pdf.page_count
    print(f"共{page_nums}页")
    text = ""
    idx = 0
    app = PdfToImage(pdf_path=file_path, size=(pdf[0].rect.width, pdf[0].rect.height))
    for page in pdf:
        idx += 1
        print(f"正在处理第{idx}页")
        images = page.get_image_info()  # 获得页面中的所有图片
        print(images)
        print(page.rect)
        # page.get_image_bbox()
        # print(page.get_image_bbox())

        rect = remove_header_footer(page, 9, 2)
        text += page.get_textbox(rect)
        # text += page.get_text()

        app.draw_rectangle(page_number=idx, xy=(rect.x0, rect.y0, rect.x1, rect.y1))
        for image in images:
            print(image)
            app.draw_rectangle(page_number=idx, xy=image.get("bbox"))
        app.save(idx, f"./images/{idx}.png")
        # exit(0)
        # print(page.first_widget)
        # print(page.first_annot)
        # print(page.first_link)
        # for data in page.annots():
        #     print(data)
        # for data in page.widgets():
        #     print(data)
        # app.draw_rectangle(page_number=idx, xy=(first_widget_rect.x0, first_widget_rect.y0, first_widget_rect.x1, first_widget_rect.y1))
    with open("./output.txt", "w", encoding="utf-8") as f:
        f.write(text)
        # exit(0)
        # print("------------")
    # for page in pdf.pages:
    #     page_text = ""
    #     if page.page_number < self.rule.start_page:
    #         continue
    #     printo(f"正在处理第{page.page_number}页")
    #     # 文本提取
    #     current_page_text = page.extract_text()
    #     ######## 表格提取 ########
    #     name_url_dict = self.extract_images(
    #         page, type="table", name_rule=self.rule.get_match_table_names()
    #     )
    #     page_text = self.insert_image_into_text(name_url_dict, current_page_text) + "\n"
    #     ######## 图片提取 #########
    #     name_url_dict = self.extract_images(
    #         page, type="image", name_rule=self.rule.get_match_image_names()
    #     )

    #     page_text = self.insert_image_into_text(name_url_dict, current_page_text) + "\n"
    #     text += self.add_fake_page_number(page_text, page.page_number)
