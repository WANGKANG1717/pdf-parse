# 用以替换文件名中的非法符号
WINDOWS_RESERVED_SYMBOLS = {
    "\\": "-",
    "/": "-",
    ":": "：",
    "*": "~",
    "?": "？",
    "<": "[",
    ">": "]",
    "|": "!",
}


def get_valid_file_str(filename: str):
    if not filename:
        return

    for key, value in WINDOWS_RESERVED_SYMBOLS.items():
        filename = filename.replace(key, value)

    return filename


print(get_valid_file_str("<>?.\\\\\\||||////*::::"))
