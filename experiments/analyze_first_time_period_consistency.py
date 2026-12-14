"""
全チャンネルの時間帯継続性分析
最初に投稿した時間帯を継続的に使っているかを分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# raw_data.jsonから直接読み込む
import json
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# データフレーム化
records = []
for item in data:
    channel_stats = item.get('channelStatistics', {})
    records.append({
        'video_id': item['id'],
        'channel_id': item['snippet']['channelId'],
        'published_at': item['snippet']['publishedAt'],
        'view_count': int(item['statistics'].get('viewCount', 0)),
        'subscriber_count': int(channel_stats.get('subscriberCount', 0)) if channel_stats else 0,
    })

df = pd.DataFrame(records)
print(f"総動画数: {len(df):,}件")
print(f"総チャンネル数: {df['channel_id'].nunique():,}チャンネル")

# publishedAtをdatetimeに変換してJSTに
df['published_at'] = pd.to_datetime(df['published_at'])

# 時刻を抽出（JST）
df['hour'] = (df['published_at'].dt.hour + 9) % 24

# 時間帯を定義
def get_time_period(hour):
    if 0 <= hour < 6:
        return '深夜(0-6時)'
    elif 6 <= hour < 12:
        return '朝(6-12時)'
    elif 12 <= hour < 18:
        return '昼(12-18時)'
    else:
        return '夜(18-24時)'

df['time_period'] = df['hour'].apply(get_time_period)

# チャンネルごとに分析
channel_analysis = []

for channel_id, channel_df in df.groupby('channel_id'):
    # 2本以上投稿しているチャンネルのみ
    if len(channel_df) < 2:
        continue
    
    # 最初の投稿を特定
    first_video = channel_df.sort_values('published_at').iloc[0]
    first_time_period = first_video['time_period']
    
    # 全動画数
    total_videos = len(channel_df)
    
    # 最初の時間帯と同じ時間帯に投稿された動画数
    same_period_videos = len(channel_df[channel_df['time_period'] == first_time_period])
    
    # 継続率
    consistency_rate = (same_period_videos / total_videos) * 100
    
    channel_analysis.append({
        'channel_id': channel_id,
        'first_time_period': first_time_period,
        'total_videos': total_videos,
        'same_period_videos': same_period_videos,
        'consistency_rate': consistency_rate,
        'subscriber_count': channel_df['subscriber_count'].iloc[0]
    })

df_analysis = pd.DataFrame(channel_analysis)

print(f"\n分析対象チャンネル数（2本以上投稿）: {len(df_analysis):,}チャンネル")

# 時間帯別の統計
time_period_stats = df_analysis.groupby('first_time_period').agg({
    'channel_id': 'count',
    'consistency_rate': ['mean', 'median'],
    'total_videos': 'mean'
}).round(1)

print("\n" + "="*80)
print("【時間帯別の継続性統計】")
print("="*80)
print(time_period_stats)

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(18, 14))

# ===== グラフ1: 時間帯別の平均継続率 =====
ax1 = axes[0, 0]

time_periods = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']
colors = ['#2D3561', '#FFD93D', '#FF9B3D', '#6C5CE7']

stats_for_plot = []
for period in time_periods:
    if period in df_analysis['first_time_period'].values:
        avg_rate = df_analysis[df_analysis['first_time_period'] == period]['consistency_rate'].mean()
        channel_count = len(df_analysis[df_analysis['first_time_period'] == period])
        stats_for_plot.append((period, avg_rate, channel_count))
    else:
        stats_for_plot.append((period, 0, 0))

periods_plot = [s[0] for s in stats_for_plot]
rates_plot = [s[1] for s in stats_for_plot]
counts_plot = [s[2] for s in stats_for_plot]

bars1 = ax1.bar(range(len(periods_plot)), rates_plot, 
               color=[colors[i] for i in range(len(periods_plot))],
               edgecolor='black', linewidth=2, alpha=0.85)

ax1.set_xticks(range(len(periods_plot)))
ax1.set_xticklabels(periods_plot, rotation=45, ha='right', fontsize=11)
ax1.set_ylabel('平均継続率（%）', fontsize=13, fontweight='bold')
ax1.set_title('最初の投稿時間帯の継続率（時間帯別）', fontsize=15, fontweight='bold', pad=15)
ax1.grid(axis='y', alpha=0.3, linestyle='--')
ax1.set_ylim(0, 100)

for i, (bar, rate, count) in enumerate(zip(bars1, rates_plot, counts_plot)):
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 2,
            f'{rate:.1f}%',
            ha='center', va='bottom', fontsize=12, fontweight='bold')
    ax1.text(bar.get_x() + bar.get_width()/2., height * 0.5,
            f'n={count}ch',
            ha='center', va='center', fontsize=10, fontweight='bold', color='white')

# ===== グラフ2: 継続率の分布（全体） =====
ax2 = axes[0, 1]

bins = [0, 25, 50, 75, 100]
labels = ['1-25%', '26-50%', '51-75%', '76-100%']
counts_all = []
for i in range(len(bins)-1):
    count = len(df_analysis[(df_analysis['consistency_rate'] > bins[i]) & 
                            (df_analysis['consistency_rate'] <= bins[i+1])])
    counts_all.append(count)

colors2 = ['#e74c3c', '#f39c12', '#3498db', '#2ecc71']
bars2 = ax2.bar(labels, counts_all, color=colors2, edgecolor='black', linewidth=1.5, alpha=0.85)

ax2.set_xlabel('継続率', fontsize=12, fontweight='bold')
ax2.set_ylabel('チャンネル数', fontsize=13, fontweight='bold')
ax2.set_title('全チャンネルの継続率分布', fontsize=15, fontweight='bold', pad=15)
ax2.grid(axis='y', alpha=0.3, linestyle='--')

for bar, val in zip(bars2, counts_all):
    height = bar.get_height()
    pct = (val / len(df_analysis)) * 100
    ax2.text(bar.get_x() + bar.get_width()/2., height + max(counts_all)*0.02,
            f'{int(val)}ch\n({pct:.1f}%)',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

# 平均値の注釈
overall_avg = df_analysis['consistency_rate'].mean()
overall_median = df_analysis['consistency_rate'].median()
ax2.text(0.98, 0.95, 
        f'全体平均: {overall_avg:.1f}%\n全体中央値: {overall_median:.1f}%',
        transform=ax2.transAxes, fontsize=11, fontweight='bold',
        verticalalignment='top', horizontalalignment='right',
        bbox=dict(boxstyle='round,pad=0.7', facecolor='lightblue', edgecolor='black', linewidth=2))

# ===== グラフ3: 時間帯別の継続率分布（積み上げ棒グラフ） =====
ax3 = axes[1, 0]

consistency_dist = []
for period in time_periods:
    period_df = df_analysis[df_analysis['first_time_period'] == period]
    if len(period_df) == 0:
        consistency_dist.append([0, 0, 0, 0])
        continue
    
    dist = []
    for i in range(len(bins)-1):
        count = len(period_df[(period_df['consistency_rate'] > bins[i]) & 
                              (period_df['consistency_rate'] <= bins[i+1])])
        pct = (count / len(period_df)) * 100 if len(period_df) > 0 else 0
        dist.append(pct)
    consistency_dist.append(dist)

x = np.arange(len(time_periods))
width = 0.6

bottom = np.zeros(len(time_periods))
for i, (label, color) in enumerate(zip(labels, colors2)):
    values = [consistency_dist[j][i] for j in range(len(time_periods))]
    ax3.bar(x, values, width, label=label, bottom=bottom, color=color, 
            edgecolor='black', linewidth=0.5, alpha=0.85)
    bottom += values

ax3.set_xlabel('最初の投稿時間帯', fontsize=12, fontweight='bold')
ax3.set_ylabel('チャンネルの割合（%）', fontsize=13, fontweight='bold')
ax3.set_title('時間帯別：継続率の分布', fontsize=15, fontweight='bold', pad=15)
ax3.set_xticks(x)
ax3.set_xticklabels(time_periods, rotation=45, ha='right', fontsize=11)
ax3.legend(title='継続率', loc='upper right', fontsize=10)
ax3.grid(axis='y', alpha=0.3, linestyle='--')
ax3.set_ylim(0, 100)

# ===== グラフ4: チャンネル数の分布 =====
ax4 = axes[1, 1]

channel_counts = [len(df_analysis[df_analysis['first_time_period'] == period]) 
                  for period in time_periods]

bars4 = ax4.bar(range(len(time_periods)), channel_counts,
               color=[colors[i] for i in range(len(time_periods))],
               edgecolor='black', linewidth=2, alpha=0.85)

ax4.set_xticks(range(len(time_periods)))
ax4.set_xticklabels(time_periods, rotation=45, ha='right', fontsize=11)
ax4.set_ylabel('チャンネル数', fontsize=13, fontweight='bold')
ax4.set_title('最初の投稿時間帯の分布', fontsize=15, fontweight='bold', pad=15)
ax4.grid(axis='y', alpha=0.3, linestyle='--')

for bar, count in zip(bars4, channel_counts):
    height = bar.get_height()
    pct = (count / len(df_analysis)) * 100
    ax4.text(bar.get_x() + bar.get_width()/2., height + max(channel_counts)*0.02,
            f'{int(count)}ch\n({pct:.1f}%)',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.suptitle('【全チャンネル分析】最初の投稿時間帯の継続性',
            fontsize=17, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/first_time_period_consistency.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 詳細な統計サマリー
print("\n" + "="*80)
print("【詳細統計サマリー】")
print("="*80)

print(f"\n■ 全体統計:")
print(f"   分析対象チャンネル数: {len(df_analysis):,}チャンネル")
print(f"   平均継続率: {overall_avg:.1f}%")
print(f"   中央値: {overall_median:.1f}%")

print(f"\n■ 継続率別のチャンネル数:")
for i, label in enumerate(labels):
    print(f"   {label}: {counts_all[i]:,}チャンネル ({counts_all[i]/len(df_analysis)*100:.1f}%)")

print(f"\n■ 時間帯別の平均継続率:")
for period in time_periods:
    period_df = df_analysis[df_analysis['first_time_period'] == period]
    if len(period_df) > 0:
        avg_rate = period_df['consistency_rate'].mean()
        median_rate = period_df['consistency_rate'].median()
        print(f"   {period}: 平均{avg_rate:.1f}% / 中央値{median_rate:.1f}% ({len(period_df)}ch)")

# 高継続率チャンネル（75%以上）の分析
high_consistency = df_analysis[df_analysis['consistency_rate'] >= 75]
print(f"\n■ 高継続率チャンネル（75%以上）:")
print(f"   チャンネル数: {len(high_consistency)}チャンネル ({len(high_consistency)/len(df_analysis)*100:.1f}%)")
print(f"   平均登録者数: {high_consistency['subscriber_count'].mean():,.0f}人")

# 時間帯別の高継続率チャンネル
print(f"\n   時間帯別の内訳:")
for period in time_periods:
    count = len(high_consistency[high_consistency['first_time_period'] == period])
    total = len(df_analysis[df_analysis['first_time_period'] == period])
    if total > 0:
        pct = (count / total) * 100
        print(f"   {period}: {count}チャンネル ({pct:.1f}%)")

print("\n" + "="*80)
print("完了！")
print("="*80)

