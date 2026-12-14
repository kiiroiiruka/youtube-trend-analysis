"""
1万未満チャンネルの10時台ピークを詳細検証
"""

import os
import json
import pandas as pd
from datetime import datetime
import requests
import time

API_KEY = os.environ.get('YOUTUBE_API_KEY', '')
BASE_URL = 'https://www.googleapis.com/youtube/v3'

def get_channel_info(channel_ids):
    """チャンネル情報を取得"""
    all_channel_info = {}
    
    for i in range(0, len(channel_ids), 50):
        batch = channel_ids[i:i+50]
        channel_ids_str = ','.join(batch)
        
        url = f"{BASE_URL}/channels"
        params = {
            'part': 'statistics',
            'id': channel_ids_str,
            'key': API_KEY
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            for item in data.get('items', []):
                channel_id = item['id']
                stats = item.get('statistics', {})
                subscriber_count = stats.get('subscriberCount')
                
                if subscriber_count:
                    all_channel_info[channel_id] = int(subscriber_count)
            
            time.sleep(0.1)
            
        except Exception as e:
            print(f"エラー: {e}")
            continue
    
    return all_channel_info

print("=== 1万未満チャンネルの10時台ピーク検証 ===\n")

# データ読み込み
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("1. データ処理中...")
videos = []
for video in data:
    try:
        published_at = video['snippet'].get('publishedAt', '')
        dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        # JSTに変換（UTC+9）
        hour = (dt.hour + 9) % 24
        
        video_info = {
            'video_id': video['id'],
            'channel_id': video['snippet']['channelId'],
            'hour': hour,
            'published_at': published_at
        }
        videos.append(video_info)
    except (KeyError, ValueError):
        continue

df = pd.DataFrame(videos)
print(f"   総動画数: {len(df)}件\n")

# チャンネル情報取得（10時台の動画のチャンネルのみ）
hour_10_videos = df[df['hour'] == 10]
print(f"2. 10時台の動画: {len(hour_10_videos)}件")
unique_channels_10 = hour_10_videos['channel_id'].unique()
print(f"   10時台に投稿しているユニークチャンネル数: {len(unique_channels_10)}件\n")

print("3. 10時台投稿チャンネルの登録者数を取得中...")
channel_info = get_channel_info(unique_channels_10.tolist())
print(f"   取得完了: {len(channel_info)}件\n")

# 登録者数をマージ
hour_10_videos = hour_10_videos.copy()
hour_10_videos['subscriber_count'] = hour_10_videos['channel_id'].map(channel_info)
hour_10_with_subs = hour_10_videos[hour_10_videos['subscriber_count'].notna()]

print(f"4. 登録者数が判明した10時台動画: {len(hour_10_with_subs)}件\n")

# 登録者数分布
print("5. 10時台投稿動画の登録者数分布:")
bins = [0, 10000, 100000, 1000000, 10000000, float('inf')]
labels = ['1万未満', '1-10万', '10-100万', '100万-1000万', '1000万以上']
hour_10_with_subs['tier'] = pd.cut(hour_10_with_subs['subscriber_count'], bins=bins, labels=labels, right=False)

tier_counts = hour_10_with_subs['tier'].value_counts().sort_index()
for tier in labels:
    count = tier_counts.get(tier, 0)
    pct = (count / len(hour_10_with_subs)) * 100
    print(f"   {tier}: {count}件 ({pct:.1f}%)")

print("\n6. 1万未満チャンネルの10時台投稿詳細:")
tier_1man = hour_10_with_subs[hour_10_with_subs['tier'] == '1万未満']
print(f"   件数: {len(tier_1man)}件")
print(f"   平均登録者数: {tier_1man['subscriber_count'].mean():.0f}人")
print(f"   登録者数の範囲: {tier_1man['subscriber_count'].min():.0f} - {tier_1man['subscriber_count'].max():.0f}人")

# 全体の1万未満チャンネルを取得
print("\n7. 全データから1万未満チャンネルを分析...")
all_unique_channels = df['channel_id'].unique()
print(f"   全ユニークチャンネル数: {len(all_unique_channels)}件")
print("   全チャンネルの登録者数を取得中（時間がかかります）...")

all_channel_info = {}
for i in range(0, len(all_unique_channels), 50):
    batch = all_unique_channels[i:i+50].tolist()
    batch_info = get_channel_info(batch)
    all_channel_info.update(batch_info)
    if (i+50) % 500 == 0:
        print(f"     {min(i+50, len(all_unique_channels))}/{len(all_unique_channels)} 取得済み")

print(f"     {len(all_unique_channels)}/{len(all_unique_channels)} 取得完了\n")

df['subscriber_count'] = df['channel_id'].map(all_channel_info)
df_with_subs = df[df['subscriber_count'].notna()].copy()

# 1万未満のみ抽出
df_1man = df_with_subs[df_with_subs['subscriber_count'] < 10000]
print(f"8. 1万未満チャンネルの全動画: {len(df_1man)}件")

# 時間帯別分布
hour_dist = df_1man['hour'].value_counts().sort_index()
print("\n9. 1万未満チャンネルの時間帯別投稿数（上位10時間）:")
top_hours = hour_dist.nlargest(10)
for hour, count in top_hours.items():
    pct = (count / len(df_1man)) * 100
    bar = '█' * int(pct)
    print(f"   {hour:2d}時台: {count:3d}件 ({pct:5.1f}%) {bar}")

# 統計的な異常値チェック
print("\n10. 統計的検証:")
mean_count = hour_dist.mean()
std_count = hour_dist.std()
hour_10_count = hour_dist.get(10, 0)
z_score = (hour_10_count - mean_count) / std_count

print(f"   平均投稿数/時間: {mean_count:.1f}件")
print(f"   標準偏差: {std_count:.1f}件")
print(f"   10時台の投稿数: {hour_10_count}件")
print(f"   Zスコア: {z_score:.2f}")

if abs(z_score) > 2:
    print(f"   ⚠️ 10時台は平均から{z_score:.1f}標準偏差離れており、統計的に異常値です")
else:
    print(f"   ✓ 10時台は統計的に正常な範囲内です")

# サンプルチャンネルを確認
print("\n11. 10時台に投稿している1万未満チャンネルのサンプル:")
sample_channels = tier_1man.groupby('channel_id').size().sort_values(ascending=False).head(5)
for channel_id, video_count in sample_channels.items():
    sub_count = tier_1man[tier_1man['channel_id'] == channel_id]['subscriber_count'].iloc[0]
    print(f"   チャンネルID: {channel_id}")
    print(f"     登録者数: {sub_count:.0f}人 | 10時台投稿数: {video_count}件")

print("\n=== 検証完了 ===")
