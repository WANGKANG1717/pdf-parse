import pymupdf
from pdfutils.WkConfig import REGULAR_RULES
from pdfutils.WkRegularRules import RegularRules
from pdfutils.WkFormatText import FormatText
import re
from pdfutils.WkLog_new import log
import os


class SelectBestRegularRules:
    def __init__(self, pdf_path, rules: list[RegularRules] = REGULAR_RULES, debug=False):
        self.pdf_path = pdf_path
        self.rules = rules
        self.source_text = ""
        self.debug = debug
        self.pdf_name = os.path.basename(pdf_path)
        self.pdf_name_no_ext = os.path.splitext(self.pdf_name)[0]
        self.dir_name = os.path.dirname(pdf_path)

    def get_source_text(self):
        doc = pymupdf.open(self.pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        return text

    def get_format_text(self, text: str, rule: RegularRules):
        return FormatText(rule, debug=self.debug).run(text=text)

    def get_match_title_res(self, text: str, rule: RegularRules):
        nums = []
        MATCH_TITLES = rule.get_match_titles()
        for match_title in MATCH_TITLES:
            num = len(re.findall(match_title, text, re.M))
            nums.append(num)
        return nums

    def get_match_image_names(self, text: str, rule: RegularRules):
        total_num = 0
        MATCH_IMAGE_NAMES = rule.get_match_image_names()
        for match_image_name in MATCH_IMAGE_NAMES:
            total_num += len(re.findall(match_image_name, text, re.M))
        return total_num

    def get_match_table_names(self, text: str, rule: RegularRules):
        total_num = 0
        MATCH_TABLE_NAMES = rule.get_match_table_names()
        for match_table_name in MATCH_TABLE_NAMES:
            total_num += len(re.findall(match_table_name, text, re.M))
        return total_num

    def remove_trailing_zeros(self, arr):
        index = len(arr) - 1
        while index >= 0 and arr[index] == 0:
            index -= 1
        return arr[: index + 1]

    def run(self, debug_out_path="./tmp"):
        if not os.path.exists(debug_out_path):
            os.makedirs(debug_out_path)

        self.source_text = self.get_source_text()
        if self.debug:
            with open(
                os.path.join(debug_out_path, f"{self.pdf_name_no_ext}_source_text.txt"),
                "w",
                encoding="utf-8",
            ) as f:
                f.write(self.source_text)
        match_res_list: list[dict] = []
        for idx, rule in enumerate(self.rules):
            print(rule.get_rule_name())
            text_format = self.get_format_text(self.source_text, rule)

            if self.debug:
                with open(
                    os.path.join(
                        debug_out_path, f"{self.pdf_name_no_ext}_format_{rule.get_rule_name()}.txt"
                    ),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(text_format)

            res_match_titles = self.get_match_title_res(text_format, rule)
            res_match_titles = self.remove_trailing_zeros(res_match_titles)
            res_match_image_names = self.get_match_image_names(text_format, rule)
            res_match_table_names = self.get_match_table_names(text_format, rule)

            match_res_list.append(
                {
                    "rule_idx": idx,
                    "rule_name": rule.get_rule_name(),
                    "match_titles": res_match_titles,
                    "match_image_names": res_match_image_names,
                    "match_table_names": res_match_table_names,
                }
            )

        log.debug(f"{match_res_list}")
        best_rule = max(
            match_res_list,
            key=lambda x: [
                len(x["match_titles"]),
                x["match_titles"],
                x["match_image_names"],
                x["match_table_names"],
            ],
        )
        log.info(f"Best rule is {best_rule['rule_name']}")

        return best_rule


[
    {
        "rule_idx": 0,
        "rule_name": "商飞正则规则",
        "match_titles": [22, 22, 1],
        "match_image_names": 20,
        "match_table_names": 3,
    },
    {
        "rule_idx": 1,
        "rule_name": "联想正则规则1",
        "match_titles": [0, 44, 1],
        "match_image_names": 0,
        "match_table_names": 0,
    },
    {
        "rule_idx": 2,
        "rule_name": "联想正则规则2",
        "match_titles": [0, 44, 1],
        "match_image_names": 0,
        "match_table_names": 0,
    },
    {
        "rule_idx": 3,
        "rule_name": "八年集上册物理",
        "match_titles": [],
        "match_image_names": 0,
        "match_table_names": 0,
    },
    {
        "rule_idx": 4,
        "rule_name": "数据库系统概论",
        "match_titles": [0, 44, 1],
        "match_image_names": 0,
        "match_table_names": 0,
    },
    {
        "rule_idx": 5,
        "rule_name": "软件工程",
        "match_titles": [0, 44, 1],
        "match_image_names": 0,
        "match_table_names": 0,
    },
]
