import streamlit as st
import requests
import json

# ====================== 在这里填入你的 API Key ======================
DEEPSEEK_API_KEY = "sk-58dd6666bceb41e5a67df91fb76fce06"
# ==================================================================

st.set_page_config(page_title="AI小说写作工具", page_icon="📖", layout="wide")
st.title("📖 AI小说写作工具（电脑+手机通用）")

# 侧边栏设置
with st.sidebar:
    st.header("小说设定")
    novel_title = st.text_input("小说标题")
    novel_type = st.selectbox("小说类型", ["玄幻", "都市", "言情", "科幻", "悬疑", "历史", "其他"])
    novel_style = st.text_input("写作风格", "流畅、生动、有画面感")
    character = st.text_area("人物设定", "主角：\n配角：")
    world_view = st.text_area("世界观/背景", "")

# 主界面
tab1, tab2 = st.tabs(["写小说", "章节管理"])

with tab1:
    st.subheader("开始创作")
    prompt = st.text_area("输入剧情要求 / 续写开头", height=120)
    
    col1, col2 = st.columns(2)
    with col1:
        write_btn = st.button("✨ AI生成正文", type="primary", use_container_width=True)
    with col2:
        continue_btn = st.button("📝 续写", use_container_width=True)

    if write_btn and prompt:
        with st.spinner("AI正在创作中..."):
            system_prompt = f"""
你是专业小说作者，写{novel_type}小说，风格{novel_style}。
小说标题：{novel_title}
人物：{character}
世界观：{world_view}
请严格按照要求写正文，不要多余说明。
            """
            
            response = requests.post(
                url="https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "temperature": 0.7,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ]
                }
            )
            
            if response.status_code == 200:
                content = response.json()["choices"][0]["message"]["content"]
                st.session_state["last_content"] = content
                st.markdown("### 生成结果：")
                st.write(content)
            else:
                st.error("API出错，请检查Key")

    if continue_btn and "last_content" in st.session_state:
        with st.spinner("AI正在续写..."):
            last = st.session_state["last_content"]
            user_msg = f"继续续写下面内容：\n{last}"
            
            response = requests.post(
                url="https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "temperature": 0.7,
                    "messages": [
                        {"role": "user", "content": user_msg}
                    ]
                }
            )
            
            if response.status_code == 200:
                new_content = response.json()["choices"][0]["message"]["content"]
                full = last + "\n\n" + new_content
                st.session_state["last_content"] = full
                st.markdown("### 续写完成：")
                st.write(full)

with tab2:
    st.subheader("章节保存与查看")
    chapter_name = st.text_input("章节名")
    if st.button("保存当前内容") and "last_content" in st.session_state:
        if "chapters" not in st.session_state:
            st.session_state["chapters"] = []
        st.session_state["chapters"].append({
            "name": chapter_name,
            "content": st.session_state["last_content"]
        })
        st.success("保存成功！")

    if "chapters" in st.session_state and st.session_state["chapters"]:
        for i, c in enumerate(st.session_state["chapters"]):
            with st.expander(f"第{i+1}章：{c['name']}"):
                st.write(c["content"])