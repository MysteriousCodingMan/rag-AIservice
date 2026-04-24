# 知识库
import os
import config_data as config
import hashlib
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime


def check_md5(md5_str: str):
    # 检查传入的md5字符串是否已经被处理过
    # return False -> 没被处理过 True -> 已经处理过
    if not os.path.exists(config.md5_path):
        # if进入表示文件不存在，没有处理过这个md5
        open(config.md5_path, 'w', encoding='utf-8').close()  # 创建一个空的md5.txt文件
        return False
    else:
        for line in open(config.md5_path, 'r', encoding='utf-8').readlines():
            line = line.strip()  # 处理字符串前后空格和回车
            if line == md5_str:
                return True
        return False
    
def save_md5(md5_str:str):
    # 将新的md5字符串保存到文件内
    with open(config.md5_path, 'a', encoding='utf-8') as f:
        f.write(md5_str + '\n')
    

def get_string_md5(input_str:str, encoding='utf-8'):
    # 获取字符串的md5值
    
    # 将字符串转换为bytes数组
    str_bytes = input_str.encode(encoding=encoding)
    
    # 创建md5对象
    md5_obj = hashlib.md5()  # 得到md5对象
    md5_obj.update(str_bytes)  # 更新内容，传入即将转换的bytes数组
    md5_hex = md5_obj.hexdigest()  # 得到md5的16进制字符串

    return md5_hex

class KnowledgeBaseService(object):
    def __init__(self):
        # 文件夹不存在则创建文件夹
        os.makedirs(config.persist_directory, exist_ok=True)
        self.chroma = Chroma(
            collection_name=config.collection_name, # 向量库表名
            emmbedding_function=DashScopeEmbeddings(model='text-embedding-v4'),
            persist_directory=config.persist_directory,  # 向量库本地存储文件夹
            )  # 向量存储实例，chroma向量库对象
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,  # 每个文本段的大小
            chunk_overlap=config.chunk_overlap,  # 文本段之间的重叠部分大小
            separators=config.separators,  # 自然段落划分的符号
            length_function=len,  # 计算文本长度的函数
            )  # 文本分割器对象
        
    def upload_by_str(self, data, filename):
        # 将传入的字符串，进行向量化，存入向量数据库
        # 1. 获取字符串的md5值
        md5_hex = get_string_md5(data)
        # 2. 检查md5值是否已经被处理过
        if check_md5(md5_hex):
            return '该文本已经被处理过了哦~'
        
        if len(data) > config.max_split_char_number:
            # 3. 如果文本长度超过分割阈值，则进行文本分割
            knowledge_chunks: list[str] = self.spliter.split_text(data)
        else:
            knoledge_chunks = [data]
    
        metadata = {
            'source': filename,
            'create_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'operator': '小李'
        }
    
        self.chroma.add_texts(   # 内容添加到向量库中
            knowledge_chunks,
            metadatas=[metadata for _ in knowledge_chunks]
        )
        
        # 4. 将新的md5值保存到文件内
        save_md5(md5_hex)
        
        return '文本上传成功！'

