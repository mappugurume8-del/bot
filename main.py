import os
import re
import discord
import requests

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
TARGET_CHANNEL = os.getenv("TARGET_CHANNEL", "メモ")

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

# URL 抽出用
URL_REGEX = r'(https?://[^\s]+)'

# Google Places API - 店名と住所を取得
def get_place_info(url):
    params = {
        "key": GOOGLE_API_KEY,
        "input": url,
        "inputtype": "url",
        "fields": "name,formatted_address,geometry"
    }
    api_url = "https://maps.googleapis.com/maps/api/place/findplacefromtext/json"
    response = requests.get(api_url, params=params).json()

    if response.get("candidates"):
        c = response["candidates"][0]
        return {
            "name": c.get("name"),
            "address": c.get("formatted_address"),
            "location": c.get("geometry", {}).get("location")
        }
    return None

@client.event
async def on_ready():
    print(f"Bot 起動完了: {client.user}")

@client.event
async def on_message(message):
    # 自分の投稿を無視
    if message.author == client.user:
        return
    
    # チャンネル名が一致するか
    if message.channel.name != TARGET_CHANNEL:
        return
    
    # メッセージからURL抽出
    urls = re.findall(URL_REGEX, message.content)
    if not urls:
        return
    
    for url in urls:
        info = get_place_info(url)
        
        if info:
            # 成功
            reply = (
                f"📍 **店を追加しました！**\n"
                f"**店名:** {info['name']}\n"
                f"**住所:** {info['address']}\n"
            )
        else:
            # 情報取得失敗
            reply = f"⚠️ URL から位置情報を取得できませんでした：\n{url}"
        
        await message.channel.send(reply)

client.run(DISCORD_TOKEN)
