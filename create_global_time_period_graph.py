"""
全30カ国のデータを時間帯別に集計した棒グラフを作成
各国の0~6時、6~12時、12~18時、18~24時のデータを国関係なく合計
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

# 時間帯の順序を定義
time_periods = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']

# 時間帯別の集計
time_stats = df.groupby('time_period').agg({
    'view_count': ['count', 'mean', 'median'],
    'video_id': 'count'
}).round(0)

# カラム名を整理
time_stats.columns = ['投稿数', '平均再生回数', '中央値再生回数', '動画数']
time_stats = time_stats[['投稿数', '平均再生回数', '中央値再生回数']]

# 時間帯順に並び替え
time_stats = time_stats.reindex([p for p in time_periods if p in time_stats.index])

print("\n時間帯別統計:")
print(time_stats)

# グラフを作成（2つのサブプロット：投稿数と平均再生回数）
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))

# 色の設定
colors = ['#2D3561', '#FFD93D', '#FF9B3D', '#6C5CE7']

# 左側：投稿数
x = np.arange(len(time_stats))
bars1 = ax1.bar(x, time_stats['投稿数'], color=colors,
                edgecolor='black', linewidth=1.5, alpha=0.85)

ax1.set_ylabel('投稿数（件）', fontsize=14, fontweight='bold')
ax1.set_title('時間帯別の投稿数（全30カ国合計）', fontsize=15, fontweight='bold', pad=15)
ax1.set_xticks(x)
ax1.set_xticklabels(time_stats.index, fontsize=12, fontweight='bold')
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# 投稿数の数値を表示
for i, (bar, val) in enumerate(zip(bars1, time_stats['投稿数'])):
    percentage = (val / time_stats['投稿数'].sum() * 100)
    ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height(),
            f'{int(val):,}件\n({percentage:.1f}%)',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

# 右側：平均再生回数
bars2 = ax2.bar(x, time_stats['平均再生回数'], color=colors,
                edgecolor='black', linewidth=1.5, alpha=0.85)

ax2.set_ylabel('平均再生回数（回）', fontsize=14, fontweight='bold')
ax2.set_title('時間帯別の平均再生回数（全30カ国合計）', fontsize=15, fontweight='bold', pad=15)
ax2.set_xticks(x)
ax2.set_xticklabels(time_stats.index, fontsize=12, fontweight='bold')
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# 平均再生回数の数値を表示
for i, (bar, val) in enumerate(zip(bars2, time_stats['平均再生回数'])):
    ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height(),
            f'{int(val):,}回',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

# 最大値の時間帯を強調
max_count_idx = time_stats['投稿数'].idxmax()
max_views_idx = time_stats['平均再生回数'].idxmax()

max_count_pos = list(time_stats.index).index(max_count_idx)
max_views_pos = list(time_stats.index).index(max_views_idx)

bars1[max_count_pos].set_edgecolor('red')
bars1[max_count_pos].set_linewidth(3)

bars2[max_views_pos].set_edgecolor('red')
bars2[max_views_pos].set_linewidth(3)

plt.suptitle('全30カ国の時間帯別投稿傾向分析（投稿者現地時刻基準）',
             fontsize=17, fontweight='bold', y=0.98)

plt.tight_layout(rect=[0, 0, 1, 0.96])

# 保存
output_path = 'results/global_time_period_analysis.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 単一の棒グラフバージョン（投稿数のみ、より大きく）
fig, ax = plt.subplots(figsize=(14, 10))

bars = ax.bar(x, time_stats['投稿数'], color=colors,
              edgecolor='black', linewidth=2, alpha=0.85, width=0.6)

ax.set_ylabel('投稿数（件）', fontsize=16, fontweight='bold')
ax.set_xlabel('時間帯（投稿者現地時刻）', fontsize=16, fontweight='bold')
ax.set_title('全30カ国の時間帯別投稿数\n（各国の現地時刻で0~6時、6~12時、12~18時、18~24時のデータを合計）',
             fontsize=18, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(time_stats.index, fontsize=14, fontweight='bold')
ax.grid(axis='y', alpha=0.3, linestyle='--')

# 投稿数と割合を表示
for i, (bar, val) in enumerate(zip(bars, time_stats['投稿数'])):
    percentage = (val / time_stats['投稿数'].sum() * 100)
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 1.02,
            f'{int(val):,}件',
            ha='center', va='bottom', fontsize=14, fontweight='bold')
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 0.5,
            f'{percentage:.1f}%',
            ha='center', va='center', fontsize=16, fontweight='bold',
            color='white',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='black', alpha=0.7))

# 最大値を強調
bars[max_count_pos].set_edgecolor('red')
bars[max_count_pos].set_linewidth(4)

plt.tight_layout()

# 保存
output_path2 = 'results/global_time_period_count_only.png'
plt.savefig(output_path2, dpi=300, bbox_inches='tight')
print(f"投稿数のみのグラフを保存しました: {output_path2}")
plt.close()

# 統計情報を出力
print("\n" + "="*80)
print("【全30カ国合計の時間帯別統計】")
print("="*80)

total_videos = time_stats['投稿数'].sum()

for period in time_stats.index:
    count = int(time_stats.loc[period, '投稿数'])
    mean_views = int(time_stats.loc[period, '平均再生回数'])
    median_views = int(time_stats.loc[period, '中央値再生回数'])
    percentage = (count / total_videos) * 100

    print(f"\n{period}:")
    print(f"  投稿数: {count:,}件 ({percentage:.1f}%)")
    print(f"  平均再生回数: {mean_views:,}回")
    print(f"  中央値再生回数: {median_views:,}回")

print(f"\n総動画数: {int(total_videos):,}件")

# 重要な発見をハイライト
print(f"\n{'='*80}")
print("【重要な発見】")
print(f"{'='*80}")
print(f"最も投稿が多い時間帯: {max_count_idx} ({int(time_stats.loc[max_count_idx, '投稿数']):,}件, {time_stats.loc[max_count_idx, '投稿数']/total_videos*100:.1f}%)")
print(f"最も平均再生回数が高い時間帯: {max_views_idx} ({int(time_stats.loc[max_views_idx, '平均再生回数']):,}回)")

# 投稿が多い時間帯と再生回数が高い時間帯の比較
if max_count_idx != max_views_idx:
    ratio = time_stats.loc[max_views_idx, '平均再生回数'] / time_stats.loc[max_count_idx, '平均再生回数']
    print(f"\nパラドックス:")
    print(f"  投稿が最も多い{max_count_idx}の平均再生回数: {int(time_stats.loc[max_count_idx, '平均再生回数']):,}回")
    print(f"  最も伸びる{max_views_idx}の平均再生回数: {int(time_stats.loc[max_views_idx, '平均再生回数']):,}回")
    print(f"  → {max_views_idx}は{max_count_idx}の{ratio:.2f}倍伸びる")

print(f"\n{'='*80}")
print("完了！")
print(f"{'='*80}")
