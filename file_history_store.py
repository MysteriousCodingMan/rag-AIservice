from langchain_community.chat_models import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.messages import messages_to_dict, messages_from_dict, BaseMessage
from langchain_core.chat_history import BaseChatMessageHistory
import os
import json
from typing import Sequence


def get_history(session_id):
    return FileChatMessageHistory(session_id=session_id, storage_path='./chat_history')

class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, session_id, storage_path):
        self.session_id = session_id
        self.storage_path = storage_path
        self.file_path = os.path.join(self.storage_path, self.session_id)
        # 确保存储目录存在
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        
    def add_message(self, messages: Sequence[BaseMessage]) -> None:
        # sequence类似list，包含多个BaseMessage对象
        all_messages = list(self.messages)   # 已有消息列表
        all_messages.extend(messages)   # 新的和已有的融合成一个list
        
        new_messages = [messages_to_dict(message) for message in all_messages]  # 将新消息转换为字典列表
        # 将数据写入文件
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(new_messages, f)
            
    @property   # @property装饰器将方法转换为属性，使得调用时不需要加括号
    def messages(self) -> list[BaseMessage]:
        # 当前文件内：list[字典]
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                messages_data = json.load(f)  # 从文件中读取消息数据
                return [messages_from_dict(messages_data)]  # 将字典列表转换为BaseMessage对象列表
        except FileNotFoundError:
            return []  # 如果文件不存在，返回空列表
        
    def clear(self) -> None:
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump([], f)  # 将空列表写入文件，清空消息历史记录





