# -*- coding: utf-8 -*-
# @Date     : 2024-03-29 09:18:06
# @Author   : WANGKANG
# @Blog     :
# @Email    : 1686617586@qq.com
# @Filepath : pdfutils\WkApi.py
# @Brief    : 用于请求GPT_Spider的API接口
# Copyright 2024 WANGKANG, All Rights Reserved.

import requests
import json

URL = "http://101.35.169.211:4399/gpt_spider"
# URL = "http://127.0.0.1:4399/gpt_spider"


def send_msg(
    msg: str, name="gpt-3.5-turbo", conversationId=None, temperature=0.7, top_p=0.8
) -> dict:
    """
    请求gpt Api接口，获取回复内容
    :param msg: 消息内容
    :return: 回复内容
    """
    data = {
        "name": name,
        "frequency_penalty": 0,
        "presence_penalty": 0,
        "total_tokens": 4096,
        "max_tokens": 2500,
        "temperature": 0.7,
        "top_p": 0.8,
        "openaiApiKey": None,
        "message": msg,
        "maskTitle": "新的角色扮演",
        "maskAvatar": "😀",
        "fewShotMask": [],
        "conversationId": conversationId,
        "frugalMode": False,
    }
    headers = {
        "Content-Type": "application/json",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
    }

    data_ = {"data": json.dumps(data)}
    # print(json.dumps(data_))
    res = requests.post(url=URL, headers=headers, data=json.dumps(data_))
    if res.status_code != 200:
        return "请求失败"
    return res.json()


if __name__ == "__main__":
    msg = """
    你是谁？
    """
    resp = send_msg(msg)
    print(resp)
