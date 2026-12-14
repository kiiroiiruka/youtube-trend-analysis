import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import requests
import time

# YouTube Data API設定
API_KEY = os.environ.get('YOUTUBE_API_KEY', '')
BASE_URL = 'https://www.googleapis.com/youtube/v3'

def get_channel_info(channel_ids):
    """チャンネル情報を取得する（最大50件ずつ）"""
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

def get_subscriber_tier(subscriber_count):
    """登録者数のランクを取得"""
    if subscriber_count < 10000:
        return '1万未満'
    elif subscriber_count < 100000:
        return '1-10万'
    elif subscriber_count < 1000000:
        return '10-100万'
    elif subscriber_count < 10000000:
        return '100万-1000万'
    else:
        return '1000万以上'

def get_time_category(published_at):
    """投稿時間を時間帯カテゴリに分類"""
    try:
        dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        # JSTに変換（UTC+9）
        hour = (dt.hour + 9) % 24
        
        if 0 <= hour < 6:
            return '深夜(0-6時)'
        elif 6 <= hour < 12:
            return '朝(6-12時)'
        elif 12 <= hour < 18:
            return '昼(12-18時)'
        else:
            return '夜(18-24時)'
    except:
        return None

# データを読み込む
print("データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# DataFrameに変換
print("データを処理しています...")
videos = []
for video in data:
    try:
        published_at = video['snippet'].get('publishedAt', '')
        time_category = get_time_category(published_at)
        
        if time_category:
            video_info = {
                'video_id': video['id'],
                'channel_id': video['snippet']['channelId'],
                'channel_title': video['snippet']['channelTitle'],
                'view_count': int(video['statistics'].get('viewCount', 0)),
                'published_at': published_at,
                'time_category': time_category
            }
            videos.append(video_info)
    except (KeyError, ValueError):
        continue

df = pd.DataFrame(videos)

print(f"総動画数: {len(df)}件")

# チャンネル情報取得
print("\nチャンネル情報を取得しています...")
unique_channels = df['channel_id'].unique().tolist()
print(f"ユニークなチャンネル数: {len(unique_channels)}件")

channel_info = {}
for i in range(0, len(unique_channels), 50):
    batch = unique_channels[i:i+50]
    batch_info = get_channel_info(batch)
    channel_info.update(batch_info)
    if (i+50) % 500 == 0:
        print(f"  {min(i+50, len(unique_channels))}/{len(unique_channels)} 取得済み")

print(f"  {len(unique_channels)}/{len(unique_channels)} 取得完了")

# チャンネル登録者数をマージ
df['subscriber_count'] = df['channel_id'].map(channel_info)
df_with_subs = df[df['subscriber_count'].notna()].copy()
df_with_subs['subscriber_tier'] = df_with_subs['subscriber_count'].apply(get_subscriber_tier)

print(f"\n登録者数が公開されている動画: {len(df_with_subs)}件")

# 登録者数ランク別の時間帯分析
subscriber_tiers = ['1万未満', '1-10万', '10-100万', '100万-1000万', '1000万以上']
time_order = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']

# 各登録者数ランクごとに分析
results = []
for tier in subscriber_tiers:
    tier_df = df_with_subs[df_with_subs['subscriber_tier'] == tier]
    
    if len(tier_df) < 10:  # 最低動画数のチェック
        continue
    
    time_dist = tier_df['time_category'].value_counts()
    total = len(tier_df)
    
    result = {
        'subscriber_tier': tier,
        'total_videos': total,
        'mean_views': tier_df['view_count'].mean(),
        'median_views': tier_df['view_count'].median(),
        'mean_subs': tier_df['subscriber_count'].mean()
    }
    
    for time_cat in time_order:
        result[f'{time_cat}_count'] = time_dist.get(time_cat, 0)
        result[f'{time_cat}_percent'] = (time_dist.get(time_cat, 0) / total) * 100
    
    results.append(result)

results_df = pd.DataFrame(results)

# 結果を表示
print("\n" + "="*120)
print("チャンネル登録者数別: 投稿時間帯の分布")
print("="*120)
print(f"{'登録者数':<15} {'動画数':>8} {'平均再生回数':>15} {'深夜%':>10} {'朝%':>10} {'昼%':>10} {'夜%':>10}")
print("-"*120)

for _, row in results_df.iterrows():
    print(f"{row['subscriber_tier']:<15} {row['total_videos']:>8} {row['mean_views']:>15,.0f} "
          f"{row['深夜(0-6時)_percent']:>9.1f}% {row['朝(6-12時)_percent']:>9.1f}% "
          f"{row['昼(12-18時)_percent']:>9.1f}% {row['夜(18-24時)_percent']:>9.1f}%")

# 可視化
plt.rcParams['font.family'] = 'MS Gothic'
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

# 各登録者数ランクごとにグラフを生成
for idx, tier in enumerate(subscriber_tiers):
    if idx >= len(axes):
        break
    
    ax = axes[idx]
    tier_df = df_with_subs[df_with_subs['subscriber_tier'] == tier]
    
    if len(tier_df) < 10:
        ax.text(0.5, 0.5, f'データ不足\n({len(tier_df)}件)', 
               ha='center', va='center', fontsize=14)
        ax.set_title(f'{tier}\n動画数: {len(tier_df)}件', fontsize=12, fontweight='bold')
        ax.axis('off')
        continue
    
    # 時間帯別の動画数と平均再生回数
    time_stats = []
    for time_cat in time_order:
        time_videos = tier_df[tier_df['time_category'] == time_cat]
        time_stats.append({
            'time_category': time_cat,
            'count': len(time_videos),
            'mean_views': time_videos['view_count'].mean() if len(time_videos) > 0 else 0,
            'percent': (len(time_videos) / len(tier_df)) * 100
        })
    
    time_stats_df = pd.DataFrame(time_stats)
    
    # 棒グラフ（動画数の割合）
    x = np.arange(len(time_order))
    bars = ax.bar(x, time_stats_df['percent'], color=['#2c3e50', '#e74c3c', '#f39c12', '#3498db'])
    
    ax.set_xlabel('投稿時間帯', fontsize=10)
    ax.set_ylabel('動画の割合 (%)', fontsize=10)
    
    avg_subs = tier_df['subscriber_count'].mean()
    ax.set_title(f'{tier}\n動画数: {len(tier_df)}件 | 平均登録者: {avg_subs:,.0f}人', 
                fontsize=11, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([t.replace('(', '\n(') for t in time_order], fontsize=9)
    ax.set_ylim(0, max(time_stats_df['percent']) * 1.2)
    ax.grid(axis='y', alpha=0.3)
    
    # パーセンテージを棒の上に表示
    for i, (bar, percent, count) in enumerate(zip(bars, time_stats_df['percent'], time_stats_df['count'])):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{percent:.1f}%\n({count}件)',
               ha='center', va='bottom', fontsize=8)

# 最後のサブプロット: 全体のサマリー
ax = axes[-1]
ax.axis('off')

# サマリーテキスト
summary_text = "【全体サマリー】\n\n"
summary_text += f"総動画数: {len(df_with_subs):,}件\n\n"
summary_text += "登録者数ランク別動画数:\n"
for tier in subscriber_tiers:
    count = len(df_with_subs[df_with_subs['subscriber_tier'] == tier])
    percent = (count / len(df_with_subs)) * 100
    summary_text += f"  {tier}: {count:,}件 ({percent:.1f}%)\n"

summary_text += "\n時間帯別投稿数:\n"
for time_cat in time_order:
    count = len(df_with_subs[df_with_subs['time_category'] == time_cat])
    percent = (count / len(df_with_subs)) * 100
    summary_text += f"  {time_cat}: {count:,}件 ({percent:.1f}%)\n"

ax.text(0.1, 0.5, summary_text, fontsize=11, verticalalignment='center',
       family='MS Gothic', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
plt.savefig('results/subscriber_time_analysis.png', dpi=300, bbox_inches='tight')
print("\n保存しました: results/subscriber_time_analysis.png")

# CSVに結果を保存
results_df.to_csv('results/subscriber_time_analysis.csv', index=False, encoding='utf-8-sig')
print("保存しました: results/subscriber_time_analysis.csv")

# 詳細な統計情報を出力
print("\n" + "="*120)
print("各登録者数ランクの詳細統計")
print("="*120)

for tier in subscriber_tiers:
    tier_df = df_with_subs[df_with_subs['subscriber_tier'] == tier]
    if len(tier_df) < 10:
        continue
    
    print(f"\n【{tier}】")
    print(f"  動画数: {len(tier_df):,}件")
    print(f"  平均登録者数: {tier_df['subscriber_count'].mean():,.0f}人")
    print(f"  平均再生回数: {tier_df['view_count'].mean():,.0f}回")
    print(f"  中央値再生回数: {tier_df['view_count'].median():,.0f}回")
    
    print(f"\n  時間帯別分布:")
    for time_cat in time_order:
        time_videos = tier_df[tier_df['time_category'] == time_cat]
        count = len(time_videos)
        percent = (count / len(tier_df)) * 100
        avg_views = time_videos['view_count'].mean() if count > 0 else 0
        print(f"    {time_cat}: {count:>4}件 ({percent:>5.1f}%) | 平均: {avg_views:>12,.0f}回")

print("\n" + "="*120)
print("分析完了!")
print("="*120)
