# -*- coding: utf-8 -*-
# @Date     : 2024-03-09 08:29:47
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkFormatText.py
# @Brief    : 用于格式化文本，清楚文本中的无用信息
# Copyright 2024 WANGKANG, All Rights Reserved.
import os
import re
from pdfutils.WkLog_new import log
from pdfutils.WkBaseClass import BaseClass
from pdfutils.WkConfig import FAKE_URL


class FormatText(BaseClass):
    def __init__(self, **kwargs):
        """
        参数请查阅BaseClass
        """
        super().__init__(**kwargs)

    def run(self) -> str:
        """
        :return: 格式化后的文本
        """
        if not self.text:
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    self.text = f.read()
            except Exception as e:
                log.error(f"读取文件失败: {e}")
                raise Exception(f"读取文件失败: {e}")

        text = self.text
        text = self.format(text)

        if self.debug:
            self.save_text(text, os.path.join(self.out_path, self.file_name_without_suffix + "_format.txt"))

        text = self.setImageUrl(text)
        text = self.remove_blank(text)
        text = self.fix_title(text)
        text = self.remove_blank(text)
        return text

    def format(self, text: str):
        """
        格式化文本
        """
        REGULAR_RULES = self.rule.get_match_fix_rules()
        for rule in REGULAR_RULES:
            try:
                text = re.sub(rule["before"], rule["after"], text, flags=rule.get("flags") if rule.get("flags") else re.M)
            except Exception as e:
                log.error(f"format - {self.file_name_without_suffix}: {e}")
        return text

    def setImageUrl(self, text: str):
        match_image = re.compile(r"!\[\]\(images/(?P<image_name>.+?)\)", re.M)
        for res in match_image.finditer(text):
            all = res.group(0)
            image_name = res.group("image_name")
            image_url = self.generate_image_html(image_name)
            text = text.replace(all, image_url)
        return text

    def save_text(self, text: str, path):
        """
        :param text: 文本内容
        :param path: 保存路径
        """
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def generate_image_html(self, img_name):
        img_url = f"{FAKE_URL}/{img_name}"
        if self.rule.get_image_style():
            return f'<div style="{self.rule.get_image_style()}"><img src="{img_url}"/></div>'
        else:
            return f'<div style="text-align: center"><img src="{img_url}"/></div>'

    def remove_blank(self, text: str):
        """
        :param text: 文本内容
        :return: 清除空行、多余空格、乱码字符后的文本
        """
        text = re.sub("[ ]+", " ", text, flags=re.M)  # 去除多余空格
        text = re.sub("\x0c", "", text, flags=re.M)  # 去除乱码字符
        text = re.sub("\n[\n ]*", "\n", text, flags=re.M)  # 去除多余换行符
        text = re.sub(r"^\s+", "", text, flags=re.M)  # 去除开头空行
        text = re.sub(r"\s+$", "", text, flags=re.M)  # 去除结尾空行
        return text

    def fix_title(self, text: str):
        lines = text.split("\n")
        match_contents = re.compile(r"^目[ ]*录|^目[ ]*次|^Content|^content")
        match = re.compile(r"^([0-9.]+|前)(.+)[0-9. ]+<br />")
        # match_front = re.compile(r"^[0-9.]+")
        match_back = re.compile(r"[0-9. ]+$|[0-9. ]+<br />$")
        flag = False
        titles = []
        titles_without_index = []
        titles_without_index_dict = {}

        contents_end_flag_line_num = -1  # 目录结束那一行
        for idx, line in enumerate(lines):
            if flag:
                res = match.search(line)
                print(res, line)
                if res:
                    print(res.group(1), res.group(2))
                    # title = line
                    if line[0].isdigit():
                        if int(line[0]) < content_flag:
                            break
                        else:
                            content_flag = int(line[0])
                    title = match.sub(r"\g<1> \g<2>", res.group(0))
                    title = re.sub("[ ]+", " ", title, flags=re.M)
                    # title = match_back.sub("", title)
                    if title == "前 言":
                        title = "前言"
                    titles.append(title)
                    tmp__ = title.split(" ")
                    if len(tmp__) > 1:
                        titles_without_index.append(tmp__[1].strip())
                        titles_without_index_dict[tmp__[1]] = res.group(1)
                else:
                    contents_end_flag_line_num = idx
                    break
            if re.search(match_contents, line):
                flag = True
        log.info(f"{titles}")
        log.info(f"{titles_without_index}")

        contents_text = "\n".join(lines[:contents_end_flag_line_num])  # 目录前面的内容
        text = "\n".join(lines[contents_end_flag_line_num:])  # 目录后面的内容

        for title in titles:
            text = text.replace(title, "\n" + title + "\n")
        lines = text.split("\n")
        text = ""
        for line in lines:
            if line.strip() in titles_without_index:
                print(line.strip(), titles_without_index_dict[line.strip()])
                text += titles_without_index_dict[line.strip()] + ' ' + line.strip() + '\n'
            else:
                text += line + "\n"
        return contents_text + "\n" + text
