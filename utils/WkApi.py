import requests
import json
import re

def format_text(text):
    headers = {
        "authority": "chat.jarvis73.com",
        "accept": "application/json",
        "accept-language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "content-type": "application/json",
        "origin": "https://chat.jarvis73.com",
        "referer": "https://chat.jarvis73.com/245485",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    }
    cookies = {
        "auth": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzA2NTA0NjQ1LCJpYXQiOjE3MDYwNzI2NDUsImp0aSI6ImRkYzE2YTEwMmRiYjQwZmM5ZDljOTFjMTk3ZDg3ZDRkIiwidXNlcl9pZCI6NDgzNX0.HwLbl8BL8C9wulzY5WdrgGUOyLrbl0drG2WCcUm9-M4"
    }
    url = "https://chat.jarvis73.com/api/conversation/"
    data = {
        # "name": "gpt-3.5-turbo", # 可以用
        "name": "gpt-3.5-turbo-16k",  # 可以用
        # "name": "gpt-4", # 用不了
        # "name": "gpt-4-turbo", # 用不了
        "frequency_penalty": 0,
        "presence_penalty": 0,
        "total_tokens": 4096,
        "max_tokens": 2500,
        "temperature": 0.7,
        "top_p": 0.8,
        "openaiApiKey": None,
        "message": text,  # 输入的文本
        "maskTitle": "新的角色扮演",
        "maskAvatar": "😀",
        "fewShotMask": [],
        "conversationId": "245422",
        "frugalMode": False,
    }
    data = json.dumps(data, separators=(",", ":"))
    response = requests.post(
        url,
        headers=headers,
        cookies=cookies,
        data=data,
    )

    if response.status_code == 200:
        char_list: list[str] = re.findall(r'{"content": "(.*?)"}', response.text)
        text = "".join(char_list)
        # print(text.encode("utf-8").decode("unicode_escape"))
        return text.encode("utf-8").decode("unicode_escape")
    else:
        # 如果API调用失败，可以选择回退到原始方法或返回错误信息
        return 400