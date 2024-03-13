import re

with open("../pdf/教科书/八年级上册物理.txt", "r", encoding="utf-8") as f:
    text = f.read()

tmp = re.findall(r".*\.{25}.*\r?\n", text, re.M)
print(tmp)
