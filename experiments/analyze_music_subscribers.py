# -*- coding: utf-8 -*-
"""
チャンネル登録者数を取得して、Musicカテゴリーの再生回数との関係を分析
"""
import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import requests
from scipy import stats

# 日本語フォントの設定
plt.rcParams['font.family'] = 'MS Gothic'
plt.rcParams['axes.unicode_minus'] = False

# YouTube Data API v3の設定
API_KEY = os.environ.get('YOUTUBE_API_KEY', '')
BASE_URL = 'https://www.googleapis.com/youtube/v3'

# カテゴリーIDとカテゴリー名の対応
CATEGORY_NAMES = {
    '1': 'Film & Animation',
    '2': 'Autos & Vehicles',
    '10': 'Music',
    '15': 'Pets & Animals',
    '17': 'Sports',
    '19': 'Travel & Events',
    '20': 'Gaming',
    '22': 'People & Blogs',
    '23': 'Comedy',
    '24': 'Entertainment',
    '25': 'News & Politics',
    '26': 'Howto & Style',
    '27': 'Education',
    '28': 'Science & Technology',
    '29': 'Nonprofits & Activism'
}

def get_channel_info(channel_ids):
    """
    チャンネルIDのリストからチャンネル情報を取得
    """
    channel_info = {}
    
    # APIは一度に50個までしか取得できないので、50個ずつに分割
    batch_size = 50
    for i in range(0, len(channel_ids), batch_size):
        batch = channel_ids[i:i + batch_size]
        
        url = f"{BASE_URL}/channels"
        params = {
            'part': 'statistics',
            'id': ','.join(batch),
            'key': API_KEY
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if 'items' in data:
                for item in data['items']:
                    channel_id = item['id']
                    subscriber_count = item['statistics'].get('subscriberCount', '0')
                    # 登録者数が非公開の場合は0になる
                    channel_info[channel_id] = int(subscriber_count) if subscriber_count else 0
                    
            print(f"  {len(channel_info)}/{len(channel_ids)} チャンネル情報を取得済み")
                    
        except Exception as e:
            print(f"エラーが発生しました: {e}")
            continue
    
    return channel_info

print("データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    videos = json.load(f)

print("Musicカテゴリーの動画を抽出しています...")
music_videos = []
for video in videos:
    try:
        category_id = video['snippet'].get('categoryId', '')
        if category_id == '10':  # Music
            music_videos.append({
                'videoId': video['id'],
                'channelId': video['snippet']['channelId'],
                'channelTitle': video['snippet']['channelTitle'],
                'title': video['snippet']['title'],
                'viewCount': int(video['statistics'].get('viewCount', 0)),
                'likeCount': int(video['statistics'].get('likeCount', 0)),
            })
    except Exception as e:
        continue

print(f"Musicカテゴリーの動画: {len(music_videos)}件")

# ユニークなチャンネルIDを取得
unique_channel_ids = list(set([v['channelId'] for v in music_videos]))
print(f"\nユニークなチャンネル数: {len(unique_channel_ids)}件")

print("\nチャンネル登録者数を取得しています...")
channel_info = get_channel_info(unique_channel_ids)

# データを結合
print("\nデータを結合しています...")
for video in music_videos:
    video['subscriberCount'] = channel_info.get(video['channelId'], 0)

# データフレームに変換
df = pd.DataFrame(music_videos)

# 登録者数が0(非公開)の動画を除外
df = df[df['subscriberCount'] > 0]
print(f"登録者数が公開されている動画: {len(df)}件")

# 統計情報
print("\n" + "="*80)
print("基本統計情報")
print("="*80)
print(f"平均再生回数: {df['viewCount'].mean():,.0f}回")
print(f"平均登録者数: {df['subscriberCount'].mean():,.0f}人")
print(f"中央値再生回数: {df['viewCount'].median():,.0f}回")
print(f"中央値登録者数: {df['subscriberCount'].median():,.0f}人")

# 相関分析
correlation = df['subscriberCount'].corr(df['viewCount'])
print(f"\n登録者数と再生回数の相関係数: {correlation:.4f}")

# Spearmanの順位相関(外れ値に強い)
spearman_corr, spearman_p = stats.spearmanr(df['subscriberCount'], df['viewCount'])
print(f"Spearman順位相関係数: {spearman_corr:.4f} (p={spearman_p:.6f})")

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(16, 14))
fig.suptitle('Musicカテゴリー: チャンネル登録者数と再生回数の関係', 
             fontsize=16, fontweight='bold')

# 1. 散布図(通常スケール)
ax1 = axes[0, 0]
ax1.scatter(df['subscriberCount'], df['viewCount'], alpha=0.5, s=30, color='purple')
ax1.set_xlabel('チャンネル登録者数', fontsize=12)
ax1.set_ylabel('再生回数', fontsize=12)
ax1.set_title(f'散布図 (通常スケール)\n相関係数: {correlation:.4f}', fontsize=13, fontweight='bold')
ax1.grid(alpha=0.3)

# トレンドライン
z = np.polyfit(df['subscriberCount'], df['viewCount'], 1)
p = np.poly1d(z)
ax1.plot(df['subscriberCount'], p(df['subscriberCount']), "r--", alpha=0.8, linewidth=2)

# 2. 散布図(対数スケール)
ax2 = axes[0, 1]
ax2.scatter(df['subscriberCount'], df['viewCount'], alpha=0.5, s=30, color='blue')
ax2.set_xscale('log')
ax2.set_yscale('log')
ax2.set_xlabel('チャンネル登録者数 (対数)', fontsize=12)
ax2.set_ylabel('再生回数 (対数)', fontsize=12)
ax2.set_title(f'散布図 (対数スケール)\nSpearman相関: {spearman_corr:.4f}', fontsize=13, fontweight='bold')
ax2.grid(alpha=0.3, which='both')

# 3. 登録者数帯別の平均再生回数
ax3 = axes[1, 0]
# 登録者数を区分
bins = [0, 10000, 100000, 1000000, 10000000, float('inf')]
labels = ['1万未満', '1-10万', '10-100万', '100万-1000万', '1000万以上']
df['subscriber_group'] = pd.cut(df['subscriberCount'], bins=bins, labels=labels)

group_stats = df.groupby('subscriber_group', observed=True)['viewCount'].agg(['mean', 'median', 'count'])
x_pos = np.arange(len(group_stats))

bars = ax3.bar(x_pos, group_stats['mean'], alpha=0.7, color='orange', label='平均')
ax3.bar(x_pos, group_stats['median'], alpha=0.7, color='green', label='中央値', width=0.5)

ax3.set_xticks(x_pos)
ax3.set_xticklabels(group_stats.index, rotation=45, ha='right')
ax3.set_ylabel('再生回数', fontsize=12)
ax3.set_title('登録者数帯別 平均・中央値再生回数', fontsize=13, fontweight='bold')
ax3.legend()
ax3.grid(axis='y', alpha=0.3)

# 値をバーの上に表示
for i, (bar, count) in enumerate(zip(bars, group_stats['count'])):
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(height/1000)}K\n({int(count)}件)',
            ha='center', va='bottom', fontsize=9)

