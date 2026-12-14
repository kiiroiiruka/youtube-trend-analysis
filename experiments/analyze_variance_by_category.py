import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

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

# 既存のCSVから読み込み(チャンネル情報は既に取得済み)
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
            'category_id': video['snippet']['categoryId'],
            'view_count': int(video['statistics'].get('viewCount', 0))
        }
        videos.append(video_info)
    except (KeyError, ValueError):
        continue

df = pd.DataFrame(videos)

# カテゴリー名を追加
df['category_name'] = df['category_id'].map(CATEGORY_NAMES)
df = df[df['category_name'].notna()]

# 保存されたチャンネル情報を読み込む
channel_stats = pd.read_csv('results/duration_category_analysis/category_subscriber_correlation_stats.csv')
print(f"対象カテゴリー: {len(channel_stats)}件")

# チャンネル情報をマージするため、再度API呼び出しが必要
# ここでは既に取得したデータを使う想定で、簡易版として処理
import requests
import time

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

# チャンネル情報取得(キャッシュがあれば使用)
print("\nチャンネル情報を取得しています...")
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
df_with_subs['subscriber_tier'] = df_with_subs['subscriber_count'].apply(get_subscriber_tier)

print(f"\n登録者数が公開されている動画: {len(df_with_subs)}件")

# カテゴリーごとのバラつき指標を計算
variance_results = []

for category_id in sorted(df_with_subs['category_id'].unique()):
    category_df = df_with_subs[df_with_subs['category_id'] == category_id].copy()
    category_name = CATEGORY_NAMES[category_id]
    
    if len(category_df) < 30:
        continue
    
    # 全体の統計
    mean_views = category_df['view_count'].mean()
    std_views = category_df['view_count'].std()
    cv = (std_views / mean_views) * 100  # 変動係数(%)
    
    # 四分位範囲
    q1 = category_df['view_count'].quantile(0.25)
    q3 = category_df['view_count'].quantile(0.75)
    iqr = q3 - q1
    
    # 最大値と最小値の比率
    max_views = category_df['view_count'].max()
    min_views = category_df['view_count'].min()
    max_min_ratio = max_views / max_views if min_views == 0 else max_views / min_views
    
    # 登録者数ランク別のバラつき
    tier_variance = []
    for tier in ['1万未満', '1-10万', '10-100万', '100万-1000万', '1000万以上']:
        tier_df = category_df[category_df['subscriber_tier'] == tier]
        if len(tier_df) >= 5:
            tier_cv = (tier_df['view_count'].std() / tier_df['view_count'].mean()) * 100
            tier_variance.append(tier_cv)
        else:
            tier_variance.append(np.nan)
    
    variance_results.append({
        'category_id': category_id,
        'category_name': category_name,
        'video_count': len(category_df),
        'mean_views': mean_views,
        'std_views': std_views,
        'cv': cv,  # 変動係数
        'iqr': iqr,
        'max_min_ratio': max_min_ratio,
        'tier_cv_under10k': tier_variance[0],
        'tier_cv_10to100k': tier_variance[1],
        'tier_cv_100kto1m': tier_variance[2],
        'tier_cv_1to10m': tier_variance[3],
        'tier_cv_over10m': tier_variance[4]
    })

variance_df = pd.DataFrame(variance_results)

# 結果表示
print("\n" + "="*100)
print("各カテゴリーの再生回数のバラつき指標")
print("="*100)
print(f"{'カテゴリー':<25} {'動画数':>8} {'変動係数':>10} {'IQR':>12} {'格差':>8}")
print("-"*100)

for _, row in variance_df.sort_values('cv', ascending=False).iterrows():
    print(f"{row['category_name']:<25} {row['video_count']:>8} {row['cv']:>9.1f}% "
          f"{row['iqr']:>11,.0f} {row['max_min_ratio']:>7.1f}x")

# 可視化
plt.rcParams['font.family'] = 'MS Gothic'
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. 変動係数のランキング
ax1 = axes[0, 0]
sorted_df = variance_df.sort_values('cv', ascending=False)
colors = plt.cm.Reds(np.linspace(0.4, 0.9, len(sorted_df)))
ax1.barh(range(len(sorted_df)), sorted_df['cv'], color=colors)
ax1.set_yticks(range(len(sorted_df)))
ax1.set_yticklabels(sorted_df['category_name'])
ax1.set_xlabel('変動係数 (%)', fontsize=12)
ax1.set_title('カテゴリー別: 再生回数のバラつき\n(変動係数 = 標準偏差/平均×100)', 
             fontsize=14, fontweight='bold')
