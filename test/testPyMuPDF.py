# import fitz  # imports the pymupdf library

# doc = fitz.open("./pdf/test2.pdf")  # open a document
# for page in doc:  # iterate the document pages
#     text = page.get_text()  # get plain text encoded as UTF-8
#     print(text)

import pymupdf

doc = pymupdf.open("./pdf/商飞/后缘口盖结构设计规范.pdf")  # open a document

print(doc.page_count)
