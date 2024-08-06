import re

text = """
金属蒙皮结构宜采用2000 系列铝合金，非连接区域进行化铣，最小厚度应不小于1.6 mm，
典型的化铣蒙皮如图8 所示，钣金蒙皮设计按CDS5129《民用飞机结构钣金件设计规范》第6
节，复合材料层压板设计则按CDS5051《民用飞机复合材料层压板结构设计准则》第5 节执行。
 
<div style="text-align: center"><img src="------&&&&&&&<THIS
IS A
FAKE_URL>#######------/??????????_10_543b5244_3a6b_
4aad_bfb1_3ce76501818b.jpg"/></div>
图8 金属蒙皮示意 
7.2  蜂窝夹层结构设计 
蜂窝夹层结构设计参见CDS5764《民用飞机复合材料蜂窝夹层壁板设计规范》第6 节，民
用飞机复合材料层压板和层压件结构的设计准则按CDS5051《民用飞机复合材料层压板结构设
计准则》第5 节。壁板外表面一般容易受到外部冲击，丢层设计时，外表面尽可能减少丢层，
避免在蜂窝斜削区域丢层，如图9 所示。 
 
 
 
第12页 共17页 
 
<div style="text-align: center"><img src="------&&&&&&&<THIS IS A
FAKE_URL>#######------/??????????_11_9b741a59_a6d9_4b6c_957f_3d99c03f90af.j
pg"/></di
v
>
图9 蜂窝结构示意 
8  工艺性设计 
"""

text3 = """
先选择挤压型材作为机加毛料，以减少零件加工的切削量，提高生产效率。
<div style="text-align: center"><img
src="------<THIS_IS_A_FAKE_URL>------/0647ad6c6eed437fbe7595d987aeb61f.jpg"/></div>
图10 角盒安装位置示意
6.2.2.5 装配协调 
横梁、角盒等零件细节成型后，需要完成支架结构与机体结构如梁机身框、立柱等周边相
第19 页 共23 页
关结构的装配协调，与周边结构的装配协调将导致支架结构轮廓、紧固件间距排距、零件厚度
等的局部变化。协调过程中应避免附加对结构传力不利的连接关系，避免与其他结构干涉。如
下图11，需要对横梁进行局部修切，以避免与立柱干涉。 
<div style="text-align: center"><img
src="------<THIS_IS_A_FAKE_URL>------/2767a822876e41938fc
a6272bc7c1ffc.jpg"/></div>
<div style="text-align: center"><img
src="------<THIS_IS_A_FAKE_URL>------/2767a822876e41938fc
a6272bc7c1ffc.jpg"/></di
v>

<div style="text-align: center"><img
src="------<THIS_IS_A_FAKE_URL>------/2767a822876e41938fc
a6272bc7c1ffc.jpg"/><
/di
v>
另外，需要为支架上用于安装系统紧固件的开孔尺寸、孔之间相互位置等设置合适的公差
要求，保证支架安装完成后系统能顺利安装。
"""

text2 = """
通过设计两个L 形角片实现白光防撞灯电源盒安装。
<div style="text-align: center"><img
src="------<THIS_IS_A_FAKE_URL>------/fa36ecdef3b743a5bf0ff1eb6c3dadeb.jpg"/></div>
6.2.3.4 细节设计
图53  型材端部斜削1 
<div style="text-align: center"><img
src="------<THIS_IS_A_FAKE_URL>------
/4ed03e2493344dc9994ac0d40f536914.j
pg"/></div>
图54  型材端部斜削2
<div style="text-align: center"><img
src="------<THIS_IS_A_FAKE_URL>------/51778f07d5324fdf93caed33a550848a.jpg"/></div>
"""
res = re.sub(
    r"(<div[\w\W]+?[div\s]{3}>)", lambda m: re.sub(r"\s+", "", m.group(0)), text2, re.DOTALL
)
print(res)

# exit(0)

text4 = ""
with open("tmp/760.pdf_fix_title_by_rule_商飞正则规则.txt", "r", encoding="utf-8") as f:
    text4 = f.read()

res = re.sub(
    r"(<div[\w\W]+?[div\n]{3}>)", lambda m: re.sub(r"\s*", "", m.group(0)), text4, re.DOTALL
)
# res = re.sub(r"(<div[\w\W]+?[div\s]{3}>)", lambda m: re.sub(r"\n+", "", m.group(0)), res, re.DOTALL)

with open("tmp/760.pdf_fix_title_by_rule_商飞正则规则_1.txt", "w", encoding="utf-8") as f:
    f.write(res)