ax1.grid(axis='x', alpha=0.3)

# 2. 登録者数ランク別の変動係数(ヒートマップ風)
ax2 = axes[0, 1]
tier_data = variance_df[['tier_cv_under10k', 'tier_cv_10to100k', 'tier_cv_100kto1m', 
                          'tier_cv_1to10m', 'tier_cv_over10m']].values
tier_labels = ['1万未満', '1-10万', '10-100万', '100万-1000万', '1000万以上']

# データがあるカテゴリーのみプロット
valid_categories = []
valid_tier_data = []
for idx, row in variance_df.iterrows():
    if not np.isnan(tier_data[variance_df.index.get_loc(idx)]).all():
        valid_categories.append(row['category_name'])
        valid_tier_data.append(tier_data[variance_df.index.get_loc(idx)])

if valid_tier_data:
    im = ax2.imshow(valid_tier_data, cmap='YlOrRd', aspect='auto')
    ax2.set_xticks(range(5))
    ax2.set_xticklabels(tier_labels, rotation=45, ha='right')
    ax2.set_yticks(range(len(valid_categories)))
    ax2.set_yticklabels(valid_categories)
    ax2.set_title('登録者数ランク別の変動係数\n(濃い色 = バラつき大)', fontsize=14, fontweight='bold')
    plt.colorbar(im, ax=ax2, label='変動係数 (%)')

# 3. カテゴリー別の安定性ランキング（変動係数）
ax3 = axes[1, 0]
sorted_df_cv = variance_df.sort_values('cv', ascending=True)
# 変動係数で色分け
colors_cv = []
for cv in sorted_df_cv['cv']:
    if cv < 200:
        colors_cv.append('#2ca02c')  # 安定（緑）
    elif cv < 350:
        colors_cv.append('#ff7f0e')  # 中間（オレンジ）
    else:
        colors_cv.append('#d62728')  # 不安定（赤）

ax3.barh(range(len(sorted_df_cv)), sorted_df_cv['cv'], color=colors_cv, edgecolor='black', linewidth=0.5)
ax3.set_yticks(range(len(sorted_df_cv)))
ax3.set_yticklabels(sorted_df_cv['category_name'])
ax3.set_xlabel('変動係数 (%)', fontsize=12)
ax3.set_title('カテゴリー別: 再生回数の安定性ランキング\n(緑=安定 / オレンジ=中間 / 赤=不安定)', fontsize=14, fontweight='bold')
ax3.axvline(x=200, color='green', linestyle='--', alpha=0.5, linewidth=1)
ax3.axvline(x=350, color='red', linestyle='--', alpha=0.5, linewidth=1)
ax3.grid(axis='x', alpha=0.3)
# 値を表示
for i, (_, row) in enumerate(sorted_df_cv.iterrows()):
    ax3.text(row['cv'] + 10, i, f"{row['cv']:.0f}%",
            va='center', fontsize=8, fontweight='bold')

# 4. カテゴリー別の箱ひげ図(上位6カテゴリー)
ax4 = axes[1, 1]
top_categories = variance_df.nlargest(6, 'video_count')
box_data = []
box_labels = []
for _, row in top_categories.iterrows():
    category_views = df_with_subs[df_with_subs['category_id'] == row['category_id']]['view_count']
    box_data.append(category_views)
    box_labels.append(row['category_name'])

bp = ax4.boxplot(box_data, labels=box_labels, patch_artist=True)
for patch in bp['boxes']:
    patch.set_facecolor('lightcoral')
ax4.set_ylabel('再生回数', fontsize=12)
ax4.set_yscale('log')
ax4.set_title('主要カテゴリーの再生回数分布\n(対数スケール)', fontsize=14, fontweight='bold')
ax4.tick_params(axis='x', rotation=45)
ax4.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('results/duration_category_analysis/category_variance_analysis.png', 
            dpi=300, bbox_inches='tight')
print("\n保存しました: results/duration_category_analysis/category_variance_analysis.png")

# CSV保存
variance_df.to_csv('results/duration_category_analysis/category_variance_stats.csv', 
                   index=False, encoding='utf-8-sig')
print("保存しました: results/duration_category_analysis/category_variance_stats.csv")

print("\n" + "="*100)
print("分析完了!")
print("="*100)
print("\n【解釈ガイド】")
print("・変動係数が高い = 伸びる動画と伸びない動画の差が激しい")
print("・変動係数が低い = 再生回数が安定している")
print("・IQRが大きい = 中央50%のデータでも大きな差がある")
