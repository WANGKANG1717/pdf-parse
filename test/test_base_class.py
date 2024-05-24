from pdfutils.WkConfig import *
from pdfutils.WkBaseClass import *

if __name__ == "__main__":
    app = BaseClass(
        file_path="./pdf/商飞/后缘口盖结构设计规范.pdf",
        text="",
        rule=regular_rules_for_商飞,
        file_name="1231123.podf",
        out_path="",
        debug=True,
        extract_table_dir=None,
        extract_image_dir=None,
    )
    print(app)
