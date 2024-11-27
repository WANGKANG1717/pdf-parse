import os
from pdfutils.WkPdfToText import PdfToText
from pdfutils.WkConfig import *


def run_in_dir():
    root_dir = "./pdf/联想/"
    out_text_dir = "./pdf_out/联想/"
    file_names = os.listdir(root_dir)
    print(file_names)

    for file_name in file_names:
        file_path = os.path.join(root_dir, file_name)
        print(file_path)
        app = PdfToText(
            file_path=file_path,
        )
        app.run(
            os.path.join(out_text_dir, f"{file_name.removesuffix('.pdf')}.txt"),
        )


def run_in_file():
    app = PdfToText(
        file_path=f"./pdf/商飞/吊挂连接结构静强度分析方法.pdf",
        need_rule = False,
        debug=True,
        out_path="tmp_out"
    )
    text = app.run()
    with open("./output2.txt", "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    # run_in_dir()
    run_in_file()
