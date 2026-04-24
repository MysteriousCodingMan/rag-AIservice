# 基于streamlit完成web网页上传

import streamlit as st
from knowledge_base import KnowledgeBaseService
import time

# 设置网页标题
st.title("知识库更新服务")

# 创建文件上传组件
uploader_file = st.file_uploader(
    label="上传文件",
    type=["txt"],  # 允许上传的文件
    accept_multiple_files=False,  # 仅接受一个文件上传
)

# session_state用于存储上传的文件内容(字典)
if 'service' not in st.session_state:
    st.session_state['service'] = 0

if uploader_file is not None:
    # 提取文件信息
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size
    
    st.subheader(f"文件名{file_name}")
    st.write(f'格式：{file_type} | 大小：{file_size}')

    # 获取内容 -> bytes -> decode("utf-8")
    text = uploader_file.getvalue().decode("utf-8")

    with st.spinner('载入知识库中...'):
        time.sleep(1)
        result = st.session_state['service'].upload_by_str(text, file_name)
        st.wirte(result)