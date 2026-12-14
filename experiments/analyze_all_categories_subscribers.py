import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
import requests
import time

# YouTube Data API設定
API_KEY = os.environ.get('YOUTUBE_API_KEY', '')
BASE_URL = 'https://www.googleapis.com/youtube/v3'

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

def get_channel_info(channel_ids):
    """チャンネル情報を取得する（最大50件ずつ）"""
    all_channel_info = {}
    
    # 50件ずつに分割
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
                
                # subscriberCountが非公開の場合はNoneになる
                if subscriber_count:
                    all_channel_info[channel_id] = int(subscriber_count)
            
            # API制限を考慮して少し待機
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

# データを読み込む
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

# 不明なカテゴリーを除外
df = df[df['category_name'].notna()]

print(f"総動画数: {len(df)}件")
print(f"カテゴリー数: {df['category_id'].nunique()}件")

# 全チャンネルのユニークIDを取得
print("\n全チャンネルの登録者数を取得しています...")
unique_channels = df['channel_id'].unique().tolist()
print(f"ユニークなチャンネル数: {len(unique_channels)}件")

channel_info = {}
for i in range(0, len(unique_channels), 50):
    batch = unique_channels[i:i+50]
    batch_info = get_channel_info(batch)
    channel_info.update(batch_info)
    print(f"  {min(i+50, len(unique_channels))}/{len(unique_channels)} チャンネル情報を取得済み")

# チャンネル登録者数をマージ
df['subscriber_count'] = df['channel_id'].map(channel_info)

# 登録者数が取得できた動画のみを対象
df_with_subs = df[df['subscriber_count'].notna()].copy()
print(f"\n登録者数が公開されている動画: {len(df_with_subs)}件")

# 登録者数のランクを追加
df_with_subs['subscriber_tier'] = df_with_subs['subscriber_count'].apply(get_subscriber_tier)

# カテゴリーごとに分析
results = []
for category_id in sorted(df_with_subs['category_id'].unique()):
    category_df = df_with_subs[df_with_subs['category_id'] == category_id].copy()
    category_name = CATEGORY_NAMES[category_id]
    
    # 最低動画数のチェック（相関係数を計算するために最低30件必要）
    if len(category_df) < 30:
        continue
    
    # 相関係数を計算
    pearson_corr, pearson_p = stats.pearsonr(category_df['subscriber_count'], category_df['view_count'])
    spearman_corr, spearman_p = stats.spearmanr(category_df['subscriber_count'], category_df['view_count'])
    
    results.append({
        'category_id': category_id,
        'category_name': category_name,
        'video_count': len(category_df),
        'pearson_corr': pearson_corr,
        'pearson_p': pearson_p,
        'spearman_corr': spearman_corr,
        'spearman_p': spearman_p,
        'mean_views': category_df['view_count'].mean(),
        'median_views': category_df['view_count'].median(),
        'mean_subs': category_df['subscriber_count'].mean(),
        'median_subs': category_df['subscriber_count'].median()
    })

results_df = pd.DataFrame(results)

# 結果を表示
print("\n" + "="*100)
print("各カテゴリーの登録者数と再生回数の相関")
print("="*100)
print(f"{'カテゴリー':<25} {'動画数':>8} {'Pearson':>8} {'Spearman':>8} {'有意性':>8}")
print("-"*100)

for _, row in results_df.sort_values('spearman_corr', ascending=False).iterrows():
    sig = '***' if row['spearman_p'] < 0.001 else ('**' if row['spearman_p'] < 0.01 else ('*' if row['spearman_p'] < 0.05 else 'n.s.'))
    print(f"{row['category_name']:<25} {row['video_count']:>8} {row['pearson_corr']:>8.3f} {row['spearman_corr']:>8.3f} {sig:>8}")

# 可視化:相関係数の比較
plt.rcParams['font.family'] = 'MS Gothic'
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. Spearman相関係数の棒グラフ
ax1 = axes[0, 0]
sorted_df = results_df.sort_values('spearman_corr', ascending=False)
colors = ['red' if x < 0.001 else 'orange' for x in sorted_df['spearman_p']]
ax1.barh(range(len(sorted_df)), sorted_df['spearman_corr'], color=colors)
ax1.set_yticks(range(len(sorted_df)))
ax1.set_yticklabels(sorted_df['category_name'])
ax1.set_xlabel('Spearman順位相関係数', fontsize=12)
ax1.set_title('カテゴリー別: 登録者数と再生回数の相関 (Spearman)', fontsize=14, fontweight='bold')
ax1.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
ax1.grid(axis='x', alpha=0.3)

