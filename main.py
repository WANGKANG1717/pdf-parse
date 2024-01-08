import os
from utils.WkPdfToText import PdfToText
from utils.WkParseText import ParseText

pdf_path = "./pdf/test3.pdf"
out_path = "./out/test3.txt"
cache_path = "./out/tmp.txt"
cache_json_path = "./out/tmp.json"


if not os.path.exists("./out"):
    os.mkdir("./out")


# test3
regular_rules_for_titles = [
    r"(第.+章 .+|参考文献|一般法律告知|权利声明)",  # 汉字、字母、数字
    r"(^[0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
    r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",
]
match_page_header = r"(-[\d]+-|联想智慧教育技术白皮书)"
# match_parse_start_tag = None
match_parse_start_tag = r"(^第一章 智慧教育技术的发展背景$)"


def main(pdf_path, out_path):
    pass
    app1 = PdfToText(file_path=pdf_path, out_text_path=cache_path)
    app1.run()

    app2 = ParseText(
        cache_path,
        regular_rules_for_titles,
        match_page_header,
        match_parse_start_tag,
    )
    app2.parseText()
    app2.save_content_tree(cache_json_path)
    unit_texts = app2.get_unit_texts_from_content_tree()
    with open(
        out_path,
        "w",
        encoding="utf-8",
    ) as f:
        f.write("\n".join(unit_texts))


if __name__ == "__main__":
    pass

    main(pdf_path, out_path)
