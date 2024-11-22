# -*- coding: utf-8 -*-
# @Date     : 2024-03-27 13:38:35
# @Author   : WANGKANG
# @Blog     : https://WANGKANG1717.github.io/
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkConfig.py
# @Brief    : 配置文件
# Copyright 2024 WANGKANG, All Rights Reserved.

import re
from pdfutils.WkRegularRules import RegularRules

PAGE_EXTRACT = True  # 是否提取每一页的文本，默认是True

""" 
URL: 获取图片服务url地址
"""
FAKE_URL = r"THIS_IS_FAKE_URL"
TRUE_URL = r"http://127.0.0.1:5080/api/v2/image_get"  # 后面不要加/

""" 
以下是和页码相关的变量和方法
"""
FAKE_PAGE_NUMBER = r"####页数:(\d+)####"  # 标记页数


def get_fake_page_number(page_number):
    if PAGE_EXTRACT:
        return f"####页数:{page_number}####"
    else:
        return ""


def sub_fake_page_number(text):
    return re.sub(FAKE_PAGE_NUMBER, "", text)


def get_page_number(text):
    res = re.search(FAKE_PAGE_NUMBER, text)
    if res:
        return int(res.group(1))
    else:
        return -1


def replace_fake_url(text):
    return re.sub(FAKE_URL, TRUE_URL, text)


""" 正则规则 """
# @Date  : 2024-03-27 16:55:35
# @Author: WANGKANG
# @Brief : 商飞正则规则
# 一定不要忘记后面的, 不会报错，但是会影响后面的正则
match_redundancy_商飞 = [
    r"(前[ \n]*言[ \n]*[.]{10,}[ \n]*\d+)",
    r"(附[ ]*录[ ]*[A-Z]+[ \n]+.+[.]{10,}[ ]*\d+)",
    r"^[0-9]+[.][0-9]+[ ]*\n.+[ ]*\d+",
    r"^[0-9]+[.]*\d*.+\n[.]+[ \n]*\d+",
    r"^[0-9]+[ \n]+.+[. ]{15}.*",  # 用于去除目录
    r".*[. ]{15}.*",  # 用于去除目录
    r"Contents[ \n]*（目[ \n]*次）",
    r"(第[\d ]+页[ ]*共[\d ]+页)",
    # r"(^\d+$)",
    r"(^目[ \n]*次$)",
    r"[0-9]{6} [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}",
    r"[0-9]{6} [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{1,}",
    r"([0-9]{6} [0-9]{2}\n-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2})",
    r"([0-9]{6} [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:\n-[0-9]{2})",
    r"(^[0-9]{6} [0-9]{4}-[0-9]{2}-[0-9]{2})",
    r"(^20691[\d :-]+)",
    r"本文件含有中国商用飞机有限责任公司的商业秘密[\w\W]*?或其他目的。",
    r"专有信息声明",
    r"本文件含有中国商用飞机有限责任公司的专有信息。",
    r"未经中国商用飞机有限责任公司书面授权，",
    r"不可基于任何目的将本文件所含信息的全部或部分内容进行直接或间接的复制、",
    r"引用、披露或使用。",
    r"如果取得书面授权，应当将本声明完整地加入所有副本中。",
    r"非授权接收人应立即告知中国商用飞机有限责任公司并退回本文件及任何副本。",
    r"中国商用飞机[\n]*有限责任公司保留本文件一切版权。",
    r"不可基于任何目的将本",
    r"文件所含信息的全部或部分内容进行直接或间接的复制、如果取得书面授权，应当将本声明完整地",
    r"加入所有副本中。中国商用飞机有限责",
    r"任公司保留本文件一切版权。",
    r"版权声明\(NOTICE\)",
    r"版权声明[ \n]*\(NOTICE\)",
    r"版权声明",
    r"本文件含有中国商用飞机有限责任公司的商业秘密，未经中国商用飞机有限责任公司批准，不可",
    r"将本文件或其中部分复印或引用到其他文件中，用于制造或其他目的。",
    r"会签栏\n单位/部门\n签名\n单位/部门\n签名\n单位/部门\n签名",
    # r"更改记录\n版本\n更改说明\n日期",
    # r"A\n新发\n\d+",
    r"CDS\d+\n:A\n版本",
    # r"[_]{10,}",
    r"CDS\d+[ \n]*版本:[ \n]*\w+",
    r"(版本[ \n]*CDS[0-9]{4}[ \n]*:[ ]*[A-Z])",
    r"CDS\d+\n\w+\n版本",
    r"(CDS[0-9]{4}[ \n]*版本:[ ]*[A-Z])",
    r"本文件含有中国商用飞机有限责任公司的商业秘密，",
    r"未经中国商用飞机有限责任公司批准，[\n ]*不可",
    r"42:31",
    r"CDS[0-9]+[ \n]*版本（REV）：[A-Z]+",
    r"CDS\d+版本（REV）：[A-Z]+",
    r"(SHEET[ \n]*[0-9]+[ \n]*OF[ \n]*[0-9]+)",
    r"\(THE[\w\W]+?COMAC[\w\W]+?WRITING BY COMAC.\)",
    r"^i[ \n]*\d+[ \n]B$",
    r"^CDS[0-9]+[ \n]*:[ \n]*[A-Z]+\n版本",
    r"^CDS[0-9]+[ \n]*:[ \n]*[A-Z]+\ni" r"^CDS[0-9]+[ \n]*:[ \n]*[A-Z]+",
    r"会签栏[ \n]*单位/部门[ \n]*签名[ \n]*单位/部门[ \n]*签名[ \n]*单位/部门[ \n]*签名",
    r"^i$",
]

