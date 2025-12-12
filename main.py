import requests
import datetime
import sys

# ==================== 👇 1. 基础配置 (上次填过的不用变) 👇 ====================
APP_ID = "wxef34efd6e4fdda82"  
APP_SECRET = "aedb6de0086d72179739a2ab9a0d7da6"

# 2. 接收消息的人 (在测试号页面的右侧列表，扫码关注后的那个微信号)
USER_OPEN_ID = "ogiW_2Oyikeb0NlfZjQc23glKxMQ"
USER_OPEN_IDS = [
    "ogiW_2Oyikeb0NlfZjQc23glKxMQ",
    "ogiW_2DSFY4ns4eM8Vw-MmUrETGw" 
]
# 3. 模板ID (刚才新增模板后获得的ID)
TEMPLATE_ID = "JTPNSbN3VwcyiLTprgaqj-Jl1uQWvgvrN4TAcUvs0So"
# 纪念日配置
START_DATE = "2025-07-05" 
NEXT_HOLIDAY = "2026-02-17" 

# ==================== 👇 2. 新增配置 (这里填刚才获取的) 👇 ====================
# 高德地图 API Key (选 Web服务)
WEATHER_KEY = "0469d511815c5f01a560d06982b82800" 

# 城市代码 (Adcode)，例如北京是 110000
CITY_CODE = "420100" 

# ==================== 👆 配置结束 👆 ====================

def get_access_token():
    """获取微信 Token"""
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APP_ID}&secret={APP_SECRET}"
    resp = requests.get(url).json()
    if 'access_token' in resp:
        return resp['access_token']
    else:
        print("❌ 微信Token获取失败:", resp)
        sys.exit(1)

def get_weather():
    """获取高德实时天气"""
    url = f"https://restapi.amap.com/v3/weather/weatherInfo?key={WEATHER_KEY}&city={CITY_CODE}&extensions=base"
    try:
        resp = requests.get(url).json()
        if resp['status'] == '1' and resp['lives']:
            live = resp['lives'][0]
            return {
                "city": live['city'],
                "weather": live['weather'],
                "temp": live['temperature'] + "°C",
                "wind": live['winddirection'] + "风"
            }
        else:
            print("❌ 天气获取失败:", resp)
            return None
    except Exception as e:
        print("❌ 天气接口报错:", e)
        return None

def get_weather_tips(weather_str, temp_str):
    """根据天气和温度给一点简单的建议 (你可以自己扩展)"""
    tips = "今天心情也要美美的哦~"
    if "雨" in weather_str:
        tips = "出门记得带伞，别淋湿了☔️"
    elif int(temp_str.replace("°C", "")) < 10:
        tips = "外面很冷，多穿点衣服🧥"
    elif int(temp_str.replace("°C", "")) > 30:
        tips = "天气太热了，注意防晒💧"
    return tips

def calculate_days():
    """计算日期"""
    today = datetime.date.today()
    start_date = datetime.datetime.strptime(START_DATE, "%Y-%m-%d").date()
    love_days = (today - start_date).days
    
    holiday_date = datetime.datetime.strptime(NEXT_HOLIDAY, "%Y-%m-%d").date()
    holiday_left = (holiday_date - today).days
    return love_days, holiday_left

# ==================== 👇 修改发送函数的逻辑 👇 ====================
def send_wechat_message():
    token = get_access_token()
    weather_data = get_weather()
    
    if not weather_data:
        return

    love_days, holiday_left = calculate_days()
    today_str = datetime.date.today().strftime("%Y年%m月%d日")
    advice = get_weather_tips(weather_data['weather'], weather_data['temp'])

    # 👇 核心变化：通过循环，给列表里的每个人都发一遍
    for user_id in USER_OPEN_IDS:
        data = {
            "touser": user_id,  # 这里变成了动态的 user_id
            "template_id": TEMPLATE_ID,
            "data": {
                "date": {"value": today_str, "color": "#173177"},
                "city": {"value": weather_data['city'], "color": "#173177"},
                "weather": {"value": weather_data['weather'], "color": "#FF8C00"},
                "temperature": {"value": weather_data['temp'], "color": "#173177"},
                "advice": {"value": advice, "color": "#FF0000"},
                "love_days": {"value": str(love_days), "color": "#FF1493"},
                "birthday_left": {"value": str(holiday_left), "color": "#173177"}
            }
        }

        send_url = f"https://api.weixin.qq.com/cgi-bin/message/template/send?access_token={token}"
        resp = requests.post(send_url, json=data).json()
        
        if resp['errcode'] == 0:
            print(f"✅ 给 {user_id[-4:]} 发送成功！") # 打印ID后4位确认
        else:
            print(f"❌ 给 {user_id[-4:]} 发送失败:", resp)

if __name__ == "__main__":
    send_wechat_message()