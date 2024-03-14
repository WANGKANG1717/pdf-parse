import os
from pdfutils.WkPdfToText import PdfToText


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
        "./pdf/教科书/六年级道德与政治.pdf",
        "./pdf/教科书/六年级道德与政治/extract_table/",
        "./pdf/教科书/六年级道德与政治/extract_image/",
        debug=True,
    )
    app.run(out_text_path="./pdf/教科书/六年级道德与政治.txt")
    # app = PdfToText(
    #     "./pdf/教科书/八年级上册物理.pdf",
    #     "./pdf/教科书/八年级上册物理/extract_table/",
    #     "./pdf/教科书/八年级上册物理/extract_image/",
    # )
    # app.run(out_text_path="./pdf/教科书/八年级上册物理.txt")


if __name__ == "__main__":
    # run_in_dir()
    run_in_file()
