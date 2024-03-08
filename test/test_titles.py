import utils.WkApi as gpt_api
import os
import re

import re

def check_titles_continuity(titles):
    # 从标题中提取序号，并转换为整数列表
    title_numbers = []
    for title in titles:
        number_part = re.match(r'^[\d\.]+', title)
        if number_part:
            # 提取点之后的部分
            number_parts = number_part.group().split('.')
            if len(number_parts) > 1:
                # 如果标题格式是 "1.1"，则提取 "1" 之后的部分
                number = int(number_parts[len(number_parts) - 1])
            else:
                # 如果标题格式是 "1"，则直接使用这个数字
                number = int(number_parts[0])

            title_numbers.append(number)
    
    # 检查序号列表是否连续
    for i in range(1, len(title_numbers)):
        if title_numbers[i] != title_numbers[i - 1] + 1:
            return False  # 如果发现序号不连续，返回False

    return True  # 所有序号连续，返回True


def correct_discontinuous_titles(titles):
    corrected_titles = []
    last_number_parts = None

    for title in titles:
        number_part_match = re.match(r'^[\d\.]+', title)
        if number_part_match:
            number_parts = number_part_match.group().split('.')

            if last_number_parts is not None:
                # 更新最后一级序号
                for i in range(min(len(last_number_parts), len(number_parts))):
                    if i == len(number_parts) - 1:
                        if int(number_parts[i]) != int(last_number_parts[i]) + 1:
                            number_parts[i] = str(int(last_number_parts[i]) + 1)
                    else:
                        if number_parts[i] != last_number_parts[i]:
                            break

            corrected_title = '.'.join(number_parts) + title[len(number_part_match.group()):]
            corrected_titles.append(corrected_title)
            last_number_parts = number_parts
        else:
            corrected_titles.append(title)

    return corrected_titles


def test_api():
    text="""机翼结构可达性设计要求如下： 
    a)  机翼结构设计可达性应满足 CCAR 25.611 条款要求； 

    b)  机翼结构中任何需要勤务的区域，例如检查、润滑和正常更换零件等，都应该可达； 

    c)  机翼结构中任何存在腐蚀或者疲劳损伤的区域都应该设计合适的检查通路和方法。如果

    不能直接目视检查，则应能保证采用诸如 X 射线、涡流、超声等有效的无损检查手段检

    查出损伤，同时将检查程序加入维护手册中； 

    d)  机翼下表面应设置维护口盖，确保从维护口盖可以对机翼油箱内部结构和系统进行检查、

    勤务和维修； 

    e)  机翼油箱内部结构和系统布置时，应避免结构件或系统件遮挡维护通路，保证油箱内部

    所有结构（含紧固件）和系统的维修可达性；"""
    prompt="请对文本执行以下操作：1.去除句子中间的空格符以及不必要空行；2.重新排版文字，去除不必要的换行符，但仍然保留分论点之间的换行；3.注意，除了进行处理后的文本，不要返回任何文字。需要处理的文本如下：" + text
        # 检查响应并返回结果
    if gpt_api.format_text(prompt) == 400:
        print(re.sub("\n[\n ]*", "", text, flags=re.M))
    else:
        print(gpt_api.format_text(prompt))

if __name__ == "__main__":
    test_api()

    # # 测试函数
    # titles = ["1.1 a", "1.2 b", "1.3 c", "1.4 d", "1.5 e"]
    # print(check_titles_continuity(titles))  # 应该返回True，因为序号连续

    # titles = ["1.1 a", "1.3 b", "1.4 c", "1.5 d", "1.6 e"]
    # print(check_titles_continuity(titles))  # 应该返回False，因为有不连续的序号
    # corrected_titles = correct_discontinuous_titles(titles)
    # print(corrected_titles)  # 输出修改后的标题列表

    # titles = ["1.1.1 a", "1.1.3 b", "1.1.4 c", "1.1.5 d", "1.1.6 e"]
    # print(check_titles_continuity(titles))  # 应该返回False，因为有不连续的序号
    # corrected_titles = correct_discontinuous_titles(titles)
    # print(corrected_titles)  # 输出修改后的标题列表

    # # 测试函数
    # titles = ["1 a", "3 b", "4 c", "5 d", "7 e"]
    # corrected_titles = correct_discontinuous_titles(titles)
    # print(corrected_titles)  # 输出修改后的标题列表
