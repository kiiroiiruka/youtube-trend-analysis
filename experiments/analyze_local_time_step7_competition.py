"""
仮説3 ステップ7: 競合度分析（現地時刻基準）
投稿数（競合度）と平均再生回数の関係を分析
「競合が少ない分ほど伸びやすい」という仮説を検証
投稿者現地時刻基準で分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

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

# 10件以上のデータがあるもののみ（信頼性のため）
minute_stats_filtered = minute_stats[minute_stats['動画数'] >= 10].copy()

print(f"\n分単位統計（10件以上）: {len(minute_stats_filtered)}個の分")

# 相関係数を計算
correlation = minute_stats_filtered['動画数'].corr(minute_stats_filtered['平均再生回数'])
print(f"\n相関係数（動画数 vs 平均再生回数）: {correlation:.3f}")

# 回帰分析
slope, intercept, r_value, p_value, std_err = stats.linregress(
    minute_stats_filtered['動画数'],
    minute_stats_filtered['平均再生回数']
)
print(f"決定係数 R2: {r_value**2:.3f}")
print(f"p値: {p_value:.4f}")

# グラフ作成 - 3段構成
fig = plt.figure(figsize=(20, 18))

# ===== グラフ1: 散布図（競合度 vs 平均再生回数） =====
ax1 = plt.subplot(3, 1, 1)

# 散布図
x = minute_stats_filtered['動画数']
y = minute_stats_filtered['平均再生回数']
minutes = minute_stats_filtered['分']

# カテゴリ別に色分け
colors = []
for m in minutes:
    if m in [0, 15, 30, 45]:
        colors.append('#FF6B6B')  # 赤系（キリの良い）
    elif m == 59:
        colors.append('#9C27B0')  # 紫（59分）
    elif m == 50:
        colors.append('#FF9800')  # オレンジ（50分）
    elif m % 10 == 0:
        colors.append('#FFA726')  # オレンジ系（10の倍数）
    else:
        colors.append('#66BB6A')  # 緑系（その他）

scatter = ax1.scatter(x, y, c=colors, s=200, alpha=0.7, edgecolors='black', linewidths=2)

# 回帰線
x_line = np.linspace(x.min(), x.max(), 100)
y_line = slope * x_line + intercept
ax1.plot(x_line, y_line, 'r--', linewidth=3, alpha=0.8, label=f'回帰線 (R2={r_value**2:.3f})')

# 重要な点にラベル
important_minutes = [0, 59, 50, 15, 30, 45]
for i, row in minute_stats_filtered.iterrows():
    if row['分'] in important_minutes:
        ax1.annotate(f"{int(row['分'])}分\n{int(row['平均再生回数']):,}回\n({int(row['動画数'])}件)",
                    xy=(row['動画数'], row['平均再生回数']),
                    xytext=(10, 10), textcoords='offset points',
                    fontsize=10, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', edgecolor='black', linewidth=1.5, alpha=0.8),
                    arrowprops=dict(arrowstyle='->', color='black', lw=1.5))

ax1.set_xlabel('投稿数（競合度）', fontsize=15, fontweight='bold')
ax1.set_ylabel('平均再生回数', fontsize=15, fontweight='bold')
ax1.set_title('【競合度分析】投稿数 vs 平均再生回数の関係\n（投稿者現地時刻基準、10件以上のデータ）',
             fontsize=17, fontweight='bold', pad=20)
ax1.grid(True, alpha=0.3, linestyle='--')
ax1.legend(fontsize=12, loc='upper right')

# 相関係数を表示
ax1.text(0.05, 0.95, f'相関係数: {correlation:.3f}\np値: {p_value:.4f}\n{"統計的に有意" if p_value < 0.05 else "統計的に有意でない"}',
        transform=ax1.transAxes, fontsize=13, fontweight='bold',
        verticalalignment='top',
        bbox=dict(boxstyle='round,pad=1', facecolor='lightblue', edgecolor='darkblue', linewidth=2))

# ===== グラフ2: 競合度カテゴリ別の平均再生回数 =====
ax2 = plt.subplot(3, 1, 2)

# 競合度でカテゴリ分け
df['minute_count'] = df['minute'].map(dict(zip(minute_stats['分'], minute_stats['動画数'])))

# カテゴリ定義
df['competition_level'] = pd.cut(df['minute_count'],
                                  bins=[0, 50, 100, 200, 2000],
                                  labels=['低競合\n(50件以下)', '中競合\n(51-100件)', '高競合\n(101-200件)', '超高競合\n(201件以上)'])

# カテゴリ別の統計
competition_stats = df.groupby('competition_level', observed=True)['view_count'].agg(['mean', 'count']).reset_index()
competition_stats.columns = ['競合レベル', '平均再生回数', '動画数']

categories = competition_stats['競合レベル']
means = competition_stats['平均再生回数']
counts = competition_stats['動画数']

# 色分け（競合度が低いほど緑）
colors_bar = ['#66BB6A', '#FFD54F', '#FFA726', '#EF5350']

x_pos = np.arange(len(categories))
bars = ax2.bar(x_pos, means, color=colors_bar, edgecolor='black', linewidth=2, alpha=0.85, width=0.6)

# 最大値を強調
max_idx = means.idxmax()
bars[max_idx].set_edgecolor('darkgreen')
bars[max_idx].set_linewidth(4)

ax2.set_ylabel('平均再生回数', fontsize=15, fontweight='bold')
ax2.set_title('競合レベル別の平均再生回数比較（投稿者現地時刻基準）',
             fontsize=17, fontweight='bold', pad=20)
ax2.set_xticks(x_pos)
ax2.set_xticklabels(categories, fontsize=13, fontweight='bold')
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# 数値を表示
for i, (bar, mean, count) in enumerate(zip(bars, means, counts)):
    ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 1.02,
            f'{int(mean):,}回\n(n={int(count)})',
            ha='center', va='bottom', fontsize=12, fontweight='bold')

# 低競合と超高競合の差を強調
if len(means) >= 2:
    low_comp_mean = means.iloc[0]
    high_comp_mean = means.iloc[-1]
    if high_comp_mean > 0:
        ratio = low_comp_mean / high_comp_mean
        ax2.text(0.5, max(means) * 0.5,
                f'低競合は超高競合の\n{ratio:.2f}倍！',
                ha='center', va='center', fontsize=16, fontweight='bold',
                bbox=dict(boxstyle='round,pad=1', facecolor='yellow', edgecolor='red', linewidth=3),
                transform=ax2.transData)

# ===== グラフ3: 投稿数ランキング（トップ10とワースト10） =====
ax3 = plt.subplot(3, 1, 3)

# トップ10とワースト10
top10_counts = minute_stats.nlargest(10, '動画数')[['分', '動画数', '平均再生回数']].copy()
bottom10_counts = minute_stats.nsmallest(10, '動画数')[['分', '動画数', '平均再生回数']].copy()

# 統合してソート
combined = pd.concat([top10_counts, bottom10_counts]).drop_duplicates().sort_values('動画数', ascending=True)

# 横棒グラフ
y_pos = np.arange(len(combined))
colors_rank = []
for m in combined['分']:
    if m == 0:
        colors_rank.append('#FF0000')  # 0分は赤
    elif m == 59:
        colors_rank.append('#9C27B0')  # 59分は紫
    elif m == 50:
        colors_rank.append('#FF9800')  # 50分はオレンジ
    elif combined[combined['分'] == m]['動画数'].values[0] > 200:
        colors_rank.append('#EF5350')  # 高競合は赤系
    else:
        colors_rank.append('#66BB6A')  # 低競合は緑系

bars3 = ax3.barh(y_pos, combined['動画数'], color=colors_rank, edgecolor='black', linewidth=1.5, alpha=0.85)

ax3.set_yticks(y_pos)
labels = []
for _, row in combined.iterrows():
    avg = int(row['平均再生回数'])
    labels.append(f"{int(row['分'])}分 (平均{avg:,}回)")
ax3.set_yticklabels(labels, fontsize=10, fontweight='bold')
ax3.set_xlabel('投稿数（競合度）', fontsize=15, fontweight='bold')
ax3.set_title('投稿数ランキング：競合が激しい分 vs 少ない分（投稿者現地時刻基準）',
             fontsize=17, fontweight='bold', pad=20)
ax3.grid(axis='x', alpha=0.3, linestyle='--')

# 0分を強調
zero_idx = combined[combined['分'] == 0].index[0]
zero_pos = list(combined.index).index(zero_idx)
bars3[zero_pos].set_edgecolor('darkred')
bars3[zero_pos].set_linewidth(3)

plt.suptitle('【競合度分析】なぜ59分が最強で、0分が弱いのか？（投稿者現地時刻基準）',
            fontsize=19, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/local_time_step7_competition_analysis.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 統計サマリー
print("\n" + "="*80)
print("【競合度分析サマリー】（投稿者現地時刻基準）")
print("="*80)

print(f"\n■ 相関分析:")
print(f"   相関係数: {correlation:.3f}")
print(f"   決定係数 R²: {r_value**2:.3f}")
print(f"   p値: {p_value:.4f}")
if p_value < 0.05:
    print(f"   → 統計的に有意な負の相関あり（競合が多いほど再生回数が低い）")
else:
    print(f"   → 統計的に有意ではない")

print(f"\n■ 競合レベル別平均再生回数:")
for _, row in competition_stats.iterrows():
    print(f"   {row['競合レベル']}: {int(row['平均再生回数']):,}回 (n={int(row['動画数'])})")

if len(means) >= 2:
    print(f"\n   → 低競合は超高競合の{ratio:.2f}倍の再生回数！")

print(f"\n■ 最も競合が激しい分（トップ5）:")
top5_competition = minute_stats.nlargest(5, '動画数')
for i, row in enumerate(top5_competition.itertuples(), 1):
    print(f"   {i}位: {int(row.分)}分 - {int(row.動画数)}件投稿、平均{int(row.平均再生回数):,}回")

print(f"\n■ 最も競合が少ない分（トップ5、10件以上）:")
low_competition = minute_stats_filtered.nsmallest(5, '動画数')
for i, row in enumerate(low_competition.itertuples(), 1):
    print(f"   {i}位: {int(row.分)}分 - {int(row.動画数)}件投稿、平均{int(row.平均再生回数):,}回")

# 0分 vs 59分の比較
min0 = minute_stats[minute_stats['分'] == 0].iloc[0]
min59 = minute_stats[minute_stats['分'] == 59].iloc[0]

print(f"\n■ 0分 vs 59分の比較:")
print(f"   0分: {int(min0['動画数'])}件投稿、平均{int(min0['平均再生回数']):,}回")
print(f"   59分: {int(min59['動画数'])}件投稿、平均{int(min59['平均再生回数']):,}回")
print(f"   → 投稿数は{min0['動画数']/min59['動画数']:.1f}倍の差")
print(f"   → 平均再生回数は{min59['平均再生回数']/min0['平均再生回数']:.1f}倍の差")

# CSVで保存
competition_stats.to_csv('results/local_time_step7_competition_stats.csv', index=False, encoding='utf-8-sig')
minute_stats_filtered.to_csv('results/local_time_step7_minute_competition_detail.csv', index=False, encoding='utf-8-sig')
print(f"\n統計データを保存しました:")
print(f"  - results/local_time_step7_competition_stats.csv")
print(f"  - results/local_time_step7_minute_competition_detail.csv")

print("\n" + "="*80)
print("完了！")
print("="*80)
