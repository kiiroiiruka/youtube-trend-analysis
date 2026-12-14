"""
登録者数別の投稿時間分析 - 24時間分割版
5つの登録者数ティアごとに24時間の投稿分布を棒グラフで表示
"""

import os
import json
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import requests
import time

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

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

print("データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("データを処理しています...")
videos = []
for video in data:
    try:
        published_at = video['snippet'].get('publishedAt', '')
        dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        # JSTに変換（UTC+9）
        jst_hour = (dt.hour + 9) % 24
        
        video_info = {
            'video_id': video['id'],
            'channel_id': video['snippet']['channelId'],
            'hour': jst_hour,  # JST時刻を使用
            'view_count': int(video['statistics'].get('viewCount', 0))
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

# 登録者数をマージ
df['subscriber_count'] = df['channel_id'].map(channel_info)
df_with_subs = df[df['subscriber_count'].notna()].copy()
df_with_subs['subscriber_tier'] = df_with_subs['subscriber_count'].apply(get_subscriber_tier)

print(f"\n登録者数が公開されている動画: {len(df_with_subs)}件")

# 登録者数ランク別のグラフ作成
subscriber_tiers = ['1万未満', '1-10万', '10-100万', '100万-1000万', '1000万以上']
colors = ['#34495e', '#e74c3c', '#f39c12', '#3498db', '#9b59b6']

print("\nグラフを生成しています...")

fig, axes = plt.subplots(3, 2, figsize=(18, 15))
fig.delaxes(axes[2, 1])  # 右下を削除

for idx, tier in enumerate(subscriber_tiers):
    row = idx // 2
    col = idx % 2
    ax = axes[row, col]
    
    tier_df = df_with_subs[df_with_subs['subscriber_tier'] == tier]
    
    if len(tier_df) == 0:
        continue
    
    # 24時間の投稿数と割合を集計
    hour_counts = tier_df['hour'].value_counts().sort_index()
    hour_data = [hour_counts.get(h, 0) for h in range(24)]
    hour_pct = [(hour_counts.get(h, 0) / len(tier_df) * 100 if len(tier_df) > 0 else 0) for h in range(24)]

    # 棒グラフ
    bars = ax.bar(range(24), hour_data, color=colors[idx], edgecolor='black', alpha=0.8, width=0.8)

    # ピーク時刻を強調
    if max(hour_data) > 0:
        max_hour = hour_data.index(max(hour_data))
        bars[max_hour].set_color('coral')
        bars[max_hour].set_edgecolor('darkred')
        bars[max_hour].set_linewidth(2)

    # 件数ラベル（棒の上）と割合ラベル（棒の下）
    for h, bar in enumerate(bars):
        count = hour_data[h]
        pct = hour_pct[h]
        if count > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, f'{count}',
                    ha='center', va='bottom', fontsize=8, color='black', rotation=0)
            ax.text(bar.get_x() + bar.get_width()/2, 1.5, f'{pct:.1f}%',
                    ha='center', va='bottom', fontsize=7, color='dimgray', rotation=0)

    ax.set_title(f'{tier}: {len(tier_df):,}件 | 平均登録者数: {tier_df["subscriber_count"].mean():,.0f}人',
                fontsize=13, fontweight='bold', pad=10)
    ax.set_xlabel('投稿時刻 (JST)', fontsize=11)
    ax.set_ylabel('動画数', fontsize=11)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xticklabels([f'{h}時' for h in range(0, 24, 2)], fontsize=9)
    ax.grid(axis='y', alpha=0.3, linestyle='--')

    # 統計情報をテキストで追加
    avg_views = tier_df['view_count'].mean()
    ax.text(0.98, 0.95, f'平均再生回数: {avg_views:,.0f}回',
           transform=ax.transAxes, fontsize=9,
           verticalalignment='top', horizontalalignment='right',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

# 全体統計を右下に表示
ax_stats = axes[2, 1] = fig.add_subplot(3, 2, 6)
ax_stats.axis('off')

stats_data = [
    ['全体サマリー', ''],
    ['総動画数', f'{len(df_with_subs):,}件'],
    ['', ''],
    ['登録者数別内訳', ''],
]

for tier in subscriber_tiers:
    tier_df = df_with_subs[df_with_subs['subscriber_tier'] == tier]
    percentage = (len(tier_df) / len(df_with_subs)) * 100
    stats_data.append([tier, f'{len(tier_df):,}件 ({percentage:.1f}%)'])

stats_data.append(['', ''])

# 昼の投稿割合
stats_data.append(['昼(12-18時)の投稿割合', ''])
for tier in subscriber_tiers:
    tier_df = df_with_subs[df_with_subs['subscriber_tier'] == tier]
    noon_count = len(tier_df[tier_df['hour'].between(12, 17)])
    noon_pct = (noon_count / len(tier_df)) * 100 if len(tier_df) > 0 else 0
    stats_data.append([tier, f'{noon_pct:.1f}%'])

table = ax_stats.table(cellText=stats_data, cellLoc='left', loc='center', colWidths=[0.6, 0.4])
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2)

# ヘッダー行のスタイル
for i in [0, 3, len(stats_data) - len(subscriber_tiers) - 1]:
    if i < len(stats_data):
        table[(i, 0)].set_facecolor('#E8F4F8')
        table[(i, 1)].set_facecolor('#E8F4F8')
        table[(i, 0)].set_text_props(weight='bold')

plt.suptitle('登録者数別の24時間投稿分布 (ピーク時刻はオレンジで強調)',
            fontsize=16, fontweight='bold', y=0.995)

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/subscriber_time_analysis.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 統計サマリーを出力
print("\n=== 統計サマリー ===")

# 詳細データをCSVに保存するための準備
detailed_data = []

for tier in subscriber_tiers:
    tier_df = df_with_subs[df_with_subs['subscriber_tier'] == tier]
    if len(tier_df) == 0:
        continue
    
    hour_counts = tier_df['hour'].value_counts().sort_index()
    hour_data = [hour_counts.get(h, 0) for h in range(24)]
    
    max_hour = hour_data.index(max(hour_data))
    max_count = max(hour_data)
    max_pct = (max_count / len(tier_df)) * 100
    
    noon_count = len(tier_df[tier_df['hour'].between(12, 17)])
    noon_pct = (noon_count / len(tier_df)) * 100
    
    print(f"\n{tier} ({len(tier_df):,}件):")
    print(f"  ピーク: {max_hour}時台 ({max_count}件, {max_pct:.1f}%)")
    print(f"  昼(12-18時): {noon_pct:.1f}%")
    
    # 詳細な時刻別データを保存
    for hour in range(24):
        count = hour_counts.get(hour, 0)
        percentage = (count / len(tier_df)) * 100 if len(tier_df) > 0 else 0
        detailed_data.append({
            'subscriber_tier': tier,
            'hour': hour,
            'count': count,
            'percentage': percentage,
            'total_videos': len(tier_df)
        })

# 詳細データをCSVに保存
detailed_df = pd.DataFrame(detailed_data)
detailed_csv_path = 'results/subscriber_time_detailed.csv'
detailed_df.to_csv(detailed_csv_path, index=False, encoding='utf-8')
print(f"\n詳細データを保存しました: {detailed_csv_path}")

# 動画リストもCSVに保存（チャンネルIDと登録者数を含む）
df_with_subs_export = df_with_subs[['video_id', 'channel_id', 'hour', 'view_count', 'subscriber_count', 'subscriber_tier']].copy()
videos_csv_path = 'results/subscriber_time_videos.csv'
df_with_subs_export.to_csv(videos_csv_path, index=False, encoding='utf-8')
print(f"動画リストを保存しました: {videos_csv_path}")

print("\n完了!")
