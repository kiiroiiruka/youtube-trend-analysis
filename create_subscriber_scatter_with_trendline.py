import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
import requests
import time

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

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
                stats_data = item.get('statistics', {})
                subscriber_count = stats_data.get('subscriberCount')
                
                if subscriber_count:
                    all_channel_info[channel_id] = int(subscriber_count)
            
            time.sleep(0.1)
            
        except Exception as e:
            print(f"エラー: {e}")
            continue
    
    return all_channel_info

# データ読み込み
print("データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# DataFrameに変換
print("データを処理しています...")
videos = []
for video in data:
    try:
        video_info = {
            'video_id': video['id'],
            'channel_id': video['snippet']['channelId'],
            'channel_title': video['snippet']['channelTitle'],
            'category': video['snippet']['categoryId'],
            'view_count': int(video['statistics'].get('viewCount', 0))
        }
        videos.append(video_info)
    except (KeyError, ValueError):
        continue

df = pd.DataFrame(videos)

# カテゴリー名マッピング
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

df['category_name'] = df['category'].map(CATEGORY_NAMES)
df = df[df['category_name'].notna()]

# チャンネル情報取得
print("\nチャンネル登録者数を取得しています...")
unique_channels = df['channel_id'].unique().tolist()
channel_info = {}

for i in range(0, len(unique_channels), 50):
    batch = unique_channels[i:i+50]
    batch_info = get_channel_info(batch)
    channel_info.update(batch_info)
    if (i+50) % 500 == 0:
        print(f"  {min(i+50, len(unique_channels))}/{len(unique_channels)} 取得済み")

print(f"  {len(unique_channels)}/{len(unique_channels)} 取得完了")

# マージ
df['subscriber_count'] = df['channel_id'].map(channel_info)
df_with_subs = df[df['subscriber_count'].notna()].copy()

print(f"\n登録者数が公開されている動画: {len(df_with_subs)}件")

# 動画数が多い上位6カテゴリーを取得
category_counts = df_with_subs['category_name'].value_counts()
top_6_categories = category_counts.head(6).index.tolist()

print(f"対象カテゴリー: {top_6_categories}")
print(f"グラフを作成中...")

# 2行3列のサブプロット
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

for idx, category in enumerate(top_6_categories):
    ax = axes[idx]
    category_df = df_with_subs[df_with_subs['category_name'] == category].copy()
    
    # 0の値を除外(対数スケールでは0は表示できない)
    category_df = category_df[(category_df['subscriber_count'] > 0) & (category_df['view_count'] > 0)]
    
    if len(category_df) < 2:
        ax.text(0.5, 0.5, f'{category}\nデータ不足',
               ha='center', va='center', fontsize=12)
        ax.set_xticks([])
        ax.set_yticks([])
        continue
    
    # 散布図(両対数スケール)
    ax.scatter(category_df['subscriber_count'], category_df['view_count'],
              alpha=0.5, s=60, color='#3498db', edgecolors='black', linewidth=0.3)
    
    # 対数スケールを設定
    ax.set_xscale('log')
    ax.set_yscale('log')
    
    # トレンドライン(両対数スケール用)
    log_subs = np.log10(category_df['subscriber_count'])
    log_views = np.log10(category_df['view_count'])
    
    # 線形回帰(対数スケール上で)
    z = np.polyfit(log_subs, log_views, 1)
    p = np.poly1d(z)
    
    x_trend = np.logspace(np.log10(category_df['subscriber_count'].min()), 
                          np.log10(category_df['subscriber_count'].max()), 100)
    y_trend = 10 ** p(np.log10(x_trend))
    
    # トレンドラインを太くしてはっきり表示
    ax.plot(x_trend, y_trend, "r-", linewidth=3.5, alpha=0.9, label=f'傾き: {z[0]:.2f}')
    
    # スピアマン相関係数を計算
    spearman_corr, p_value = stats.spearmanr(category_df['subscriber_count'], 
                                              category_df['view_count'])
    
    # p値の表示を調整
    if p_value < 0.001:
        p_str = "p<0.001"
    else:
        p_str = f"p={p_value:.3f}"
    
    # タイトルに情報を含める
    ax.set_title(f'{category}\n動画数: {len(category_df)}件\nSpearman: {spearman_corr:.3f} ({p_str})',
                fontsize=11, fontweight='bold')
    
    ax.set_xlabel('チャンネル登録者数', fontsize=10)
    ax.set_ylabel('再生回数', fontsize=10)
    ax.grid(True, alpha=0.3, which='both')
    ax.legend(loc='upper left', fontsize=9)

plt.suptitle('主要6カテゴリーのチャンネル登録者数と再生回数の関係(両対数グラフ)', 
             fontsize=16, fontweight='bold', y=0.995)
plt.tight_layout()
plt.savefig('results/duration_category_analysis/top6_categories_subscriber_scatter_with_trendline.png', 
            dpi=300, bbox_inches='tight')
print("保存しました: results/duration_category_analysis/top6_categories_subscriber_scatter_with_trendline.png")

plt.close()

# 統計情報も表示
print("\n" + "="*100)
print("各カテゴリーの統計情報(チャンネル登録者数 vs 再生回数)")
print("="*100)

for category in top_6_categories:
    category_df = df_with_subs[df_with_subs['category_name'] == category].copy()
    category_df = category_df[(category_df['subscriber_count'] > 0) & (category_df['view_count'] > 0)]
    
    if len(category_df) >= 2:
        spearman_corr, p_value = stats.spearmanr(category_df['subscriber_count'], 
                                                  category_df['view_count'])
        
        print(f"\n【{category}】")
        print(f"  動画数: {len(category_df)}件")
        print(f"  スピアマン相関係数: {spearman_corr:.3f}")
        print(f"  p値: {p_value:.6f}")
        print(f"  登録者数範囲: {int(category_df['subscriber_count'].min()):,}人 ~ {int(category_df['subscriber_count'].max()):,}人")
        print(f"  再生回数範囲: {int(category_df['view_count'].min()):,}回 ~ {int(category_df['view_count'].max()):,}回")

print("\n" + "="*100)
print("グラフ作成完了!")
print("="*100)
