import fitz  # PyMuPDF 包的一部分

# 打开PDF文件
pdf_document = "./pdf/商飞/后缘口盖结构设计规范.pdf"
doc = fitz.open(pdf_document)

# 提取表格数据
table_data = []

for page_index in range(len(doc)):
    page = doc[page_index]  # get the page
    tabs = page.find_tables()  # get all tables on the page
    print(dir(tabs))
    print(tabs.tables)
    if tabs.tables:
        print(len(tabs.tables))
        print(tabs.tables[0].extract())
        table_data.append(tabs.tables[0].extract())
        print(dir(tabs.tables[0]))
        break
    # print(f"{len(tabs.tables)} found on {page}") # display number of found tables

    # if tabs.tables:  # at least one table found?
    # pprint(tabs[0].extract())  # print content of first table
print(table_data)
