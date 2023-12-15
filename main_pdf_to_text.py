import os
from utils.WkPdfToText import PdfToText


if __name__ == "__main__":
    root_dir = "./pdf/"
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

    # print(os.path.exists("./pdf/test1.pdf"))
    # print(os.path.isfile("./pdf/test1.pdf"))
    # print(os.path.isfile("./pdf/"))
    # print(os.path.basename("./pdf/test1.pdf"))
    # print(os.path.dirname(image_debugger_dir))
    # def get_random_str_num_of_n(n):
    #     res = ""
    #     for i in range(n):
    #         res += str(random.randint(0, 9))
    #     return res

    # for i in range(100):
    #     print(get_random_str_num_of_n(5))
