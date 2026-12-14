"""
仮説3 ステップ7: 15時台の分単位詳細分析（現地時刻基準）
15:00-15:59の中で、何分に投稿するのが最適かを分析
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

# 15時台のみを抽出
df_15h = df[df['hour'] == 15].copy()
print(f"15時台の動画数（投稿者現地時刻基準）: {len(df_15h):,}件")

if len(df_15h) < 10:
    print("15時台のデータが少なすぎます。分析を中止します。")
    exit()

# 分単位の統計（10分単位でグループ化）
df_15h['minute_group'] = (df_15h['minute'] // 10) * 10

minute_group_stats = df_15h.groupby('minute_group')['view_count'].agg(['mean', 'median', 'count']).round(0)
print("\n15時台の10分単位統計（投稿者現地時刻基準）:")
print(minute_group_stats)

# 詳細な分単位の統計（最低2件以上あるもののみ）
minute_stats = df_15h.groupby('minute')['view_count'].agg(['mean', 'median', 'count']).round(0)
minute_stats = minute_stats[minute_stats['count'] >= 2]  # 2件以上あるもののみ
print("\n15時台の分単位統計（2件以上、投稿者現地時刻基準）:")
print(minute_stats.head(20))

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(18, 12))

# ===== グラフ1: 10分単位の平均再生回数 =====
ax1 = axes[0, 0]

minute_groups = sorted(minute_group_stats.index)
means = [minute_group_stats.loc[m, 'mean'] for m in minute_groups]
counts = [minute_group_stats.loc[m, 'count'] for m in minute_groups]

colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(minute_groups)))
bars = ax1.bar(minute_groups, means, width=8, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# 最大値を強調
if len(means) > 0:
    max_idx = means.index(max(means))
    bars[max_idx].set_color('coral')
    bars[max_idx].set_edgecolor('darkred')
    bars[max_idx].set_linewidth(3)

ax1.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
ax1.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
ax1.set_title('15時台：10分単位の平均再生回数\n（投稿者現地時刻基準）', fontsize=15, fontweight='bold', pad=15)
ax1.set_xticks(minute_groups)
ax1.set_xticklabels([f'{m}分台' for m in minute_groups], rotation=45, ha='right')
ax1.grid(axis='y', alpha=0.3, linestyle='--')

for i, (m, mean, count) in enumerate(zip(minute_groups, means, counts)):
    if mean > 0:
        ax1.text(m, mean, f'{int(mean):,}回\n(n={int(count)})',
                ha='center', va='bottom', fontsize=9, fontweight='bold')

# ===== グラフ2: 分単位の平均再生回数（2件以上） =====
ax2 = axes[0, 1]

if len(minute_stats) > 0:
    minutes = sorted(minute_stats.index)[:30]  # 最初の30個まで表示
    means_detail = [minute_stats.loc[m, 'mean'] for m in minutes]
    counts_detail = [minute_stats.loc[m, 'count'] for m in minutes]

    colors_detail = plt.cm.viridis(np.linspace(0.3, 0.9, len(minutes)))
    bars2 = ax2.bar(minutes, means_detail, color=colors_detail, edgecolor='black', linewidth=1.5, alpha=0.85)

    # 最大値を強調
    max_detail_idx = means_detail.index(max(means_detail))
    bars2[max_detail_idx].set_color('coral')
    bars2[max_detail_idx].set_edgecolor('darkred')
    bars2[max_detail_idx].set_linewidth(3)

    ax2.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
    ax2.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
    ax2.set_title('15時台：分単位の平均再生回数（上位30分）\n（投稿者現地時刻基準）', fontsize=15, fontweight='bold', pad=15)
    ax2.set_xticks(minutes[::3])  # 3分おきに表示
    ax2.grid(axis='y', alpha=0.3, linestyle='--')

    # 最大値を注釈
    max_minute = minutes[max_detail_idx]
    max_mean_detail = means_detail[max_detail_idx]
    ax2.annotate(f'{max_minute}分\n{int(max_mean_detail):,}回',
                xy=(max_minute, max_mean_detail), xytext=(max_minute + 5, max_mean_detail * 0.8),
                ha='left', fontsize=11, fontweight='bold', color='darkred',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', edgecolor='darkred', linewidth=2),
                arrowprops=dict(arrowstyle='->', color='darkred', lw=2))

# ===== グラフ3: 投稿数の分布 =====
ax3 = axes[1, 0]

bars3 = ax3.bar(minute_groups, counts, width=8, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# 最大値を強調
max_count_idx = counts.index(max(counts))
bars3[max_count_idx].set_color('coral')
bars3[max_count_idx].set_edgecolor('darkred')
bars3[max_count_idx].set_linewidth(3)

ax3.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
ax3.set_ylabel('動画数', fontsize=13, fontweight='bold')
ax3.set_title('15時台：10分単位の投稿数分布\n（投稿者現地時刻基準）', fontsize=15, fontweight='bold', pad=15)
ax3.set_xticks(minute_groups)
ax3.set_xticklabels([f'{m}分台' for m in minute_groups], rotation=45, ha='right')
ax3.grid(axis='y', alpha=0.3, linestyle='--')

for i, (m, count) in enumerate(zip(minute_groups, counts)):
    if count > 0:
        pct = (count / len(df_15h)) * 100
        ax3.text(m, count, f'{int(count)}件\n({pct:.1f}%)',
                ha='center', va='bottom', fontsize=9, fontweight='bold')

# ===== グラフ4: キリの良い時間 vs それ以外 =====
ax4 = axes[1, 1]

# キリの良い時間（00, 15, 30, 45分）とそれ以外を分類
df_15h['is_round'] = df_15h['minute'].isin([0, 15, 30, 45])

round_mean = df_15h[df_15h['is_round']]['view_count'].mean()
round_count = len(df_15h[df_15h['is_round']])

other_mean = df_15h[~df_15h['is_round']]['view_count'].mean()
other_count = len(df_15h[~df_15h['is_round']])

categories = ['キリの良い時間\n(00,15,30,45分)', 'その他の時間']
means_compare = [round_mean, other_mean]
counts_compare = [round_count, other_count]

colors_compare = ['#FF6B6B', '#4ECDC4']
bars4 = ax4.bar(categories, means_compare, color=colors_compare, edgecolor='black', linewidth=2, alpha=0.85)

ax4.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
ax4.set_title('15時台：キリの良い時間 vs その他\n（投稿者現地時刻基準）', fontsize=15, fontweight='bold', pad=15)
ax4.grid(axis='y', alpha=0.3, linestyle='--')

for i, (cat, mean, count) in enumerate(zip(categories, means_compare, counts_compare)):
    ax4.text(i, mean, f'{int(mean):,}回\n(n={count})',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

# 差分を表示
if other_mean > 0:
    ratio = round_mean / other_mean
    ax4.text(0.5, max(means_compare) * 0.5,
            f'差: {ratio:.2f}倍',
            ha='center', va='center', fontsize=13, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.7', facecolor='yellow', edgecolor='red', linewidth=2))

plt.suptitle('【分単位分析】15時台の中で最も伸びる時刻は？（投稿者現地時刻基準）',
            fontsize=17, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/local_time_step7_15h_minute_breakdown.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 統計サマリー
print("\n" + "="*80)
print("【15時台の分単位分析サマリー】（投稿者現地時刻基準）")
print("="*80)

if len(means) > 0:
    max_group = minute_groups[max_idx]
    max_mean_group = means[max_idx]
    print(f"\n■ 最も平均再生回数が高い10分単位: {max_group}分台 ({int(max_mean_group):,}回)")

if len(minute_stats) > 0:
    best_minute = minute_stats['mean'].idxmax()
    best_mean = minute_stats.loc[best_minute, 'mean']
    best_count = minute_stats.loc[best_minute, 'count']
    print(f"■ 最も平均再生回数が高い分: 15:{best_minute:02d} ({int(best_mean):,}回、n={int(best_count)})")

print(f"\n■ キリの良い時間 vs その他:")
print(f"   キリの良い時間（00,15,30,45分）: 平均{int(round_mean):,}回 (n={round_count})")
print(f"   その他の時間: 平均{int(other_mean):,}回 (n={other_count})")
if other_mean > 0:
    print(f"   差: {ratio:.2f}倍")

# CSVで保存
minute_group_stats_df = minute_group_stats.reset_index()
minute_group_stats_df.columns = ['分グループ', '平均再生回数', '中央値再生回数', '動画数']
minute_group_stats_df.to_csv('results/local_time_step7_15h_minute_stats.csv', index=False, encoding='utf-8-sig')
print(f"\n統計データを保存しました: results/local_time_step7_15h_minute_stats.csv")

print("\n" + "="*80)
print("完了！")
print("="*80)
