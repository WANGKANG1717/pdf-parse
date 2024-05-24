from pdfutils.WkSelectBestRegularRules import SelectBestRegularRules
from pdfutils.WkConfig import REGULAR_RULES

if __name__ == "__main__":
    # pdf_path = "./pdf/商飞/后缘口盖结构设计规范.pdf"
    pdf_path = "./pdf/教科书/八年级上册物理.pdf"
    # pdf_path = "./pdf/联想/联想全球差旅政策.pdf"
    # pdf_path = "./pdf/联想/联想智慧教育技术白皮书.pdf"
    best_rule = SelectBestRegularRules(
        file_path=pdf_path, need_rule=False, rules=REGULAR_RULES, debug=True
    ).run()
    print(best_rule)
    # x = [1, 2, 3, 4]
    # y = [1, 2, 3, 3]
    # print(x > y)