match_fix_titles_商飞 = [
    {
        "before": r"(^[0-9]{5,6})\n([\u4e00-\u9fa5]{2,4})$|(^[\u4e00-\u9fa5]{2,4})\n([0-9]{5,6}$)",
        "after": lambda m: (m.group(2) + " &emsp; " + m.group(1) + "<br />\n") if m.group(1) else (m.group(3) + " &emsp; " + m.group(4) + "<br /> \n"),
    },
    {
        "before": r"(^[\u4e00-\u9fa5]{2,})[ \n]*([0-9]{5,})$",
        "after": r"\g<1> \g<2> <br />",
    },
    {
        "before": r"^文档状态：[ \n]*已发布$",
        "after": r"文档状态：已发布 <br />",
    },
    {"before": r"(^[0-9]+)\n([\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/]+)", "after": r"\g<1> \g<2>"},
    {"before": r"(^[0-9]+[.][0-9]+)\n([\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/]+$)", "after": r"\g<1> \g<2>"},
    {"before": r"(^[0-9]+[.][0-9]+[.][0-9]+)\n(.+$)", "after": r"\g<1> \g<2>"},
    {"before": r"(前[\n ]*言)", "after": r"前言"},
    {"before": r"(^\d+.*)\n(.+[.]{10,})", "after": r"\g<1> \g<2>"},
    {"before": r"(^\d+[ ]+.+)\n([.]{10,})", "after": r"\g<1>\g<2>"},
    {"before": r"(^[0-9]+[.][0-9]+[ ]+.+)\n([.]{10,})", "after": r"\g<1>\g<2>"},
    {"before": r"(^前言[ ]*.+)\n([.]{10,})", "after": r"\g<1>\g<2>"},
    {"before": r"(^.+)\s*[\n]*([.]{10,})\s*(\d+)\s*$", "after": r"\g<1> \g<2> \g<3>"},
    {"before": r"(^[a-z]\))\n(.+$)", "after": r"\g<1> \g<2>"},
    {"before": r"(^参[ \n]*考[ \n]*文[ \n]*献)", "after": r"参考文献"},
    {"before": r"(^图\d+)\n(.+)", "after": r"\g<1> \g<2>"},
    {"before": r"(^表\d+)\n(.+)", "after": r"\g<1> \g<2>"},
    {"before": r"(附[ ]*录[ ]*[A-Z]+)[ \n]+(.+)", "after": r"\g<1> \g<2>"},
    # {"before": r"(^\d+)[ ]*\n(.+)", "after": r"\g<1> \g<2>"},
    {"before": r"(\w+\))[ \n]+(.+)\n；", "after": r"\g<1> \g<2>；"},
    {"before": r"(\w+\))[ \n]+(.+)\n。", "after": r"\g<1> \g<2>。"},
    {"before": r"(^\w\)[\w\W]+?[。；.\)])", "after": lambda m: re.sub(r"\n", "", m.group(0))},
    {"before": r"(──[ ]*(.+)\n；)", "after": r"── \g<1>；"},
    {"before": r"(^C[A-Z]S[0-9]{3,}[ \n]*.{10,})", "after": lambda m: re.sub(r"\n", "", m.group(0))},
    {"before": r"(^C[A-Z]S[0-9]{3,})[ \n]*(.{10,})", "after": r"\g<1> \g<2> <br />"},
    {"before": r"(^C[A-Z]S-[A-Z]{2}-[0-9]{3,}[ \n]*.+)", "after": lambda m: re.sub(r"\n", "", m.group(0))},
    {"before": r"(^C[A-Z]S-[A-Z]{2}-[0-9]{3,})[ \n]*(.+)", "after": r"\g<1> \g<2> <br />"},
    {"before": r"(^C[A-Z]S[0-9]{3,}[ \n]*[A-Z][ \n]*.+)", "after": lambda m: re.sub(r"\n", "", m.group(0))},
    {"before": r"(^C[A-Z]S[0-9]{3,})[ \n]*([A-Z])[ \n]*(.+)", "after": r"\g<1> \g<2> \g<3> <br />"},
    {"before": r"(CCAR-[0-9]{2,}-[A-Z][0-9][ \n]*.{10,})", "after": lambda m: re.sub(r"\n", "", m.group(0))},
    {"before": r"(^C[A-Z]S[0-9]{3,})[ \n]*([A-Z])[ \n]*(.+)", "after": r"\g<1> \g<2> \g<3> <br />"},
    {
        "before": r"(^(AIR|AC [0-9]{2,3}[.]|AC 20-|ISO|14 CFR Part |CCAR-[0-9]+-[A-Z]|ARP[ ]*|AS|TSO-C|MIL-DTL-|MIL-J-|AMS|AMS-T-|MSG-|MIL-J-|MIL-[A-Z]+-|TSO[ ]C-|FAR[ ]Part[ ]|ISO|AMS-S-|ASTM[ ]*[A-Z]|MIL-[A-Z]+-|CTOR|CMS-SL-|C[A-Z]S[-]*[A-Z]*[-]*)[0-9]{1,}[\w\W]+?)(?=(\n(^(AIR|AC [0-9]{2,3}[.]|AC 20-|ISO|14 CFR Part |CCAR-[0-9]+-[A-Z]|ARP[ ]*|ARP|AS|TSO-C|MIL-DTL-|MIL-J-|AMS|AMS-T-|MSG-|MIL-J-|MIL-[A-Z]+-|TSO[ ]C-|FAR[ ]Part[ ]|ISO|AMS-S-|ASTM[ ]*[A-Z]|MIL-[A-Z]+-|CTOR|CMS-SL-|C[A-Z]S[-]*[A-Z]*[-]*)[0-9]{1,})|(\n[0-9]{1,2} .+)|(\n[0-9]{1,2}[.][0-9]+)|(^附[ ]*录[ ]*[A-Z]+ .+$)|(^前[ ]*言$)|(\d+[ ]*术语和定义)))",
        "after": lambda m: re.sub(r"\n", " ", m.group(0)) + " <br />",
    },
    {
        "before": r"(^\[\d+\][ ]*[\w\W\n]+?)(?=\n\[\d+\])",
        "after": lambda m: re.sub(r"\n", " ", m.group(0)) + " <br />",
    },
    {
        "before": r"(^[A-Z]+)\n([a-zA-Z ]+)\n([\u4e00-\u9fa5]+)",
        "after": r"\g<1>&emsp;\g<2>&emsp;\g<3> <br />\n",
    },
    {
        "before": r"(^[A-Z]+)[ \n]*([a-zA-Z ]+)[ \n]*([\u4e00-\u9fa5）（]+)",
        "after": r"\g<1>&emsp;\g<2>&emsp;\g<3> <br />\n",
    },
    {
        "before": r"更改记录\n",
        "after": r"更改记录 <br />\n",
    },
    {
        "before": r"版本[ \n]*更改说明[ \n]*日期",
        "after": r"版本&emsp;更改说明&emsp;日期 <br />\n",
    },
    {
        "before": r"([A-Z])\n(新发)\n([0-9]{5,})",
        "after": r"\g<1>&emsp;\g<2>&emsp;\g<3> <br />\n",
    },
    {
        "before": r"([A-Z]+)[ \n]*([0-9]{5,})[ \n]*新发",
        "after": r"\g<1>&emsp;\g<2>&emsp;新发 <br />\n",
    },
    # {
    #     # ([\u4e00-\u9fa5]{2}：)[_]{5,}[ \n]*([0-9]{5,})[ \n]*([\u4e00-\u9fa5]{2,})|([0-9]{5,})[ \n]*([\u4e00-\u9fa5]{2}：)[_]{5,}[ \n]*([\u4e00-\u9fa5]{2,})|([0-9]{5,})[ \n]*([\u4e00-\u9fa5]{2,})[ \n]*([\u4e00-\u9fa5]{2}：)[_]{5,}
    #     "before": r"(?P<title1>[\u4e00-\u9fa5]{2}：)[_]{5,}[ \n]*(?P<number1>[0-9]{5,})[ \n]*(?P<name1>[\u4e00-\u9fa5]{2,})|(?P<number2>[0-9]{5,})[ \n]*(?P<title2>[\u4e00-\u9fa5]{2}：)[_]{5,}[ \n]*(?P<name2>[\u4e00-\u9fa5]{2,})|(?P<number3>[0-9]{5,})[ \n]*(?P<name3>[\u4e00-\u9fa5]{2,})[ \n]*(?P<title3>[\u4e00-\u9fa5]{2}：)[_]{5,}",
    #     "after": lambda m: f"{m.group('title1') if m.group('title1') else (m.group('title2') if m.group('title2') else m.group('title3'))}&emsp;{m.group('number1') if m.group('number1') else (m.group('number2') if m.group('number2') else m.group('number3'))}&emsp;{m.group('name1') if m.group('name1') else (m.group('name2') if m.group('name2') else m.group('name3'))} <br />",
    # },
    {
        "before": r"(CCAR[ \n]*条款)[ ]*\n([\u4e00-\u9fa5]+)",
        "after": r"\g<1>&emsp;\g<2>&emsp;<br />\n",
    },
    {
        "before": r"(CCAR25[.]\d{3})[ ]*\n([\u4e00-\u9fa5- 、]+)",
        "after": r"\g<1>&emsp;\g<2>&emsp;<br />\n",
    },
    {"before": r"(表\d[ ]*.{2,})", "after": r"\g<1> <br />\n"},
    {"before": r"(图\d[ ]*.{2,})", "after": r"\g<1> <br />"},
    {
        "before": r"名称\n零件功能\n选材及工艺",
        "after": r"名称&emsp;零件功能&emsp;选材及工艺",
    },
    {
        "before": r"(前梁|后梁|辅助梁)\n(主承力件[\w\W]+?框|连接.+)\n(钛合金[\w\W]+?机加)",
        "after": r"\g<1>&emsp;\g<2>&emsp;\g<3><br />\n",
    },
    {
        "before": r"(.+角材)\n(连接.+)\n(钛合金[\w\W]+?钣弯)",
        "after": r"\g<1>&emsp;\g<2>&emsp;\g<3><br />\n",
    },
    {
        "before": r"([：:])[ \n]*a\)",
        "after": r"\g<1><br />\na)",
        "desc": "列表换行",
    },
    {
        "before": r"([：:])[ \n]*1\)",
        "after": r"\g<1><br />\na)",
        "desc": "列表换行",
    },
    {
        "before": r"[a-z]+\)[\w\W]+?[ \n]*[；。]",
        "after": lambda m: re.sub(r"\n", " ", m.group(0)),
    },
    {
        "before": r"(\d+[ ]*术语和定义)[ ]*(.+)",
        "after": r"\n\g<1>\n\g<2>",
    },
    {
        "before": r"(?<!\.)([^.\n]*)(3 要求)",
        "after": r"\g<1>\n\g<2>\n",
    },
    {
        "before": r"(3[ ]*术语和.+)",
        "after": r"\n\g<1>\n",
    },
    {
        "before": r"([_]{5,})",
        "after": r"\g<1> <br />",
    },
    {
        "before": r"(更改记录[\w\W]+?目[ \n]*?次)",
        "after": r"",
    },
    {
        "before": r"(文档状态: [ \n]*已发布)",
        "after": r"\n<br />\g<1><br />\n",
    },
    {
        "before": r"([\u4e00-\u9fa5]{2}：[_]{5,})",
        "after": r"\g<1> <br />",
    },
    {
        "before": r"(CCAR&emsp; &emsp;条款 <br />\n名称)",
        "after": r"CCAR 条款 &emsp; \n名称",
    },
    {"before": r"(<br\s*/?>\s*){2,}", "after": r"<br />\n"},
]

