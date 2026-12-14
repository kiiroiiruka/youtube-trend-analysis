"""
時間帯別の平均再生回数と中央値再生回数の比較グラフを作成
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

# 時間帯の順序を定義
time_period_order = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']

# 時間帯別の統計を計算
time_stats = df.groupby('time_period')['view_count'].agg(['mean', 'median', 'count'])
time_stats = time_stats.reindex(time_period_order)

print("\n時間帯別統計:")
print(time_stats)

# グラフ作成（1行2列）
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# 色設定
colors = ['#2c3e50', '#3498db', '#f39c12', '#9b59b6']

# 左側：平均再生回数
ax1 = axes[0]
bars1 = ax1.bar(range(len(time_stats)), time_stats['mean'], color=colors, edgecolor='black', linewidth=1.2)
ax1.set_xticks(range(len(time_stats)))
ax1.set_xticklabels(time_period_order, fontsize=11)
ax1.set_ylabel('平均再生回数', fontsize=12)
ax1.set_title('時間帯別 平均再生回数', fontsize=14, fontweight='bold', pad=15)
ax1.grid(axis='y', alpha=0.3)

# 値を表示
for i, (idx, row) in enumerate(time_stats.iterrows()):
    ax1.text(i, row['mean'] + row['mean']*0.02, f"{int(row['mean']):,}回", 
             ha='center', va='bottom', fontsize=10, fontweight='bold')

# 最大値にマーカー
max_mean_idx = time_stats['mean'].idxmax()
max_mean_pos = time_period_order.index(max_mean_idx)
bars1[max_mean_pos].set_edgecolor('red')
bars1[max_mean_pos].set_linewidth(3)

# 右側：中央値再生回数
ax2 = axes[1]
bars2 = ax2.bar(range(len(time_stats)), time_stats['median'], color=colors, edgecolor='black', linewidth=1.2)
ax2.set_xticks(range(len(time_stats)))
ax2.set_xticklabels(time_period_order, fontsize=11)
ax2.set_ylabel('中央値再生回数', fontsize=12)
ax2.set_title('時間帯別 中央値再生回数', fontsize=14, fontweight='bold', pad=15)
ax2.grid(axis='y', alpha=0.3)

# 値を表示
for i, (idx, row) in enumerate(time_stats.iterrows()):
    ax2.text(i, row['median'] + row['median']*0.02, f"{int(row['median']):,}回", 
             ha='center', va='bottom', fontsize=10, fontweight='bold')

# 最大値にマーカー
max_median_idx = time_stats['median'].idxmax()
max_median_pos = time_period_order.index(max_median_idx)
bars2[max_median_pos].set_edgecolor('red')
bars2[max_median_pos].set_linewidth(3)

plt.tight_layout()
plt.savefig('results/time_period_mean_median_comparison.png', dpi=300, bbox_inches='tight')
print("\n保存しました: results/time_period_mean_median_comparison.png")

plt.close()

# 結果サマリー
print("\n" + "="*60)
print("分析結果サマリー")
print("="*60)
print(f"\n平均再生回数が最も高い時間帯: {max_mean_idx}")
print(f"  → {int(time_stats.loc[max_mean_idx, 'mean']):,}回")
print(f"\n中央値再生回数が最も高い時間帯: {max_median_idx}")
print(f"  → {int(time_stats.loc[max_median_idx, 'median']):,}回")
print("\n" + "="*60)
