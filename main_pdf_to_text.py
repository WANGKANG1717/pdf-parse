import os
from pdfutils.WkPdfToText import PdfToText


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
    file_name = "后缘口盖结构设计规范.pdf"
    app = PdfToText(
        f"./pdf/{dir_name}/{file_name}",
        # "./pdf/教科书/六年级道德与政治/extract_table/",
        extract_image_dir=f"./pdf_out/{dir_name}/{file_name.removesuffix('.pdf')}/extract_image/",
        extract_table_dir=f"./pdf_out/{dir_name}/{file_name.removesuffix('.pdf')}/extract_table/",
        debug=True,
    )
    app.run(out_text_path=f"./pdf_out/{dir_name}/{file_name.removesuffix('.pdf')}.txt")


if __name__ == "__main__":
    # run_in_dir()
    run_in_file()