regular_rules_for_商飞 = RegularRules(
    rule_name="商飞正则规则",
    match_titles=[
        r"(^[0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/ ]{4,}$|^前[ ]*言$|^1[ ]*范[ ]*围$|^附[ ]*录[ ]*[A-Z]+ .+$|参考文献|^\d+[ \n]*缩略语|^\d+[ \n]*要求|^\d+[ \n]*概述)",  # 1级标题
        r"(^[0-9]+[.][0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/ ]+$)",  # 2级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 3级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 4级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 5级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 6级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 7级标题
    ],
    match_redundancy=match_redundancy_商飞,
    match_image_names=[
        r"(图\d+[\d.-]*[ ]+.+)",
    ],  # 注意这里不要加^和$ 否则会出现找不到图片名称的问题
    match_table_names=[
        r"(表\d+[\d.-]*[ ]+.+)",
    ],
    match_fix_titles=match_fix_titles_商飞,
    image_name_pos="bottom",
    start_page=2,
    image_style=None,  # 为空则使用默认样式 # todo
    image_name_style=None,  # 为空则使用默认样式 # todo
)

# @Date   : 2024-11-19 16:07:37
# @Author : WANGKANG
# @Brief  : 商飞正则规则2
regular_rules_for_商飞2 = RegularRules(
    rule_name="商飞正则规则2",
    match_titles=[
        r"(^[0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/ ]{4,}$)",
        r"(^[0-9]+[.][0-9]+ [\u4e00-\u9fa5a-zA-Z0-9、‘’“”《》（）：；？！\\/ ]+$)",  # 2级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 3级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 4级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+$)",  # 5级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 6级标题
        r"(^[0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+[.][0-9]+ .+)",  # 7级标题
    ],
    match_redundancy=match_redundancy_商飞,
    match_image_names=[
        r"(图\d+[\d.-]*[ ]+.+)",
    ],  # 注意这里不要加^和$ 否则会出现找不到图片名称的问题
    match_table_names=[
        r"(表\d+[\d.-]*[ ]+.+)",
    ],
    match_fix_titles=match_fix_titles_商飞,
    image_name_pos="bottom",
    start_page=2,
    image_style=None,  # 为空则使用默认样式 # todo
    image_name_style=None,  # 为空则使用默认样式 # todo
)

REGULAR_RULES: list[RegularRules] = [
    regular_rules_for_商飞,
    regular_rules_for_商飞2,
]
