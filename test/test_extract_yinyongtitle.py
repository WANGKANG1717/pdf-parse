import re
import json

text = "下列文件对于本文件的应用是必不可少的。凡是注日期或（和）版次的引用文件，仅注日\n期或（和）版次的版本适用于本文件。凡是不注日期或（和）版次的引用文件，其最新版本（包\n括所有的修改单）适用于本文件。<br/>\nCDS0154\n民用飞机密封材料需要捕获规定\nCDS0175 民用飞机表面处理和表面保护技术规定\nCMS-AD-306 通用改性环氧胶粘剂\nCMS-PL-504 膨化聚四氟乙烯、密封带、薄板及垫圈\nCMS-SL-101 低密度高性能整体油箱密封剂\nCMS-SL-103 整体油箱和燃油舱用密封剂\nCMS-SL-104 低密度通用密封化合物\nCMS-SL-106 防腐蚀密封化合物\nCMS-SL-107 低粘附力密封剂\nCMS-SL-109 铝色聚硫密封剂\n205492 2023-06-29 16:09:35\nCMS-SL-110 防雷击和导电密封剂\nCMS-SL-113 聚硫风挡密封剂\nCMS-SL-201 通用双组份硅酮密封剂\nCMS-SL-202 室温固化的单组份硅酮密封剂\nCMS-SL-204 电气密封用有机硅密封剂\nCMS-SL-206 室温固化无腐蚀性单组分有机硅密封剂\nCMS-SL-208 防火墙密封剂\nCMS-SL-210 氟硅密封剂\nCMS-SL-301 聚硫硬质密封帽\n专有信息声明\n本文件含有中国商用飞机有限责任公司的专有信息。未经中国商用飞机有限责任公司书面授权，不可基于任何目的将本\n文件所含信息的全部或部分内容进行直接或间接的复制、引用、披露或使用。如果取得书面授权，应当将本声明完整地\n加入所有副本中。非授权接收人应立即告知中国商用飞机有限责任公司并退回本文件及任何副本。中国商用飞机有限责\n任公司保留本文件一切版权。<br/>\nCDS0148 版本: B\n第7 页 共72 页\nCMS-SL-302 聚硫软质密封帽\nCMS-SL-401 整体油箱和机身密封修补聚硫醚密封剂\nCMS-SL-901 防燃油蒸汽扩散密封剂\nCMS-SL-904 螺纹锁固用厌氧密封剂\nCMS-SL-905 厌氧底胶\nCMS-SL-906 有机硅底胶\nCMS-SL-907 固持厌氧胶\nCMS-SL-908 聚硫密封剂底涂\nCTOR0001 O 型密封圈\nAMS3266 Sealing Compound, Polythioether Elastomeric Two-Part Electrically Conductive\nAMS3277 Sealing Compound, Polythioether Rubber Fast Curing for Integral Fuel Tanks and\nGeneral Purpose, Intermittent Use to 360 °F (182 °C)<br/>\nAMS3281 Sealing Compound, Polysulfide (T) Synthetic Rubber for Integral Fuel Tank and\nFuel Cell Cavities Low Density for Intermittent Use to 360 °F (182 °C)<br/>\nAMS3374 Sealing Compound Aircraft Firewall, Silicone\nAMS3375 Adhesive/Sea1ant , FIuorosiIicone Aromatic Fuel Resistant, One-Part Room\nTemperature Vukanizing\nAMS-S-8802 Sealing Compound, Fuel Resistant, Integral Fuel Tanks and Fuel Cell Cavities\nASTM D5363 Standard Specification for Anaerobic Single-Component Adhesives\n205492 2023-06-29 16:09:35\nMIL-PRF-23586 Sealing Compound (with accelerator), Silicon Rubber, Electrical\nMIL-S-46106 Adhesive-Sealing, Silicone, RTV, One-Component\nMIL-S-46146 Adhesives-Sealing, Silicon, RTV, Noncorrosive\nMIL-S-81733 Sealing and Coating Compound, Corrosion Inhibitive"

# CDS0154
# 民用飞机密封材料需要捕获规定


def extract____(pdf_path):
    res = re.findall("\n([\w-]+\d+\s[\u4e00-\u9fa5a-zA-Z0-9 ,]+)", text)
    res_list = []
    for i in res:
        res_list.append(i.replace("\n", " "))
    return res_list


# print(text)
# with open("./tmp/CDS0148_B_民用飞机密封材料选用要求.json", "r", encoding="utf-8") as f:
#     data = json.load(f)

# print(data)

# res1 = data.get("CDS0148_B_民用飞机密封材料选用要求")[0]
# print(res1)

# print(text)
