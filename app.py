import streamlit as st
import requests

# =================================================================
# ⚠️ 第一步：把下面双引号里的文字，替换为你刚刚新建并复制的完整 API Key！
# 注意：保留双引号！不要有空格！
# =================================================================
API_KEY = "8f08776830084edaaa25c03802870f97.hZJS8MX08wxjr9B1" 
# =================================================================


# 1. 核心数据库：本地垃圾分类字典
garbage_data = {
    "可回收物": ["废纸", "塑料瓶", "玻璃瓶", "旧衣服", "易拉罐", "纸箱", "书本", "金属"],
    "有害垃圾": ["废电池", "废灯管", "过期药品", "杀虫剂", "油漆桶", "水银温度计"],
    "厨余垃圾": ["剩菜", "剩饭", "果皮", "蔬菜", "鱼骨", "蛋壳", "茶叶渣", "骨头"],
    "其他垃圾": ["卫生纸", "尿不湿", "烟头", "大骨头", "一次性餐具", "破旧陶瓷", "灰尘"]
}

# 2. 智能查询逻辑（本地 + AI 双引擎）
def search_garbage(name):
    name = name.strip()
    if not name:
        return "请输入垃圾名称！"
    
    # 第一步：优先在本地知识库中查找（速度快）
    for category, items in garbage_data.items():
        for item in items:
            if item in name or name in item:
                return f"【{name}】 属于 >>> **{category}** \n\n*(来源：本地内置知识库)*"
    
    # 第二步：本地找不到，调用 AI 知识库（查得全）
    try:
        url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "glm-4-flash", # 智谱免费模型
            "messages": [
                {"role": "user", "content": f"你是一个垃圾分类专家。请简短地回答'{name}'属于什么垃圾（可回收物、有害垃圾、厨余垃圾、其他垃圾）。并附上一句不超过20字的解释。不需要客套话，直接给结果。"}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=15)
        result = response.json()
        
        # 解析 AI 的回答
        if 'choices' in result:
            ai_answer = result['choices'][0]['message']['content']
            return f"【{name}】 AI 智能分析结果：\n\n{ai_answer}\n\n*(来源：智谱AI大模型)*"
        else:
            return f"AI 接口返回异常，请检查 API Key 是否填写正确。"
            
    except Exception as e:
        return f"抱歉，本地未收录【{name}】，且 AI 网络连接失败。请检查网络。"


# 3. 网页界面设计 (Streamlit)
st.set_page_config(page_title="智能垃圾分类助手", page_icon="♻️")
st.title("♻️ 智能垃圾分类助手 (AI大模型版)")
st.write("欢迎使用！输入垃圾名称，系统优先查本地库，未收录的将自动呼叫 AI 大脑。")

# 侧边栏展示
with st.sidebar:
    st.header("📚 分类小百科")
    for k, v in garbage_data.items():
        st.subheader(k)
        st.write("、".join(v[:5]) + "等")
    st.info("💡 试试输入本地库没有的词（如：榴莲壳、小龙虾、外星飞船），看看 AI 的回答！")

# 主界面交互
user_input = st.text_input("请输入你要查询的垃圾名称：", placeholder="例如：塑料瓶、小龙虾...")

if st.button("🔍 开始查询"):
    if user_input:
        # 显示加载动画
        with st.spinner('正在查询中，AI思考需要几秒钟...'):
            result = search_garbage(user_input)
        
        # 根据结果展示不同样式
        if "属于" in result or "分析结果" in result:
            st.success(result) 
            if "AI" not in result:
                st.balloons()  # 本地查到就撒花
        else:
            st.warning(result)

# 底部说明
st.markdown("---")
st.caption("基于 Python、Streamlit 及 智谱AI大模型 开发的综合设计大作业")
