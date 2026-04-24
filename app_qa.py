import streamlit as st
import time
from rag import RagService
import config_data as config

# 标题
st.title("RAG问答系统")
st.divider()               # 分割线

if 'message' not in st.session_state:
    st.session_state['message'] = [{'role': 'assistant', 'content': '你好！有什么我可以帮你的吗？'}]  # 存储消息的列表

if 'rag' not in st.session_state:
    st.session_state['rag'] = RagService()  # RAG服务实例

for message in st.session_state['message']:
    st.chat_message(message['role']).write(message['content'])

# 输入框
prompt = st.chat_input("请输入您的问题：", key="user_input")

if prompt:
    # 显示用户输入的消息
    st.chat_message("user").write(prompt)
    st.session_state['message'].append({'role': 'user', 'content': prompt})  # 将用户消息添加到消息列表中
    
    # 调用RAG服务
    with st.spinner("正在思考..."):
        time.sleep(1)  # 模拟处理时间
        res_stream = st.session_state['rag'].chain.stream({'input': prompt}, config.session_config)
        
        ai_res_list = []
        # res_stream -> yield表达式，逐步返回生成的内容
        def capture_stream(genetator, cache_list):
            for chunk in genetator:
                cache_list.append(chunk)
                yield chunk  # 将生成的内容逐步返回给调用者
        
        
        st.chat_message("assistant").write_stream(capture_stream(res_stream, ai_res_list))  # 将助手消息逐步显示在聊天界面上
        st.session_state['message'].append({'role': 'assistant', 'content': ''.join(ai_res_list)})  # 将助手消息添加到消息列表中



