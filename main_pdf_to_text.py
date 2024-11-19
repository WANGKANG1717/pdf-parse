import os
from pdfutils.WkPdfToText import PdfToText
from pdfutils.WkConfig import *


def run_in_dir():
    root_dir = "./pdf/联想/"
    out_text_dir = "./pdf_out/联想/"
    # image_debugger_dir = "./extract_image/"
    # table_debugger_dir = "./extract_table/"
    file_names = os.listdir(root_dir)
    print(file_names)

    for file_name in file_names:
        file_path = os.path.join(root_dir, file_name)
        print(file_path)
        app = PdfToText(
            file_path=file_path,
            # table_debugger_dir,
            # image_debugger_dir,
        )
        app.run(
            os.path.join(out_text_dir, f"{file_name.removesuffix('.pdf')}.txt"),
        )


def run_in_file():
    dir_name = "商飞"
    file_name = "结构机加件设计要求.pdf"
    # file_name = "机翼结构通用设计要求-水印.pdf"
    # file_name = "后缘口盖结构设计规范.pdf"
    # dir_name = "扫描件"
    # file_name = "浙江省人民政府文件.pdf"
    # file_name = "系统支架结构设计规范.pdf"
    # dir_name = "教科书"
    # file_name = "软件工程 (李爱萍 崔冬华 李东生) (Z-Library)(OCR).pdf"
    # file_name = "数据库系统概论（第5版） (王珊 萨师煊) (Z-Library)(OCR).pdf"
    app = PdfToText(
        file_path=f"./pdf/{dir_name}/{file_name}",
        rule=regular_rules_for_商飞,
        # out_path="./pdf_out2",
        debug=True,
    )
    text = app.run()
    with open("./output2.txt", "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    # run_in_dir()
    run_in_file()
