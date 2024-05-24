import pymupdf
from pdfutils.WkRegularRules import RegularRules
from pdfutils.WkFormatText import FormatText
from pdfutils.WkBaseClass import BaseClass
import re
from pdfutils.WkLog_new import log
import os

""" 
2024/05/24 22:04:17
# todo
1. 必须秉持绝不重复造轮子的思想，也就是说不可能因为现有的pdf解析工具效果不好就去自己写一个
2. 必须充分利用现有的pdf解析工具
3. 必须要保证性能

下面是4.0版本的设计思路，具体什么时候实现，等我有心情了再说
1. 抛弃pdfminer，转投pymypdf
2. SelectBestRegularRules将成为整个pdfutils包中最终要的类，其需要承担以下作用
    1. 选择最优正则规则
    2. 在选择最优规则的同时，还需要顺便识别pdf的类型[ocr、normal]，同时还需要提取pdf中的source_text及format_text
3. 重构图片和表格提取算法，将之与文本提取分离，做到更好维护
4. 本来打算将debug参数移除的，但是发现对于开发来说还是很有必要的，于是还是保留着吧（也有可能是如果一一去除，有点麻烦）
5. 4.0pdf解析包的流程
    1. 最优正则选择算法 -> 最优正则、text、format_text、source_text、pdf_type
    2. 图片和表格提取算法 -> 图片、表格
    3. 文本解析算法 -> content_tree
    关键组件：正则配置类，config文件
    为了方便后人使用，需要优化提取一类pdf正则的流程
6. log类感觉有必要进行重构一下了，等我有时间再说吧
7. 后面想到在加吧

"""


class SelectBestRegularRules(BaseClass):
    MinTextNumPerPage = 10  # 最小的文本页数 用来判断pdf类型

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.page_nums = 0
        self.pdf_type = None
        self.format_text = None
        self.source_text = None
        self.kwargs = kwargs

        if not self.rules:
            log.error("No rules provided")
            raise ValueError("No rules provided")

    def pdf_to_text_normal(self, file_path) -> str:
        doc = pymupdf.open(file_path)
        self.page_nums = doc.page_count
        log.info(f"pdf page nums: {self.page_nums}")

        text = ""
        for page in doc:
            text += page.get_text()
        return text

    def pdf_to_text_by_ocr(self, file_path) -> str:
        from pdfutils.WkPdfToTextByOcr import PdfToTextByOcr

        text = PdfToTextByOcr(file_path=file_path, debug=self.debug, need_rule=False).run()
        return text

    def get_source_text(self):
        """
        为了节省io开销，仅仅使用一次读取搞定文本的问题
        """
        log.info("自动识别pdf类型中。。。。")
        text = self.pdf_to_text_normal(self.file_path)
        if (
            text.strip().replace(" ", "") == ""
            or len(text.strip().replace(" ", "")) < self.MinTextNumPerPage * self.page_nums
        ):
            log.info("自动识别pdf类型为ocr")
            text = self.pdf_to_text_by_ocr(self.file_path)
        else:
            log.info("自动识别pdf类型为normal")
        return text

    def get_format_text(self, text: str, rule: RegularRules):
        return FormatText(text=text, rule=rule, **self.kwargs).run()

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

    def remove_right_zeros(self, arr):
        """
        用来移除右边的0
        """
        right = len(arr) - 1
        while right >= 0 and arr[right] == 0:
            right -= 1
        return arr[: right + 1]

    def remove_both_sides_zeros(self, arr):
        """
        用来移除两边的0
        """
        right = len(arr) - 1
        while right >= 0 and arr[right] == 0:
            right -= 1
        left = 0
        while left < len(arr) and arr[left] == 0:
            left += 1
        return arr[left : right + 1]

    def run(self) -> RegularRules:
        self.source_text = self.get_source_text()

        match_res_list: list[dict] = []
        for idx, rule in enumerate(self.rules):
            log.debug(rule.get_rule_name())
            if self.debug:
                with open(
                    os.path.join(self.out_path, f"{self.file_name_without_suffix}_source_text.txt"),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(self.source_text)
            text_format = self.get_format_text(self.source_text, rule)

            if self.debug:
                with open(
                    os.path.join(
                        self.out_path,
                        f"{self.file_name_without_suffix}_format_{rule.get_rule_name()}.txt",
                    ),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(text_format)

            res_match_titles = self.get_match_title_res(text_format, rule)
            res_match_titles = self.remove_right_zeros(res_match_titles)
            res_level = len(self.remove_both_sides_zeros(res_match_titles))
            res_match_image_names = self.get_match_image_names(text_format, rule)
            res_match_table_names = self.get_match_table_names(text_format, rule)

            match_res_list.append(
                {
                    "rule_idx": idx,
                    "rule_name": rule.get_rule_name(),
                    "res_level": res_level,
                    "match_titles": res_match_titles,
                    "match_image_names": res_match_image_names,
                    "match_table_names": res_match_table_names,
                }
            )

        log.debug(f"{match_res_list}")
        best_rule = max(
            match_res_list,
            key=lambda x: [
                x["res_level"],
                x["match_titles"],
                x["match_image_names"],
                x["match_table_names"],
            ],
        )
        if self.debug:
            for res in match_res_list:
                print(res)
        log.info(f"Best rule: {best_rule}")

        return self.rules[best_rule.get("rule_idx")]
