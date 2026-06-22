import os
import requests
from openai import OpenAI

def fetch_reddit_trends():
    """
    自动抓取 Reddit 上关于酒店（r/hotels）和度假（r/travel）板块的最热讨论
    """
    print("🔄 正在从 Reddit 抓取最新的酒店与旅行趋势...")
    
    # 我们同时抓取 hotels 和 travel 两个核心板块
    subreddits = ["hotels", "travel"]
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    collected_texts = []
    
    for sub in subreddits:
        try:
            # 拼接 .json 就能拿到干净的数据，limit=5 代表拿最新的5条热门帖
            url = f"https://www.reddit.com/r/{sub}/hot.json?limit=5"
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                posts = data.get("data", {}).get("children", [])
                
                for post in posts:
                    title = post.get("data", {}).get("title", "")
                    ups = post.get("data", {}).get("ups", 0)
                    # 组合成一段简要的内容
                    collected_texts.append(f"【板块: r/{sub}】标题: {title} (点赞数: {ups})")
            else:
                print(f"⚠️ 抓取 r/{sub} 失败，状态码: {response.status_code}")
        except Exception as e:
            print(f"❌ 抓取 r/{sub} 发生错误: {e}")
            
    if not collected_texts:
        return "未能成功从 Reddit 抓取到今日数据，请基于你掌握的2026行业最新大局观和用户心理进行生成。"
        
    return "\n".join(collected_texts)

def generate_daily_report(reddit_data):
    # 从 GitHub Secrets 里读取配置好的 DeepSeek Key
    api_key = os.environ.get("OPENAI_API_KEY")
    # 如果你用的是国内代理或 DeepSeek 官方，读取这个 URL；默认是 OpenAI
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    
    if not api_key:
        print("❌ 错误: 未在 GitHub Settings 中配置您的 OPENAI_API_KEY！")
        return

    # 初始化 DeepSeek/OpenAI 客户端
    client = OpenAI(api_key=api_key, base_url=base_url)

    # 终极版灵魂提示词
    prompt = f"""
你现在是一位深刻、锐利、洞察人性的顶级“酒店哲学”全网选编和趋势观察家。
请结合以下今日从海外 Reddit 社区实时抓取到的热点讨论话题：
---
{reddit_data}
---

请严格为我生成一份【酒店哲学日报】。

输出时请优先从以下几个角度深度剖析：
- 安全感、孤独感、消费主义、阶层、自由、成年人生活、宿命感。

请严格按照以下格式和数量进行内容输出（不要包含任何多余的客套话或前言后语）：

酒店哲学日报

今日争议 5条
1. [题目]（简要说明争议核心点，为什么会引发讨论）
2. [题目]...
3. ...
4. ...
5. ...

今日人性观察 5条
1. [题目]（剖析高星酒店或特定度假行为背后折射出的人性弱点、痛点或心理学现象）
...

今日反意识观点 5条
1. [题目]（打破常规思维、反鸡汤、反传统旅游定义的酒店消费新锐观点）
...

公众号标题 20条
1. ...
20. ...

抖音图文标题 20条
1. ...
20. ...

最值得写的文章 1篇
核心命题：
大纲要点：
"""

    print("🤖 正在让 DeepSeek 大脑深度剖析数据并生成日报...")
    
    try:
        response = client.chat.completions.create(
            # 如果你配置的是 DeepSeek 官方，模型名改成 deepseek-chat 
            # 如果是其他代理商，按你的模型名字写（例如 gpt-4o 等）
            model="deepseek-chat", 
            messages=[
                {"role": "system", "content": "你是一位深刻、文风高级、洞察人性的选题主编。用中文输出。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        print("\n🎉 === 【你的终极酒店哲学日报】 === \n")
        print(response.choices[0].message.content)
    except Exception as e:
        print(f"❌ 调用 AI 模型接口失败，请检查 Secret 参数是否配置正确。错误信息: {e}")

if __name__ == "__main__":
    reddit_data = fetch_reddit_trends()
    print(f"📊 成功塞给 AI 的原始素材如下：\n{reddit_data}\n" + "-"*30)
    generate_daily_report(reddit_data)
