"""
仮説3 ステップ7: 24時間全体の分単位詳細分析（現地時刻基準）
0-59分すべての分について、どの分が最も効果的かを分析
投稿者現地時刻基準で分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# 現地時刻基準のデータ（分情報付き）を読み込む
df = pd.read_csv('results/subscriber_time_videos_with_minutes.csv')
print(f"総動画数: {len(df):,}件")

# 分単位の統計（0-59分すべて）
minute_stats = df.groupby('minute')['view_count'].agg(['mean', 'median', 'count']).reset_index()
minute_stats.columns = ['分', '平均再生回数', '中央値再生回数', '動画数']

# 動画数が5件以上のもののみ（信頼性のため）
minute_stats_filtered = minute_stats[minute_stats['動画数'] >= 5].copy()

print(f"\n分単位統計（5件以上）: {len(minute_stats_filtered)}個の分")
print("\nトップ10:")
print(minute_stats_filtered.sort_values('平均再生回数', ascending=False).head(10).to_string(index=False))

# グラフ作成 - 大きめの3段構成
fig = plt.figure(figsize=(20, 16))

# ===== グラフ1: 全60分の平均再生回数 =====
ax1 = plt.subplot(3, 1, 1)

minutes = list(range(60))
means = [minute_stats.loc[minute_stats['分'] == m, '平均再生回数'].values[0]
         if len(minute_stats.loc[minute_stats['分'] == m, '平均再生回数'].values) > 0 else 0
         for m in minutes]
counts = [minute_stats.loc[minute_stats['分'] == m, '動画数'].values[0]
          if len(minute_stats.loc[minute_stats['分'] == m, '動画数'].values) > 0 else 0
          for m in minutes]

# 色分け：キリの良い分（0,15,30,45）とその他
colors = []
for m in minutes:
    if m in [0, 15, 30, 45]:
        colors.append('#FF6B6B')  # 赤系（キリの良い）
    elif m % 10 == 0:
        colors.append('#FFA726')  # オレンジ系（10の倍数）
    elif m % 5 == 0:
        colors.append('#FFD54F')  # 黄色系（5の倍数）
    else:
        colors.append('#66BB6A')  # 緑系（その他）

bars1 = ax1.bar(minutes, means, color=colors, edgecolor='black', linewidth=0.5, alpha=0.85)

# 最大値を強調
if len(means) > 0:
    max_idx = means.index(max(means))
    bars1[max_idx].set_color('coral')
    bars1[max_idx].set_edgecolor('darkred')
    bars1[max_idx].set_linewidth(3)

ax1.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
ax1.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
ax1.set_title('全60分の平均再生回数分布（投稿者現地時刻基準）',
             fontsize=16, fontweight='bold', pad=15)
ax1.set_xticks(range(0, 60, 5))
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# 最大値を注釈
max_minute = minutes[max_idx]
max_mean = means[max_idx]
ax1.annotate(f'最高: {max_minute}分\n{int(max_mean):,}回',
            xy=(max_minute, max_mean), xytext=(max_minute + 10, max_mean * 0.8),
            ha='left', fontsize=11, fontweight='bold', color='darkred',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', edgecolor='darkred', linewidth=2),
            arrowprops=dict(arrowstyle='->', color='darkred', lw=2))

# ===== グラフ2: 動画数の分布 =====
ax2 = plt.subplot(3, 1, 2)

bars2 = ax2.bar(minutes, counts, color=colors, edgecolor='black', linewidth=0.5, alpha=0.85)

# 最多投稿数を強調
if len(counts) > 0:
    max_count_idx = counts.index(max(counts))
    bars2[max_count_idx].set_color('coral')
    bars2[max_count_idx].set_edgecolor('darkred')
    bars2[max_count_idx].set_linewidth(3)

ax2.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
ax2.set_ylabel('動画数', fontsize=13, fontweight='bold')
ax2.set_title('全60分の投稿数分布（投稿者現地時刻基準）',
             fontsize=16, fontweight='bold', pad=15)
ax2.set_xticks(range(0, 60, 5))
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# 最多を注釈
max_count_minute = minutes[max_count_idx]
max_count = counts[max_count_idx]
ax2.annotate(f'最多: {max_count_minute}分\n{int(max_count)}件',
            xy=(max_count_minute, max_count), xytext=(max_count_minute + 10, max_count * 0.8),
            ha='left', fontsize=11, fontweight='bold', color='darkred',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', edgecolor='darkred', linewidth=2),
            arrowprops=dict(arrowstyle='->', color='darkred', lw=2))

# ===== グラフ3: 分類別の比較 =====
ax3 = plt.subplot(3, 1, 3)

# 各カテゴリの平均を計算
round_main = df[df['minute'].isin([0, 15, 30, 45])]['view_count'].mean()
round_10 = df[df['minute'].isin([10, 20, 40, 50])]['view_count'].mean()
round_5 = df[df['minute'] % 5 == 0]['view_count'].mean()
other = df[df['minute'] % 5 != 0]['view_count'].mean()

# カウント
count_main = len(df[df['minute'].isin([0, 15, 30, 45])])
count_10 = len(df[df['minute'].isin([10, 20, 40, 50])])
count_5 = len(df[df['minute'] % 5 == 0])
count_other = len(df[df['minute'] % 5 != 0])

categories = ['0,15,30,45分', '10,20,40,50分', '5の倍数全体', 'その他の分']
category_means = [round_main, round_10, round_5, other]
category_counts = [count_main, count_10, count_5, count_other]
category_colors = ['#FF6B6B', '#FFA726', '#FFD54F', '#66BB6A']

x_pos = np.arange(len(categories))
bars3 = ax3.bar(x_pos, category_means, color=category_colors, edgecolor='black', linewidth=2, alpha=0.85)

ax3.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
ax3.set_title('分のカテゴリ別 平均再生回数比較（投稿者現地時刻基準）',
             fontsize=16, fontweight='bold', pad=15)
ax3.set_xticks(x_pos)
ax3.set_xticklabels(categories, fontsize=11)
ax3.grid(axis='y', alpha=0.3, linestyle='--')

# 数値を表示
for i, (bar, mean, count) in enumerate(zip(bars3, category_means, category_counts)):
    ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 1.02,
            f'{int(mean):,}回\n(n={count})',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.suptitle('【詳細分析】全60分の投稿時刻別パフォーマンス（投稿者現地時刻基準）',
            fontsize=18, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/local_time_step7_all_60_minutes.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 統計サマリー
print("\n" + "="*80)
print("【全60分の分単位分析サマリー】（投稿者現地時刻基準）")
print("="*80)

print(f"\n■ 最も平均再生回数が高い分: {max_minute}分 ({int(max_mean):,}回)")
print(f"■ 最も投稿数が多い分: {max_count_minute}分 ({int(max_count)}件)")

print("\n■ カテゴリ別平均再生回数:")
for cat, mean, count in zip(categories, category_means, category_counts):
    print(f"   {cat}: {int(mean):,}回 (n={count})")

# 最も効果の高い分トップ10（5件以上）
print("\n■ 最も効果が高い分トップ10（5件以上）:")
top_minutes = minute_stats_filtered.sort_values('平均再生回数', ascending=False).head(10)
for i, row in enumerate(top_minutes.itertuples(), 1):
    print(f"   {i}位: {int(row.分)}分 - 平均{int(row.平均再生回数):,}回 (n={int(row.動画数)})")

# CSVで保存
minute_stats.to_csv('results/local_time_step7_all_minutes_stats.csv', index=False, encoding='utf-8-sig')
print(f"\n統計データを保存しました: results/local_time_step7_all_minutes_stats.csv")

print("\n" + "="*80)
print("完了！")
print("="*80)
