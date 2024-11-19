import pymupdf
from pymupdf import Document, Page

path = r"pdf\机体标准规范10份\CDS5605_A_民用飞机中央翼与机身连接设计规范.pdf"
pdf: Document = pymupdf.open(filename=path)

for page in pdf.pages():
    text_blocks = page.get_text()
    print(text_blocks)
    # exit(0)
