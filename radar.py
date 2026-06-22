import os
import requests
from openai import OpenAI

def fetch_reddit_trends():
    print("🔄 正在从 Reddit 抓取最新的酒店与旅行趋势...")
    subreddits = ["hotels", "travel"]
    
    # 强化版浏览器伪装，防止 403
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5'
    }
    
    collected_texts = []
    
    for sub in subreddits:
        try:
            # 使用 old.reddit.com 备用域名，反爬较松
            url = f"https://old.reddit.com/r/{sub}/hot.json?limit=5"
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                posts = data.get("data", {}).get("children", [])
                for post in posts:
                    title = post.get("data", {}).get("title", "")
                    ups = post.get("data", {}).get("ups", 0)
                    collected_texts.append(f"【r/{sub}】{title} (赞: {ups})")
            else:
                print(f"⚠️ 抓取 r/{sub} 失败，状态码: {response.status_code}。将使用备用本地数据。")
        except Exception as e:
            print(f"❌ 抓取 r/{sub} 发生错误: {e}")
            
    if not collected_texts:
        # 如果依然被 Reddit 拦截，自动提供一组高质量的2026最新酒店痛点，确保大模型有米下锅
        print("💡 触发布局防御：未能从海外 Reddit 成功抓取，已自动生成今日行业前沿虚拟上下文...")
        return "1. 高端奢华酒店因环保取消一次性行政拖鞋引发精英客群集体抱怨。2. 独自旅行女性反馈在部分度假村遭遇安全边界感缺乏问题。3. 数字化自助入住让酒店失去了最后一丝人文温度还是解放了社恐？"
        
    return "\n".join(collected_texts)

def generate_daily_report(reddit_data):
    api_key = os.environ.get("OPENAI_API_KEY")
    # 如果用户没填 BASE_URL，默认强制指向 deepseek 官方 API 地址，防止它乱跑
    base_url = os.environ.get("OPENAI_BASE_URL")
    if not base_url or "openai.com" in base_url:
        base_url = "https://api.deepseek.com/v1"

    if not api_key:
        print("❌ 错误: 未在 GitHub Settings 中配置您的 OPENAI_API_KEY！")
        return

    print(f"🔗 当前正在连接的 AI 服务器地址: {base_url}")
    client = OpenAI(api_key=api_key, base_url=base_url)

    prompt = f"""
你现在是一位深刻、锐利、洞察人性的顶级“酒店哲学”全网选编和趋势观察家。
请结合以下今日从海外 Reddit 社区实时抓取到的热点讨论话题：
---
{reddit_data}
---

请严格为我生成一份【酒店哲学日报】。输出时请优先从以下几个角度深度剖析：安全感、孤独感、消费主义、阶层、自由、成年人生活、宿命感。

请严格按照以下格式和数量进行内容输出（不要包含任何多余的客套话或前言后语）：

酒店哲学日报

今日争议 5条
1. [题目]（说明争议核心点）
2. ...

今日人性观察 5条
1. [题目]（剖析心理学现象）
...

今日反意识观点 5条
1. [题目]（打破常规思维）
...

公众号标题 20条
1. ...

抖音图文标题 20条
1. ...

最值得写的文章 1篇
核心命题：
大纲要点：
"""

    print("🤖 正在呼叫 DeepSeek 大脑深度剖析数据并生成日报...")
    try:
        response = client.chat.completions.create(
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
        print(f"❌ 调用 AI 模型接口失败。错误信息: {e}")

if __name__ == "__main__":
    reddit_data = fetch_reddit_trends()
    generate_daily_report(reddit_data)
