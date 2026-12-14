import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import re

def parse_duration(duration_str):
    """ISO 8601形式の時間文字列を秒数に変換"""
    if not duration_str or duration_str == 'PT0S':
        return 0
    
    pattern = r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?'
    match = re.match(pattern, duration_str)
    
    if not match:
        return 0
    
    hours = int(match.group(1)) if match.group(1) else 0
    minutes = int(match.group(2)) if match.group(2) else 0
    seconds = int(match.group(3)) if match.group(3) else 0
    
    return hours * 3600 + minutes * 60 + seconds

def get_duration_category(seconds):
    """動画の長さをカテゴリに分類"""
    minutes = seconds / 60
    if minutes < 5:
        return '0-5分'
    elif minutes < 10:
        return '5-10分'
    elif minutes < 15:
        return '10-15分'
    elif minutes < 20:
        return '15-20分'
    else:
        return '20分以上'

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
        duration_str = video['contentDetails'].get('duration', 'PT0S')
        duration_seconds = parse_duration(duration_str)
        duration_category = get_duration_category(duration_seconds)
        
        published_at = video['snippet'].get('publishedAt', '')
        time_category = get_time_category(published_at)
        
        if time_category:
            video_info = {
                'video_id': video['id'],
                'duration_seconds': duration_seconds,
                'duration_category': duration_category,
                'view_count': int(video['statistics'].get('viewCount', 0)),
                'published_at': published_at,
                'time_category': time_category
            }
            videos.append(video_info)
    except (KeyError, ValueError) as e:
        continue

df = pd.DataFrame(videos)

print(f"\n総動画数: {len(df)}件")
print(f"動画の長さカテゴリー数: {df['duration_category'].nunique()}件")

# 動画の長さ別の時間帯分析
duration_order = ['0-5分', '5-10分', '10-15分', '15-20分', '20分以上']
time_order = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']

# 各動画の長さカテゴリーごとに分析
results = []
for duration_cat in duration_order:
    duration_df = df[df['duration_category'] == duration_cat]
    
    if len(duration_df) < 10:  # 最低動画数のチェック
        continue
    
    time_dist = duration_df['time_category'].value_counts()
    total = len(duration_df)
    
    result = {
        'duration_category': duration_cat,
        'total_videos': total,
        'mean_views': duration_df['view_count'].mean(),
        'median_views': duration_df['view_count'].median()
    }
    
    for time_cat in time_order:
        result[f'{time_cat}_count'] = time_dist.get(time_cat, 0)
        result[f'{time_cat}_percent'] = (time_dist.get(time_cat, 0) / total) * 100
    
    results.append(result)

results_df = pd.DataFrame(results)

# 結果を表示
print("\n" + "="*100)
print("動画の長さ別: 投稿時間帯の分布")
print("="*100)
print(f"{'動画の長さ':<15} {'動画数':>8} {'平均再生回数':>15} {'深夜%':>10} {'朝%':>10} {'昼%':>10} {'夜%':>10}")
print("-"*100)

for _, row in results_df.iterrows():
    print(f"{row['duration_category']:<15} {row['total_videos']:>8} {row['mean_views']:>15,.0f} "
          f"{row['深夜(0-6時)_percent']:>9.1f}% {row['朝(6-12時)_percent']:>9.1f}% "
          f"{row['昼(12-18時)_percent']:>9.1f}% {row['夜(18-24時)_percent']:>9.1f}%")

# 可視化
plt.rcParams['font.family'] = 'MS Gothic'
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

