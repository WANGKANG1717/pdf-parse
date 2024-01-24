import os
from utils.WkPdfToText import PdfToText


def run_in_dir():
    root_dir = "./pdf2/"
    out_text_dir = "./pdf_out2/"
    # image_debugger_dir = "./extract_image/"
    # table_debugger_dir = "./extract_table/"
    file_names = os.listdir(root_dir)
    for file_name in file_names:
        app = PdfToText(
            os.path.join(root_dir, file_name),
            os.path.join(out_text_dir, f"{file_name.removesuffix('.pdf')}.txt"),
            # table_debugger_dir,
            # image_debugger_dir,
        )
        app.run()


def run_in_file():
    app = PdfToText(
        "./pdf2/后缘口盖结构设计规范.pdf",
        "./pdf2/text/后缘口盖结构设计规范.txt",
        "./pdf2/extract_table/",
        "./pdf2/extract_image/",
    )
    app.run()


if __name__ == "__main__":
    # run_in_dir()
    run_in_file()