# 2. 知名度依存度ランキング（Spearman相関係数）
ax2 = axes[0, 1]
sorted_df2 = results_df.sort_values('spearman_corr', ascending=True)
# 相関係数の強さで色分け
colors = []
for corr in sorted_df2['spearman_corr']:
    if corr >= 0.5:
        colors.append('#d62728')  # 高依存（赤）
    elif corr >= 0.4:
        colors.append('#ff7f0e')  # 中依存（オレンジ）
    else:
        colors.append('#2ca02c')  # 低依存（緑）

ax2.barh(range(len(sorted_df2)), sorted_df2['spearman_corr'], color=colors, edgecolor='black', linewidth=0.5)
ax2.set_yticks(range(len(sorted_df2)))
ax2.set_yticklabels(sorted_df2['category_name'])
ax2.set_xlabel('知名度依存度 (Spearman相関係数)', fontsize=12)
ax2.set_title('カテゴリー別: 知名度依存度ランキング\n(緑=低依存 / オレンジ=中依存 / 赤=高依存)', fontsize=14, fontweight='bold')
ax2.axvline(x=0.3, color='green', linestyle='--', alpha=0.5, linewidth=1)
ax2.axvline(x=0.5, color='red', linestyle='--', alpha=0.5, linewidth=1)
ax2.grid(axis='x', alpha=0.3)
# 値を表示
for i, (_, row) in enumerate(sorted_df2.iterrows()):
    ax2.text(row['spearman_corr'] + 0.01, i, f"{row['spearman_corr']:.3f}",
            va='center', fontsize=8, fontweight='bold')

# 3. カテゴリー別の中央値登録者数
ax3 = axes[1, 0]
sorted_df = results_df.sort_values('median_subs', ascending=False)
ax3.barh(range(len(sorted_df)), sorted_df['median_subs']/10000, color='steelblue')
ax3.set_yticks(range(len(sorted_df)))
ax3.set_yticklabels(sorted_df['category_name'])
ax3.set_xlabel('中央値登録者数 (万人)', fontsize=12)
ax3.set_title('カテゴリー別: チャンネル登録者数の中央値', fontsize=14, fontweight='bold')
ax3.grid(axis='x', alpha=0.3)

# 4. カテゴリー別の平均vs中央値比較（外れ値の影響を可視化）
ax4 = axes[1, 1]
sorted_df3 = results_df.sort_values('mean_views', ascending=False)
x = np.arange(len(sorted_df3))
width = 0.35

bars1 = ax4.barh(x - width/2, sorted_df3['mean_views']/10000, width,
                 label='平均', color='coral', alpha=0.8, edgecolor='black', linewidth=0.5)
bars2 = ax4.barh(x + width/2, sorted_df3['median_views']/10000, width,
                 label='中央値', color='steelblue', alpha=0.8, edgecolor='black', linewidth=0.5)

ax4.set_yticks(x)
ax4.set_yticklabels(sorted_df3['category_name'])
ax4.set_xlabel('再生回数 (万回)', fontsize=12)
ax4.set_title('カテゴリー別: 平均vs中央値の比較\n(差が大きい=外れ値の影響大)', fontsize=14, fontweight='bold')
ax4.legend(fontsize=10)
ax4.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig('results/duration_category_analysis/all_categories_subscriber_correlation.png', 
            dpi=300, bbox_inches='tight')
print("\n保存しました: results/duration_category_analysis/all_categories_subscriber_correlation.png")

# カテゴリー別の詳細グラフを生成(上位6カテゴリー)
top_categories = results_df.nlargest(6, 'video_count')

plt.rcParams['font.family'] = 'MS Gothic'
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

for idx, (_, row) in enumerate(top_categories.iterrows()):
    category_id = row['category_id']
    category_name = row['category_name']
    category_df = df_with_subs[df_with_subs['category_id'] == category_id].copy()
    
    ax = axes[idx]
    
    # 対数スケールの散布図
    ax.scatter(category_df['subscriber_count'], category_df['view_count'], 
              alpha=0.3, s=20)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('チャンネル登録者数', fontsize=10)
    ax.set_ylabel('再生回数', fontsize=10)
    
    # 相関情報を追加
    title = f"{category_name}\n"
    title += f"動画数: {row['video_count']}件\n"
    title += f"Spearman: {row['spearman_corr']:.3f}"
    if row['spearman_p'] < 0.001:
        title += " (p<0.001)"
    
    ax.set_title(title, fontsize=11, fontweight='bold')
    ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('results/duration_category_analysis/top6_categories_subscriber_scatter.png', 
            dpi=300, bbox_inches='tight')
print("保存しました: results/duration_category_analysis/top6_categories_subscriber_scatter.png")

# CSVに結果を保存
results_df.to_csv('results/duration_category_analysis/category_subscriber_correlation_stats.csv', 
                 index=False, encoding='utf-8-sig')
print("保存しました: results/duration_category_analysis/category_subscriber_correlation_stats.csv")

print("\n" + "="*100)
print("分析完了!")
print("="*100)