# 各動画の長さカテゴリーごとにグラフを生成
for idx, duration_cat in enumerate(duration_order):
    if idx >= len(axes):
        break
    
    ax = axes[idx]
    duration_df = df[df['duration_category'] == duration_cat]
    
    if len(duration_df) < 10:
        ax.text(0.5, 0.5, f'データ不足\n({len(duration_df)}件)', 
               ha='center', va='center', fontsize=14)
        ax.set_title(f'{duration_cat}\n動画数: {len(duration_df)}件', fontsize=12, fontweight='bold')
        ax.axis('off')
        continue
    
    # 時間帯別の動画数と平均再生回数
    time_stats = []
    for time_cat in time_order:
        time_videos = duration_df[duration_df['time_category'] == time_cat]
        time_stats.append({
            'time_category': time_cat,
            'count': len(time_videos),
            'mean_views': time_videos['view_count'].mean() if len(time_videos) > 0 else 0,
            'percent': (len(time_videos) / len(duration_df)) * 100
        })
    
    time_stats_df = pd.DataFrame(time_stats)
    
    # 棒グラフ（動画数の割合）
    x = np.arange(len(time_order))
    bars = ax.bar(x, time_stats_df['percent'], color=['#2c3e50', '#e74c3c', '#f39c12', '#3498db'])
    
    ax.set_xlabel('投稿時間帯', fontsize=10)
    ax.set_ylabel('動画の割合 (%)', fontsize=10)
    ax.set_title(f'{duration_cat}\n動画数: {len(duration_df)}件 | 平均: {duration_df["view_count"].mean():,.0f}回', 
                fontsize=11, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([t.replace('(', '\n(') for t in time_order], fontsize=9)
    ax.set_ylim(0, max(time_stats_df['percent']) * 1.2)
    ax.grid(axis='y', alpha=0.3)
    
    # パーセンテージを棒の上に表示
    for i, (bar, percent) in enumerate(zip(bars, time_stats_df['percent'])):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{percent:.1f}%',
               ha='center', va='bottom', fontsize=9)

# 最後のサブプロット: 全体のサマリー
ax = axes[-1]
ax.axis('off')

# サマリーテキスト
summary_text = "【全体サマリー】\n\n"
summary_text += f"総動画数: {len(df):,}件\n\n"
summary_text += "動画の長さ別投稿数:\n"
for duration_cat in duration_order:
    count = len(df[df['duration_category'] == duration_cat])
    percent = (count / len(df)) * 100
    summary_text += f"  {duration_cat}: {count:,}件 ({percent:.1f}%)\n"

summary_text += "\n時間帯別投稿数:\n"
for time_cat in time_order:
    count = len(df[df['time_category'] == time_cat])
    percent = (count / len(df)) * 100
    summary_text += f"  {time_cat}: {count:,}件 ({percent:.1f}%)\n"

ax.text(0.1, 0.5, summary_text, fontsize=11, verticalalignment='center',
       family='MS Gothic', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
plt.savefig('results/duration_time_analysis.png', dpi=300, bbox_inches='tight')
print("\n保存しました: results/duration_time_analysis.png")

# CSVに結果を保存
results_df.to_csv('results/duration_time_analysis.csv', index=False, encoding='utf-8-sig')
print("保存しました: results/duration_time_analysis.csv")

# 詳細な統計情報を出力
print("\n" + "="*100)
print("各動画の長さカテゴリーの詳細統計")
print("="*100)

for duration_cat in duration_order:
    duration_df = df[df['duration_category'] == duration_cat]
    if len(duration_df) < 10:
        continue
    
    print(f"\n【{duration_cat}】")
    print(f"  動画数: {len(duration_df):,}件")
    print(f"  平均再生回数: {duration_df['view_count'].mean():,.0f}回")
    print(f"  中央値再生回数: {duration_df['view_count'].median():,.0f}回")
    
    print(f"\n  時間帯別分布:")
    for time_cat in time_order:
        time_videos = duration_df[duration_df['time_category'] == time_cat]
        count = len(time_videos)
        percent = (count / len(duration_df)) * 100
        avg_views = time_videos['view_count'].mean() if count > 0 else 0
        print(f"    {time_cat}: {count:>4}件 ({percent:>5.1f}%) | 平均: {avg_views:>12,.0f}回")

print("\n" + "="*100)
print("分析完了!")
print("="*100)
