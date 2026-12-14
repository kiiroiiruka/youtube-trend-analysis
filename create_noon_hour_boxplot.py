"""
昼投稿(12-18時)の時間別分析
左: 平均再生回数の棒グラフ
右: 箱ひげ図（中央値・四分位範囲・外れ値）
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")
df = pd.read_csv('results/analyzed_data.csv')
print(f"総動画数: {len(df):,}件")

# 昼の時間帯(12-17時)のデータを抽出
noon_df = df[(df['publish_hour'] >= 12) & (df['publish_hour'] <= 17)].copy()
print(f"昼投稿動画数: {len(noon_df):,}件")

# 時間ごとの統計
hours = [12, 13, 14, 15, 16, 17]
hour_labels = ['12時', '13時', '14時', '15時', '16時', '17時']

# 色設定（グラデーション）
colors = ['#FFD93D', '#FF9F43', '#FF6B6B', '#EE5A24', '#C0392B', '#8B0000']

# グラフ作成（1行2列）
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# 左側：平均再生回数の棒グラフ
ax1 = axes[0]
means = []
counts = []

for hour in hours:
    hour_data = noon_df[noon_df['publish_hour'] == hour]['view_count']
    means.append(hour_data.mean())
    counts.append(len(hour_data))

bars = ax1.bar(range(len(hours)), means, color=colors, edgecolor='black', linewidth=1.2)
ax1.set_xticks(range(len(hours)))
ax1.set_xticklabels(hour_labels, fontsize=12)
ax1.set_xlabel('投稿時刻', fontsize=12)
ax1.set_ylabel('平均再生回数', fontsize=12)
ax1.set_title('昼投稿：時間別の平均再生回数', fontsize=14, fontweight='bold', pad=15)
ax1.grid(axis='y', alpha=0.3)

# 値を表示
for i, (mean, count) in enumerate(zip(means, counts)):
    ax1.text(i, mean + mean*0.02, f"{int(mean):,}回\n(n={count})", 
             ha='center', va='bottom', fontsize=9, fontweight='bold')

# 最大値にマーカー
max_idx = means.index(max(means))
bars[max_idx].set_edgecolor('blue')
bars[max_idx].set_linewidth(3)

# 最高値の注釈
ax1.annotate(f'最高: {hour_labels[max_idx]}\n{int(means[max_idx]):,}回',
            xy=(max_idx, means[max_idx]),
            xytext=(max_idx + 0.5, means[max_idx] * 0.7),
            fontsize=10, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', edgecolor='red', linewidth=2),
            arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0.2', color='red'))

# 右側：箱ひげ図
ax2 = axes[1]

# 各時間のデータを取得
box_data = []
for hour in hours:
    hour_data = noon_df[noon_df['publish_hour'] == hour]['view_count'].values
    box_data.append(hour_data)

# 箱ひげ図を描画（外れ値も表示）
bp = ax2.boxplot(box_data, tick_labels=hour_labels, patch_artist=True, 
                  showfliers=True,  # 外れ値を表示
                  flierprops=dict(marker='o', markerfacecolor='gray', markersize=4, alpha=0.5),
                  whis=1.5)

# 色を設定
for patch, color in zip(bp['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
    patch.set_edgecolor('black')
    patch.set_linewidth(1.2)

# 中央値の線を強調
for median in bp['medians']:
    median.set_color('black')
    median.set_linewidth(2)

# ひげの線も見やすく
for whisker in bp['whiskers']:
    whisker.set_linewidth(1.5)
for cap in bp['caps']:
    cap.set_linewidth(1.5)

ax2.set_xlabel('投稿時刻', fontsize=12)
ax2.set_ylabel('再生回数（対数スケール）', fontsize=12)
ax2.set_title('昼投稿：時間別の再生回数分布（箱ひげ図）', fontsize=14, fontweight='bold', pad=15)
ax2.grid(axis='y', alpha=0.3, which='both')

# Y軸を対数スケールに設定
ax2.set_yscale('log')

# Y軸の範囲を設定（対数スケールは0から始められないので1から）
ax2.set_ylim(1000, 100_000_000)  # 1千回～1億回

# Y軸のフォーマット（万単位で表示）
from matplotlib.ticker import FuncFormatter
def format_func(value, tick_number):
    if value >= 10_000:
        return f'{int(value/10_000)}万'
    elif value >= 1_000:
        return f'{value/1_000:.0f}千'
    else:
        return f'{int(value)}'
ax2.yaxis.set_major_formatter(FuncFormatter(format_func))

# 中央値を表示
medians = [np.median(data) for data in box_data]
for i, median in enumerate(medians):
    ax2.text(i + 1.25, median, f'{int(median/10000):.1f}万回', 
             fontsize=9, va='center', color='black', fontweight='bold')

# 最大中央値にマーカー
max_median_idx = medians.index(max(medians))
bp['boxes'][max_median_idx].set_edgecolor('blue')
bp['boxes'][max_median_idx].set_linewidth(3)

plt.suptitle('【深掘り分析】昼投稿（12-18時）の中で最も伸びる時間帯は？', 
             fontsize=16, fontweight='bold', color='#c0392b', y=1.02)

plt.tight_layout()
plt.savefig('results/noon_hour_mean_boxplot_comparison.png', dpi=300, bbox_inches='tight')
print("\n保存しました: results/noon_hour_mean_boxplot_comparison.png")

plt.close()

# 結果サマリー
print("\n" + "="*60)
print("分析結果サマリー")
print("="*60)
for i, hour in enumerate(hours):
    print(f"{hour_labels[i]}: 平均 {int(means[i]):,}回 / 中央値 {int(medians[i]):,}回 (n={counts[i]})")
print("="*60)
print(f"\n平均再生回数が最も高い時刻: {hour_labels[max_idx]} ({int(means[max_idx]):,}回)")
print(f"中央値が最も高い時刻: {hour_labels[max_median_idx]} ({int(medians[max_median_idx]):,}回)")
print("="*60)
