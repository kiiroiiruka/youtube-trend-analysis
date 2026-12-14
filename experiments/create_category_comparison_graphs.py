"""
カテゴリー別の平均・中央値再生回数と平均動画長さの比較グラフを作成
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")
df = pd.read_csv('results/analyzed_data.csv')
print(f"総動画数: {len(df):,}件")

# カテゴリー別の統計を計算
category_stats = df.groupby('category').agg({
    'view_count': ['mean', 'median', 'count'],
    'duration_minutes': 'mean'
}).round(0)

category_stats.columns = ['平均再生回数', '中央値再生回数', '動画数', '平均動画長さ']

# 全カテゴリーを対象（フィルタリングなし）
print(f"\n分析対象カテゴリー数: {len(category_stats)}件（全カテゴリー）")

# ========================================
# グラフ1: 平均再生回数 vs 中央値再生回数の比較
# ========================================
fig = plt.figure(figsize=(22, 10))

# 平均再生回数で並び替え
avg_sorted = category_stats.sort_values('平均再生回数', ascending=True)

# 左側: 平均再生回数（横棒グラフ）
ax1 = plt.subplot(1, 2, 1)
colors_avg = plt.cm.viridis(np.linspace(0.3, 0.9, len(avg_sorted)))
bars1 = ax1.barh(range(len(avg_sorted)), avg_sorted['平均再生回数'], 
                 color=colors_avg, edgecolor='black', linewidth=1.2)

ax1.set_yticks(range(len(avg_sorted)))
ax1.set_yticklabels(avg_sorted.index, fontsize=11)
ax1.set_xlabel('平均再生回数（回）', fontsize=13, fontweight='bold')
ax1.set_title('カテゴリー別平均再生回数ランキング', fontsize=15, fontweight='bold', pad=15)
ax1.grid(axis='x', alpha=0.3, linestyle='--')

# 数値ラベルと動画数を表示
for i, (idx, row) in enumerate(avg_sorted.iterrows()):
    ax1.text(row['平均再生回数'], i, 
            f"  {int(row['平均再生回数']):,}回 (n={int(row['動画数'])})",
            va='center', fontsize=10, fontweight='bold')

# 中央値再生回数で並び替え
median_sorted = category_stats.sort_values('中央値再生回数', ascending=True)

# 右側: 中央値再生回数（横棒グラフ）
ax2 = plt.subplot(1, 2, 2)
colors_median = plt.cm.plasma(np.linspace(0.3, 0.9, len(median_sorted)))
bars2 = ax2.barh(range(len(median_sorted)), median_sorted['中央値再生回数'], 
                 color=colors_median, edgecolor='black', linewidth=1.2)

ax2.set_yticks(range(len(median_sorted)))
ax2.set_yticklabels(median_sorted.index, fontsize=11)
ax2.set_xlabel('中央値再生回数（回）', fontsize=13, fontweight='bold')
ax2.set_title('カテゴリー別中央値再生回数ランキング', fontsize=15, fontweight='bold', pad=15)
ax2.grid(axis='x', alpha=0.3, linestyle='--')

# 数値ラベルと動画数を表示
for i, (idx, row) in enumerate(median_sorted.iterrows()):
    ax2.text(row['中央値再生回数'], i, 
            f"  {int(row['中央値再生回数']):,}回 (n={int(row['動画数'])})",
            va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('results/category_avg_vs_median_comparison.png', dpi=300, bbox_inches='tight')
print("\n平均 vs 中央値比較グラフを保存しました: results/category_avg_vs_median_comparison.png")
plt.close()

# ========================================
# グラフ2: カテゴリー別平均動画長さ（横棒グラフ）
# ========================================
fig = plt.figure(figsize=(14, 10))

# 平均動画長さで並び替え
duration_sorted = category_stats.sort_values('平均動画長さ', ascending=True)

ax3 = plt.subplot(1, 1, 1)
colors_duration = plt.cm.coolwarm(np.linspace(0.2, 0.9, len(duration_sorted)))
bars3 = ax3.barh(range(len(duration_sorted)), duration_sorted['平均動画長さ'], 
                 color=colors_duration, edgecolor='black', linewidth=1.2)

ax3.set_yticks(range(len(duration_sorted)))
ax3.set_yticklabels(duration_sorted.index, fontsize=11, fontweight='bold')
ax3.set_xlabel('平均動画長さ（分）', fontsize=13, fontweight='bold')
ax3.set_title('カテゴリー別平均動画長さランキング', fontsize=15, fontweight='bold', pad=15)
ax3.grid(axis='x', alpha=0.3, linestyle='--')

# 数値ラベルと動画数を表示
for i, (idx, row) in enumerate(duration_sorted.iterrows()):
    ax3.text(row['平均動画長さ'], i, 
            f"  {row['平均動画長さ']:.1f}分 (n={int(row['動画数'])})",
            va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('results/category_avg_duration_comparison.png', dpi=300, bbox_inches='tight')
print("平均動画長さ比較グラフを保存しました: results/category_avg_duration_comparison.png")
plt.close()

# ========================================
# 統計サマリーを表示
# ========================================
print("\n" + "="*80)
print("【カテゴリー別統計サマリー】")
print("="*80)

print("\n■ 平均再生回数Top 5:")
for i, (idx, row) in enumerate(avg_sorted.tail(5)[::-1].iterrows(), 1):
    print(f"  {i}. {idx}: {int(row['平均再生回数']):,}回 (n={int(row['動画数'])})")

print("\n■ 中央値再生回数Top 5:")
for i, (idx, row) in enumerate(median_sorted.tail(5)[::-1].iterrows(), 1):
    print(f"  {i}. {idx}: {int(row['中央値再生回数']):,}回 (n={int(row['動画数'])})")

print("\n■ 平均動画長さTop 5:")
for i, (idx, row) in enumerate(duration_sorted.tail(5)[::-1].iterrows(), 1):
    print(f"  {i}. {idx}: {row['平均動画長さ']:.1f}分 (n={int(row['動画数'])})")

# 平均/中央値比を計算して表示
category_stats['平均/中央値比'] = category_stats['平均再生回数'] / category_stats['中央値再生回数']
ratio_sorted = category_stats.sort_values('平均/中央値比', ascending=False)

print("\n■ 平均/中央値比（外れ値の影響度）Top 5:")
for i, (idx, row) in enumerate(ratio_sorted.head(5).iterrows(), 1):
    print(f"  {i}. {idx}: {row['平均/中央値比']:.1f}倍 (平均: {int(row['平均再生回数']):,}回, 中央値: {int(row['中央値再生回数']):,}回)")

print(f"\n{'='*80}")
print("完了！")
print(f"{'='*80}")
