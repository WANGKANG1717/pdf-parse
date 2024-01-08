import os
from utils.WkPdfToText import PdfToText


if __name__ == "__main__":
    root_dir = "./pdf/pdf_tmp/"
    out_text_dir = "./pdf_out_pdfplumber/"
    image_debugger_dir = "./extract_image/"
    table_debugger_dir = "./extract_table/"
    file_names = os.listdir(root_dir)
    for file_name in file_names:
        app = PdfToText(
            os.path.join(root_dir, file_name),
            os.path.join(out_text_dir, f"{file_name.removesuffix('.pdf')}.txt"),
            table_debugger_dir,
            image_debugger_dir,
        )
        app.run()
