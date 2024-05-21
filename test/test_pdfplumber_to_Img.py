# import sys
# import pdfplumber

# pdf = pdfplumber.open("./pdf/商飞/JY结构通用设计要求.pdf")
# for page in pdf.pages:
#     res = page.to_csv()
#     with open("./res.csv", "w", encoding="utf-8") as f:
#         f.write(res)
#     sys.exit(0)

from pdfminer.high_level import extract_pages
from pdfutils.WkPdfToImage import PdfToImage

file_path = "./pdf/教科书/八年级上册物理.pdf"
pages = extract_pages(pdf_file=file_path)  # 这里的页码从0开始 <, page_numbers=[0]>


for idx, page in enumerate(pages):
    print(page.bbox)
    pdfToImage = PdfToImage(
        pdf_path=file_path, first_page=None, last_page=None, size=(page.width, page.height)
    )
    # pdfToImage.draw_rectangle(1, (0, 0, 100, 200))  # 画出元素的矩形
    # pdfToImage.save(page_number=1, out_path="./res.png")
    for element in page:
        print(element)
        pdfToImage.draw_rectangle(  # 真就日了狗了，需要这样才能正确绘图
            idx + 1,
            (
                element.bbox[0],
                page.height - element.bbox[3],
                element.bbox[2],
                page.height - element.bbox[1],
            ),
        )  # 画出元素的矩形
    pdfToImage.save(page_number=idx + 1, out_path=f"./tmp/res{idx + 1}.png")