# 4. 箱ひげ図
ax4 = axes[1, 1]
plot_data = [df[df['subscriber_group'] == label]['viewCount'].values 
             for label in labels if label in df['subscriber_group'].values]
valid_labels = [label for label in labels if label in df['subscriber_group'].values]

bp = ax4.boxplot(plot_data, 
                 labels=valid_labels,
                 patch_artist=True,
                 showmeans=True,
                 meanprops=dict(marker='D', markerfacecolor='red', markersize=6))

# 色設定
colors = plt.cm.Set3(np.linspace(0, 1, len(plot_data)))
for patch, color in zip(bp['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

ax4.set_xticklabels(valid_labels, rotation=45, ha='right')
ax4.set_ylabel('再生回数', fontsize=12)
ax4.set_title('登録者数帯別 再生回数の分布', fontsize=13, fontweight='bold')
ax4.set_yscale('log')
ax4.grid(axis='y', alpha=0.3, which='both')

plt.tight_layout()
plt.savefig('results/duration_category_analysis/music_subscriber_analysis.png', 
            dpi=300, bbox_inches='tight')
print("\n保存しました: results/duration_category_analysis/music_subscriber_analysis.png")

# トップ10チャンネル
print("\n" + "="*80)
print("再生回数トップ10の動画")
print("="*80)
top_10 = df.nlargest(10, 'viewCount')[['title', 'channelTitle', 'viewCount', 'subscriberCount']]
for idx, row in top_10.iterrows():
    print(f"{row['title'][:50]}")
    print(f"  チャンネル: {row['channelTitle']}")
    print(f"  再生回数: {row['viewCount']:,}回")
    print(f"  登録者数: {row['subscriberCount']:,}人")
    print()

print("="*80)
print("分析完了!")
print("="*80)
