"""
昼投稿（12-18時）の時間帯別詳細分析
どの時間が最も再生回数が高いのかを分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import json

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# raw_data.jsonから読み込む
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

# publishedAtをdatetimeに変換してJSTに
df['published_at'] = pd.to_datetime(df['published_at'])
df['hour'] = (df['published_at'].dt.hour + 9) % 24

# 昼投稿のみを抽出（12-18時）
df_noon = df[(df['hour'] >= 12) & (df['hour'] < 18)].copy()
print(f"昼投稿動画数: {len(df_noon):,}件")

# 時間別の統計
hour_stats = df_noon.groupby('hour')['view_count'].agg(['mean', 'median', 'count', 'std']).round(0)
print("\n昼投稿の時間別統計:")
print(hour_stats)

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# ===== グラフ1: 時間別の平均再生回数 =====
ax1 = axes[0, 0]

hours = list(range(12, 18))
means = [hour_stats.loc[h, 'mean'] if h in hour_stats.index else 0 for h in hours]
counts = [hour_stats.loc[h, 'count'] if h in hour_stats.index else 0 for h in hours]

colors = plt.cm.YlOrRd(np.linspace(0.3, 0.9, len(hours)))
bars = ax1.bar(hours, means, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# 最大値を強調
max_idx = means.index(max(means))
bars[max_idx].set_color('coral')
bars[max_idx].set_edgecolor('darkred')
bars[max_idx].set_linewidth(3)

ax1.set_xlabel('投稿時刻（JST）', fontsize=13, fontweight='bold')
ax1.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
ax1.set_title('昼投稿：時間別の平均再生回数', fontsize=15, fontweight='bold', pad=15)
ax1.set_xticks(hours)
ax1.set_xticklabels([f'{h}時' for h in hours])
ax1.grid(axis='y', alpha=0.3, linestyle='--')

for i, (h, mean, count) in enumerate(zip(hours, means, counts)):
    if mean > 0:
        ax1.text(h, mean, f'{int(mean):,}回\n(n={int(count)})',
                ha='center', va='bottom', fontsize=10, fontweight='bold')

# 最大値を注釈（位置を右下に変更して重ならないように）
max_hour = hours[max_idx]
max_mean = means[max_idx]
ax1.annotate(f'最高: {max_hour}時\n{int(max_mean):,}回',
            xy=(max_hour, max_mean * 0.5), xytext=(16, max_mean * 0.3),
            ha='center', fontsize=12, fontweight='bold', color='darkred',
            bbox=dict(boxstyle='round,pad=0.7', facecolor='yellow', edgecolor='darkred', linewidth=2),
            arrowprops=dict(arrowstyle='->', color='darkred', lw=2))

# ===== グラフ2: 時間別の中央値再生回数 =====
ax2 = axes[0, 1]

medians = [hour_stats.loc[h, 'median'] if h in hour_stats.index else 0 for h in hours]

bars2 = ax2.bar(hours, medians, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# 最大値を強調
max_median_idx = medians.index(max(medians))
bars2[max_median_idx].set_color('coral')
bars2[max_median_idx].set_edgecolor('darkred')
bars2[max_median_idx].set_linewidth(3)

ax2.set_xlabel('投稿時刻（JST）', fontsize=13, fontweight='bold')
ax2.set_ylabel('中央値再生回数', fontsize=13, fontweight='bold')
ax2.set_title('昼投稿：時間別の中央値再生回数', fontsize=15, fontweight='bold', pad=15)
ax2.set_xticks(hours)
ax2.set_xticklabels([f'{h}時' for h in hours])
ax2.grid(axis='y', alpha=0.3, linestyle='--')

for i, (h, median, count) in enumerate(zip(hours, medians, counts)):
    if median > 0:
        ax2.text(h, median, f'{int(median):,}回',
                ha='center', va='bottom', fontsize=10, fontweight='bold')

# ===== グラフ3: 時間別の投稿数分布 =====
ax3 = axes[1, 0]

bars3 = ax3.bar(hours, counts, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# 最大値を強調
max_count_idx = counts.index(max(counts))
bars3[max_count_idx].set_color('coral')
bars3[max_count_idx].set_edgecolor('darkred')
bars3[max_count_idx].set_linewidth(3)

ax3.set_xlabel('投稿時刻（JST）', fontsize=13, fontweight='bold')
ax3.set_ylabel('動画数', fontsize=13, fontweight='bold')
ax3.set_title('昼投稿：時間別の投稿数', fontsize=15, fontweight='bold', pad=15)
ax3.set_xticks(hours)
ax3.set_xticklabels([f'{h}時' for h in hours])
ax3.grid(axis='y', alpha=0.3, linestyle='--')

for i, (h, count) in enumerate(zip(hours, counts)):
    if count > 0:
        pct = (count / len(df_noon)) * 100
        ax3.text(h, count, f'{int(count)}件\n({pct:.1f}%)',
                ha='center', va='bottom', fontsize=10, fontweight='bold')

# ===== グラフ4: 箱ひげ図（分布を確認） =====
ax4 = axes[1, 1]

# 各時間のデータを準備
data_by_hour = []
labels_by_hour = []
for h in hours:
    hour_data = df_noon[df_noon['hour'] == h]['view_count']
    if len(hour_data) > 0:
        data_by_hour.append(hour_data)
        labels_by_hour.append(f'{h}時')

bp = ax4.boxplot(data_by_hour, labels=labels_by_hour, patch_artist=True,
                 medianprops=dict(color='red', linewidth=2),
                 boxprops=dict(facecolor='lightblue', edgecolor='black', linewidth=1.5),
                 whiskerprops=dict(color='black', linewidth=1.5),
                 capprops=dict(color='black', linewidth=1.5))

# 最大平均値の箱を強調
for i, patch in enumerate(bp['boxes']):
    if i == max_idx:
        patch.set_facecolor('coral')
        patch.set_edgecolor('darkred')
        patch.set_linewidth(2.5)

ax4.set_xlabel('投稿時刻（JST）', fontsize=13, fontweight='bold')
ax4.set_ylabel('再生回数（対数スケール）', fontsize=13, fontweight='bold')
ax4.set_title('昼投稿：時間別の再生回数分布（箱ひげ図）', fontsize=15, fontweight='bold', pad=15)
ax4.set_yscale('log')
ax4.grid(axis='y', alpha=0.3, linestyle='--')

plt.suptitle('【深掘り分析】昼投稿（12-18時）の中で最も伸びる時間帯は？',
            fontsize=17, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/noon_hour_breakdown.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 統計サマリー
print("\n" + "="*80)
print("【昼投稿の時間別分析サマリー】")
print("="*80)

print(f"\n■ 最も平均再生回数が高い時間: {max_hour}時 ({int(max_mean):,}回)")
max_median_hour = hours[max_median_idx]
max_median_val = medians[max_median_idx]
print(f"■ 最も中央値が高い時間: {max_median_hour}時 ({int(max_median_val):,}回)")

max_count_hour = hours[max_count_idx]
max_count_val = counts[max_count_idx]
print(f"■ 最も投稿数が多い時間: {max_count_hour}時 ({int(max_count_val)}件、{max_count_val/len(df_noon)*100:.1f}%)")

print("\n■ 時間別詳細:")
for h in hours:
    if h in hour_stats.index:
        mean_val = hour_stats.loc[h, 'mean']
        median_val = hour_stats.loc[h, 'median']
        count_val = hour_stats.loc[h, 'count']
        pct = (count_val / len(df_noon)) * 100
        print(f"   {h}時: 平均{int(mean_val):,}回 / 中央値{int(median_val):,}回 / {int(count_val)}件 ({pct:.1f}%)")

# 他の時間帯との比較
print("\n■ 昼全体 vs 他の時間帯:")
df_not_noon = df[(df['hour'] < 12) | (df['hour'] >= 18)]
print(f"   昼全体（12-18時）: 平均{df_noon['view_count'].mean():,.0f}回 / 中央値{df_noon['view_count'].median():,.0f}回")
print(f"   それ以外: 平均{df_not_noon['view_count'].mean():,.0f}回 / 中央値{df_not_noon['view_count'].median():,.0f}回")
print(f"   差: {(df_noon['view_count'].mean() / df_not_noon['view_count'].mean()):.2f}倍")

print("\n" + "="*80)
print("完了！")
print("="*80)

