# -*- coding: utf-8 -*-
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import timedelta

# 日本語フォントの設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

def parse_duration(duration_str):
    """ISO 8601形式の動画時間を秒数に変換"""
    duration_str = duration_str.replace('PT', '')
    seconds = 0
    
    if 'H' in duration_str:
        hours = int(duration_str.split('H')[0])
        seconds += hours * 3600
        duration_str = duration_str.split('H')[1]
    
    if 'M' in duration_str:
        minutes = int(duration_str.split('M')[0])
        seconds += minutes * 60
        duration_str = duration_str.split('M')[1]
    
    if 'S' in duration_str:
        seconds += int(duration_str.replace('S', ''))
    
    return seconds

def get_duration_category(seconds):
    """動画の長さを3段階でカテゴリ分け"""
    minutes = seconds / 60
    if minutes < 10:
        return '0-10分'
    elif minutes < 20:
        return '10-20分'
    else:
        return '20分以上'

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

# データの読み込み
print("データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    videos = json.load(f)

# データの整形
data = []
for video in videos:
    try:
        view_count = int(video['statistics'].get('viewCount', 0))
        duration_seconds = parse_duration(video['contentDetails']['duration'])
        category_id = video['snippet'].get('categoryId', 'Unknown')
        category_name = CATEGORY_NAMES.get(category_id, f'Unknown ({category_id})')
        
        data.append({
            'viewCount': view_count,
            'duration': duration_seconds,
            'durationCategory': get_duration_category(duration_seconds),
            'category': category_name
        })
    except Exception as e:
        continue

df = pd.DataFrame(data)

# 動画の長さカテゴリーの順序を定義
duration_order = ['0-10分', '10-20分', '20分以上']

# 各動画の長さカテゴリーごとに分析
print("\n" + "="*80)
print("動画の長さごとのカテゴリー別分析 (3段階)")
print("="*80)

for duration_cat in duration_order:
    duration_df = df[df['durationCategory'] == duration_cat]
    
    if len(duration_df) == 0:
        continue
    
    print(f"\n【{duration_cat}】(全{len(duration_df)}件)")
    print("-" * 80)
    
    # カテゴリー別の統計
    category_stats = duration_df.groupby('category')['viewCount'].agg([
        ('動画数', 'count'),
        ('平均再生回数', 'mean'),
        ('中央値', 'median')
    ]).round(0)
    
    # 動画数が10件以上のカテゴリーのみ表示
    category_stats = category_stats[category_stats['動画数'] >= 10]
    
    # 平均再生回数でソート
    category_stats = category_stats.sort_values('平均再生回数', ascending=False)
    
    print(category_stats.head(10).to_string())

# グラフの作成
print("\nグラフを作成しています...")

# 各動画の長さカテゴリーごとに別々のグラフを作成
for duration_cat in duration_order:
    duration_df = df[df['durationCategory'] == duration_cat]
    
    if len(duration_df) == 0:
        continue
    
    # カテゴリー別の統計(動画数10件以上)
    category_stats = duration_df.groupby('category')['viewCount'].agg([
        ('count', 'count'),
        ('mean', 'mean'),
        ('median', 'median')
    ])
    category_stats = category_stats[category_stats['count'] >= 10]
    
    if len(category_stats) == 0:
        continue
    
    # 平均再生回数でソート(上位10件)
    category_stats = category_stats.sort_values('mean', ascending=False).head(10)
    
    # グラフ作成
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle(f'{duration_cat}の動画 - カテゴリー別再生回数比較', fontsize=16, fontweight='bold')
    
    categories = category_stats.index.tolist()
    x = np.arange(len(categories))
    
    # 平均値のグラフ
    bars1 = ax1.bar(x, category_stats['mean'], color='steelblue', alpha=0.8)
    ax1.set_xlabel('カテゴリー', fontsize=12)
    ax1.set_ylabel('平均再生回数', fontsize=12)
    ax1.set_title('平均再生回数', fontsize=14, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(categories, rotation=45, ha='right')
    ax1.grid(axis='y', alpha=0.3)
    
    # 値をバーの上に表示
    for i, (bar, count) in enumerate(zip(bars1, category_stats['count'])):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}回\n({int(count)}件)',
                ha='center', va='bottom', fontsize=9)
    
    # 中央値のグラフ
    bars2 = ax2.bar(x, category_stats['median'], color='coral', alpha=0.8)
    ax2.set_xlabel('カテゴリー', fontsize=12)
    ax2.set_ylabel('中央値', fontsize=12)
    ax2.set_title('中央値', fontsize=14, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(categories, rotation=45, ha='right')
    ax2.grid(axis='y', alpha=0.3)
    
    # 値をバーの上に表示
    for i, (bar, count) in enumerate(zip(bars2, category_stats['count'])):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}回\n({int(count)}件)',
                ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    
    # ファイル名を作成(別フォルダに保存)
    filename = f'results/duration_category_analysis/{duration_cat}_category_comparison.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"保存しました: {filename}")
    plt.close()

