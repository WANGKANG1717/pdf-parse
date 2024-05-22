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
    def __init__(
        self,
        file_path: str = None,
        text: str = None,
        rule: RegularRules = None,
        out_path=None,  # 输出目录
        debug=False,
        **kwargs,
    ):
        self.file_path = file_path
        self.text = text
        self.rule = rule
        self.debug = debug
        self.out_path = out_path
        self.kwargs = kwargs

        if not self.file_path and not self.text:
            log.error("file_path and text cannot be None at the same time")
            raise ValueError("file_path and text cannot be None at the same time")

        if self.file_path and self.text:
            log.warn("The file specified by the file_path will not be read when text is not None")

        if not self.rule:
            log.error("rule cannot be None")
            raise ValueError("rule cannot be None")

        if self.file_path and not os.path.exists(self.file_path):
            log.error("file is not exist")
            raise ValueError("file is not exist")

        self.dir_path = os.path.dirname(self.file_path) if self.file_path else "./tmp"
        self.file_name = os.path.basename(self.file_path) if self.file_path else "unknown.pdf"
        self.file_name_without_suffix = os.path.splitext(self.file_name)[0]

        self.verify_or_make_dir(self.dir_path)
        self.verify_or_make_dir(self.out_path)

        print(self.file_name)
        print(self.file_name_without_suffix)
        print(self.dir_path)

    def run(self):
        pass

    def verify_or_make_dir(self, path: str):
        if not path:
            return
        if not os.path.exists(path):
            os.makedirs(path)

    def __str__(self) -> str:
        return f"BaseClass(file_path={self.file_path}, text={self.text}, rule={self.rule.get_rule_name()}, out_path={self.out_path}, debug={self.debug}, kwargs={self.kwargs})"
