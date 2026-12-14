"""
カテゴリー別の投稿時間分析スクリプト
各カテゴリーごとに投稿時間帯と再生回数の関係を分析
"""

import json
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from collections import defaultdict
import numpy as np

# 日本語フォントの設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

# カテゴリーIDとカテゴリー名のマッピング
category_names = {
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

def parse_publish_time(publish_time_str):
    """
    公開時刻から時間帯を取得(JST)
    """
    dt = datetime.fromisoformat(publish_time_str.replace('Z', '+00:00'))
    # JSTに変換(UTC+9)
    jst_hour = (dt.hour + 9) % 24
    return jst_hour

def get_time_slot(hour):
    """
    時間を時間帯に分類
    """
    if 0 <= hour < 6:
        return '深夜 (0-6時)'
    elif 6 <= hour < 12:
        return '朝 (6-12時)'
    elif 12 <= hour < 18:
        return '昼 (12-18時)'
    else:
        return '夜 (18-24時)'

# データ読み込み
print("データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    videos = json.load(f)

print(f"総動画数: {len(videos)}件")

# カテゴリー別にデータを整理
category_data = defaultdict(lambda: {
    'hours': [],
    'views': [],
    'time_slots': defaultdict(list)
})

for video in videos:
    try:
        # カテゴリーIDからカテゴリー名を取得
        category_id = video['snippet'].get('categoryId', 'Unknown')
        category = category_names.get(category_id, f'Category {category_id}')

        # 投稿時刻
        hour = parse_publish_time(video['snippet']['publishedAt'])

        # 再生回数
        views = int(video['statistics'].get('viewCount', 0))

        # 時間帯
        time_slot = get_time_slot(hour)

        category_data[category]['hours'].append(hour)
        category_data[category]['views'].append(views)
        category_data[category]['time_slots'][time_slot].append(views)
    except Exception as e:
        print(f"動画解析エラー: {e}")
        continue

# 主要カテゴリーのみ抽出（動画数が多い順）
category_counts = {cat: len(data['hours']) for cat, data in category_data.items()}
major_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:6]
major_category_names = [cat for cat, _ in major_categories]

print("\n主要カテゴリー:")
for cat, count in major_categories:
    print(f"  {cat}: {count}件")

# 図の作成: 各カテゴリーごとに3つのグラフ
fig = plt.figure(figsize=(20, 5 * len(major_category_names)))

for idx, category in enumerate(major_category_names):
    data = category_data[category]

    # 1列目: 時間帯別の平均再生回数
    ax1 = plt.subplot(len(major_category_names), 3, idx * 3 + 1)

    time_slots = ['深夜 (0-6時)', '朝 (6-12時)', '昼 (12-18時)', '夜 (18-24時)']
    avg_views = []
    video_counts = []

    for slot in time_slots:
        views_in_slot = data['time_slots'][slot]
        if views_in_slot:
            avg_views.append(np.mean(views_in_slot))
            video_counts.append(len(views_in_slot))
        else:
            avg_views.append(0)
            video_counts.append(0)

    colors = ['#2E4057', '#FFA630', '#FF6B35', '#5D5C61']
    bars = ax1.bar(time_slots, avg_views, color=colors)

    # 値とサンプル数を表示
    for bar, view, count in zip(bars, avg_views, video_counts):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(view):,}\n(n={count})',
                ha='center', va='bottom', fontsize=9)

    ax1.set_ylabel('平均再生回数', fontsize=11)
    ax1.set_title(f'{category} - 時間帯別平均再生回数', fontsize=12, fontweight='bold')
    ax1.tick_params(axis='x', rotation=15)
    ax1.grid(axis='y', alpha=0.3)

    # 2列目: 投稿時間帯の分布（円グラフ）
    ax2 = plt.subplot(len(major_category_names), 3, idx * 3 + 2)

    percentages = [count / sum(video_counts) * 100 for count in video_counts]
    colors_pie = ['#2E4057', '#FFA630', '#FF6B35', '#5D5C61']

    wedges, texts, autotexts = ax2.pie(video_counts, labels=time_slots, autopct='%1.1f%%',
                                         colors=colors_pie, startangle=90)

    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(10)

    ax2.set_title(f'{category} - 投稿時間帯の割合', fontsize=12, fontweight='bold')

    # 3列目: 24時間の投稿分布
    ax3 = plt.subplot(len(major_category_names), 3, idx * 3 + 3)

    # 時間ごとの動画数をカウント
    hour_counts = [0] * 24
    for hour in data['hours']:
        hour_counts[hour] += 1

    # 時間帯で色分け
    hour_colors = []
    for h in range(24):
        if 0 <= h < 6:
            hour_colors.append('#2E4057')
        elif 6 <= h < 12:
            hour_colors.append('#FFA630')
        elif 12 <= h < 18:
            hour_colors.append('#FF6B35')
        else:
            hour_colors.append('#5D5C61')

    bars = ax3.bar(range(24), hour_counts, color=hour_colors, alpha=0.8)

    ax3.set_xlabel('投稿時刻 (JST)', fontsize=11)
    ax3.set_ylabel('動画数', fontsize=11)
    ax3.set_title(f'{category} - 24時間投稿分布', fontsize=12, fontweight='bold')
    ax3.set_xticks(range(0, 24, 2))
    ax3.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('results/category_time_analysis.png', dpi=300, bbox_inches='tight')
print("\n[OK] カテゴリー別時間分析グラフを保存しました: results/category_time_analysis.png")

# 詳細な統計情報を出力
print("\n" + "="*80)
print("カテゴリー別の投稿時間と再生回数の統計")
print("="*80)

for category in major_category_names:
    data = category_data[category]
    print(f"\n【{category}】")
    print(f"  総動画数: {len(data['hours'])}件")

    time_slots = ['深夜 (0-6時)', '朝 (6-12時)', '昼 (12-18時)', '夜 (18-24時)']
    print("\n  時間帯別統計:")

    for slot in time_slots:
        views_in_slot = data['time_slots'][slot]
        if views_in_slot:
            avg = np.mean(views_in_slot)
            median = np.median(views_in_slot)
            count = len(views_in_slot)
            percentage = count / len(data['hours']) * 100

            print(f"    {slot}:")
            print(f"      動画数: {count}件 ({percentage:.1f}%)")
            print(f"      平均再生回数: {int(avg):,}回")
            print(f"      中央値: {int(median):,}回")

print("\n" + "="*80)
print("分析完了！")
