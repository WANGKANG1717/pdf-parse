# -*- coding: utf-8 -*-
# @Date     : 2024-05-22 13:22:06
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkBaseClass.py
# @Brief    : 基类
# Copyright 2024 WANGKANG, All Rights Reserved.
from pdfutils.WkRegularRules import RegularRules
from pdfutils.WkLog_new import log
import os


class BaseClass:
    DEFAULT_PATH = "./tmp"
    DEFAULT_FILE_NAME = "unknown.pdf"

    def __init__(
        self,
        file_path: str = None,
        text: str = None,
        rule: RegularRules = None,
        file_name: str = None,  # 可以不指定文件名，默认使用文件路径的文件名
        out_path=None,  # 输出目录
        need_rule=True,  # 是否需要正则规则
        rules: list[RegularRules] = None,  # 正则规则组 最优正则匹配算法需要用
        debug=False,
        **kwargs,
    ):
        """
        !!! warning: debug参数将在后续版本移除，改为通过log的输出等级控制输出信息粒度 !!!

        带*参数为所有类都需要提供的，其中file_path和text必须提供一个 rule为正则规则，所有类必须提供
        :param file_path: * 输入文件路径 当text为空时，必须给定file_path，作为解析文件
        :param text: * 输入文本 当file_path为空时 必须给定text，作为解析内容
        :param rule: * 正则规则
        :param file_name: 文件名
        :param out_path: 信息输出目录 如果开启debug模式则必须要提供，用于输出一些debug信息，以及输出提取信息
        :param debug: 是否开启调试模式
        :param kwargs: 其他参数
        """
        self.file_path = file_path
        self.text = text
        self.rule = rule
        self.file_name = file_name
        self.out_path = out_path
        self.debug = debug
        self.show_detail = False
        self.need_rule = need_rule
        self.rules = rules
        self.kwargs = kwargs

        if not self.file_path and not self.text:
            log.error("file_path and text cannot be None at the same time")
            raise ValueError("file_path and text cannot be None at the same time")

        if self.file_path and self.text:
            log.error("file_path and text cannot be both given")
            raise ValueError("file_path and text cannot be both given")

        if self.file_path and not os.path.exists(self.file_path):
            log.error("file is not exist")
            raise ValueError("file is not exist")

        if self.need_rule and not self.rule:
            log.error("rule cannot be None")
            raise ValueError("rule cannot be None")

        self.dir_path = os.path.dirname(self.file_path) if self.file_path else self.DEFAULT_PATH
        if not self.file_name:
            self.file_name = (
                os.path.basename(self.file_path) if self.file_path else self.DEFAULT_FILE_NAME
            )
        self.file_name_without_suffix = os.path.splitext(self.file_name)[0]

        if not self.out_path:
            log.warning("out_path will be set to default path:./tmp")
            self.out_path = self.DEFAULT_PATH

        self.verify_or_make_dir(self.dir_path)
        self.verify_or_make_dir(self.out_path)

        if self.show_detail:
            print("file_name:", self.file_name)
            print("file_name_without_suffix:", self.file_name_without_suffix)
            print("dir_path:", self.dir_path)

    def run(self):
        """需要重写"""
        pass

    def verify_or_make_dir(self, path: str):
        if not path:
            return
        if not os.path.exists(path):
            os.makedirs(path)

    def __str__(self) -> str:
        return f"BaseClass(file_path={self.file_path}, text={self.text}, rule={self.rule.get_rule_name()}, file_name={self.file_name}, out_path={self.out_path}, debug={self.debug}, kwargs={self.kwargs})"