# 全体比較グラフ(ヒートマップ風)
print("\n全体比較グラフを作成しています...")

# 各長さカテゴリーで上位5カテゴリーを集計
all_categories = set()
for duration_cat in duration_order:
    duration_df = df[df['durationCategory'] == duration_cat]
    category_stats = duration_df.groupby('category')['viewCount'].agg([
        ('count', 'count'),
        ('mean', 'mean')
    ])
    category_stats = category_stats[category_stats['count'] >= 10]
    top_categories = category_stats.sort_values('mean', ascending=False).head(5).index.tolist()
    all_categories.update(top_categories)

all_categories = sorted(list(all_categories))

# 平均値と中央値のマトリックスを作成
mean_matrix = []
median_matrix = []

for duration_cat in duration_order:
    duration_df = df[df['durationCategory'] == duration_cat]
    mean_row = []
    median_row = []
    
    for category in all_categories:
        cat_data = duration_df[duration_df['category'] == category]['viewCount']
        if len(cat_data) >= 10:
            mean_row.append(cat_data.mean())
            median_row.append(cat_data.median())
        else:
            mean_row.append(np.nan)
            median_row.append(np.nan)
    
    mean_matrix.append(mean_row)
    median_matrix.append(median_row)

# ヒートマップの作成
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 6))
fig.suptitle('動画の長さ×カテゴリー別 再生回数ヒートマップ (3段階)', fontsize=16, fontweight='bold')

# 平均値のヒートマップ
im1 = ax1.imshow(mean_matrix, cmap='YlOrRd', aspect='auto', interpolation='nearest')
ax1.set_xticks(np.arange(len(all_categories)))
ax1.set_yticks(np.arange(len(duration_order)))
ax1.set_xticklabels(all_categories, rotation=45, ha='right', fontsize=10)
ax1.set_yticklabels(duration_order, fontsize=12)
ax1.set_xlabel('カテゴリー', fontsize=12)
ax1.set_ylabel('動画の長さ', fontsize=12)
ax1.set_title('平均再生回数', fontsize=14, fontweight='bold')

# 数値を表示
for i in range(len(duration_order)):
    for j in range(len(all_categories)):
        if not np.isnan(mean_matrix[i][j]):
            value = mean_matrix[i][j]
            if value >= 1000000:
                text_str = f'{value/1000000:.1f}M'
            else:
                text_str = f'{int(value/1000)}K'
            text = ax1.text(j, i, text_str,
                           ha="center", va="center", color="black", fontsize=9, fontweight='bold')

plt.colorbar(im1, ax=ax1, label='平均再生回数')

# 中央値のヒートマップ
im2 = ax2.imshow(median_matrix, cmap='YlGnBu', aspect='auto', interpolation='nearest')
ax2.set_xticks(np.arange(len(all_categories)))
ax2.set_yticks(np.arange(len(duration_order)))
ax2.set_xticklabels(all_categories, rotation=45, ha='right', fontsize=10)
ax2.set_yticklabels(duration_order, fontsize=12)
ax2.set_xlabel('カテゴリー', fontsize=12)
ax2.set_ylabel('動画の長さ', fontsize=12)
ax2.set_title('中央値', fontsize=14, fontweight='bold')

# 数値を表示
for i in range(len(duration_order)):
    for j in range(len(all_categories)):
        if not np.isnan(median_matrix[i][j]):
            value = median_matrix[i][j]
            if value >= 1000000:
                text_str = f'{value/1000000:.1f}M'
            else:
                text_str = f'{int(value/1000)}K'
            text = ax2.text(j, i, text_str,
                           ha="center", va="center", color="black", fontsize=9, fontweight='bold')

plt.colorbar(im2, ax=ax2, label='中央値')

plt.tight_layout()
plt.savefig('results/duration_category_analysis/duration_category_heatmap_3levels.png', dpi=300, bbox_inches='tight')
print("保存しました: results/duration_category_analysis/duration_category_heatmap_3levels.png")

print("\n分析完了!")
print(f"保存先: results/duration_category_analysis/")
print(f"生成されたグラフ: {len(duration_order) + 1}個")
