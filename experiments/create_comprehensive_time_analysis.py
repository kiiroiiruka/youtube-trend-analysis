"""
全30カ国合計の時間帯別分析を1つの画像にまとめる
- 24時間別の投稿数分布（棒グラフ）
- 時間帯別の平均再生回数（棒グラフ）
- 時間帯別の投稿数割合（円グラフ）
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
    'view_count': ['count', 'mean'],
    'video_id': 'count'
}).round(0)

time_stats.columns = ['投稿数', '平均再生回数', '動画数']
time_stats = time_stats[['投稿数', '平均再生回数']]
time_stats = time_stats.reindex([p for p in time_periods if p in time_stats.index])

# 24時間別の集計
hour_stats = df.groupby('publish_hour').agg({
    'view_count': 'count'
})
hour_stats.columns = ['投稿数']
hour_stats = hour_stats.reindex(range(24), fill_value=0)

print("\n時間帯別統計:")
print(time_stats)
print("\n24時間別投稿数（上位5時間）:")
print(hour_stats.sort_values('投稿数', ascending=False).head())

# 3つのグラフを含む図を作成
fig = plt.figure(figsize=(20, 12))

# グリッドレイアウトを使用
gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.25, left=0.08, right=0.95, top=0.92, bottom=0.08)

# 色の設定
colors = ['#2D3561', '#FFD93D', '#FF9B3D', '#6C5CE7']

# 時間ごとに色を割り当てる関数
def get_hour_color(hour):
    if 0 <= hour < 6:
        return '#2D3561'  # 深夜
    elif 6 <= hour < 12:
        return '#FFD93D'  # 朝
    elif 12 <= hour < 18:
        return '#FF9B3D'  # 昼
    else:
        return '#6C5CE7'  # 夜

# ========================================
# グラフ1: 24時間別の投稿数分布（上段全体）
# ========================================
ax1 = fig.add_subplot(gs[0, :])

hour_colors = [get_hour_color(h) for h in range(24)]
bars1 = ax1.bar(hour_stats.index, hour_stats['投稿数'],
                color=hour_colors, edgecolor='black', linewidth=0.8, alpha=0.85)

# ピーク時刻を強調
max_hour = hour_stats['投稿数'].idxmax()
max_count = hour_stats['投稿数'].max()
bars1[max_hour].set_edgecolor('red')
bars1[max_hour].set_linewidth(3)

ax1.set_xlabel('投稿時刻（投稿者現地時刻）', fontsize=14, fontweight='bold')
ax1.set_ylabel('投稿数（件）', fontsize=14, fontweight='bold')
ax1.set_title('24時間別の投稿数分布（全30カ国合計）', fontsize=16, fontweight='bold', pad=15)
ax1.set_xticks(range(0, 24, 2))
ax1.set_xticklabels([f'{h}時' for h in range(0, 24, 2)], fontsize=11)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# 時間帯の背景色を追加
ax1.axvspan(-0.5, 5.5, alpha=0.1, color='#2D3561', zorder=0)
ax1.axvspan(5.5, 11.5, alpha=0.1, color='#FFD93D', zorder=0)
ax1.axvspan(11.5, 17.5, alpha=0.1, color='#FF9B3D', zorder=0)
ax1.axvspan(17.5, 23.5, alpha=0.1, color='#6C5CE7', zorder=0)

# ピーク時刻の注釈
ax1.annotate(f'ピーク: {max_hour}時台\n({int(max_count)}件)',
            xy=(max_hour, max_count), xytext=(max_hour, max_count * 1.15),
            ha='center', fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.6', facecolor='coral', edgecolor='red', linewidth=2),
            arrowprops=dict(arrowstyle='->', color='red', lw=2))

# 凡例を追加
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='#2D3561', edgecolor='black', label='深夜(0-6時)', alpha=0.85),
    Patch(facecolor='#FFD93D', edgecolor='black', label='朝(6-12時)', alpha=0.85),
    Patch(facecolor='#FF9B3D', edgecolor='black', label='昼(12-18時)', alpha=0.85),
    Patch(facecolor='#6C5CE7', edgecolor='black', label='夜(18-24時)', alpha=0.85)
]
ax1.legend(handles=legend_elements, loc='upper right', fontsize=11, framealpha=0.9)

# ========================================
# グラフ2: 時間帯別の平均再生回数（左下）
# ========================================
ax2 = fig.add_subplot(gs[1, 0])

x = np.arange(len(time_stats))
bars2 = ax2.bar(x, time_stats['平均再生回数'], color=colors,
                edgecolor='black', linewidth=1.5, alpha=0.85, width=0.6)

ax2.set_ylabel('平均再生回数（回）', fontsize=13, fontweight='bold')
ax2.set_xlabel('時間帯（投稿者現地時刻）', fontsize=13, fontweight='bold')
ax2.set_title('時間帯別の平均再生回数（全30カ国合計）', fontsize=14, fontweight='bold', pad=15)
ax2.set_xticks(x)
ax2.set_xticklabels(time_stats.index, fontsize=11, fontweight='bold', rotation=15, ha='right')
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# 平均再生回数の数値を表示
for i, (bar, val) in enumerate(zip(bars2, time_stats['平均再生回数'])):
    ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 1.02,
            f'{int(val):,}回',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

# 最大値を強調
max_views_idx = time_stats['平均再生回数'].idxmax()
max_views_pos = list(time_stats.index).index(max_views_idx)
bars2[max_views_pos].set_edgecolor('red')
bars2[max_views_pos].set_linewidth(3)

# ========================================
# グラフ3: 時間帯別の投稿数割合（円グラフ）（右下）
# ========================================
ax3 = fig.add_subplot(gs[1, 1])


# 円グラフのデータ
sizes = time_stats['投稿数'].values
labels = time_stats.index.tolist()

# 円グラフを作成（%のみ内側表示、ラベルは凡例で下部、件数は外側）
wedges, texts, autotexts = ax3.pie(
    sizes,
    labels=None,  # ラベルは凡例で表示
    autopct='%1.1f%%',
    colors=colors,
    startangle=90,
    textprops={'fontsize': 12, 'weight': 'bold'},
    wedgeprops={'edgecolor': 'black', 'linewidth': 1.5}
)

# パーセンテージの色を白に
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontsize(13)
    autotext.set_weight('bold')

ax3.set_title('時間帯別の投稿数割合（全30カ国合計）', fontsize=14, fontweight='bold', pad=15)

# 件数を円の外側に表示
total = sum(sizes)
for i, (wedge, size) in enumerate(zip(wedges, sizes)):
    angle = (wedge.theta2 + wedge.theta1) / 2.0
    x = np.cos(np.deg2rad(angle)) * 1.1  # 外側にずらす
    y = np.sin(np.deg2rad(angle)) * 1.1
    ax3.text(
        x, y, f'{int(size):,}件', ha='center', va='center',
        fontsize=11, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8, edgecolor='black')
    )

# ラベルを下に表示（色付きマーカー付き）
ax3.legend(labels=labels, loc='center left', bbox_to_anchor=(1.05, 0.5), fontsize=11, framealpha=0.9)

# タイトル
fig.suptitle('全30カ国の時間帯別投稿傾向総合分析（投稿者現地時刻基準）',
             fontsize=18, fontweight='bold', y=0.97)

# 保存
output_path = 'results/comprehensive_time_analysis.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\n総合分析グラフを保存しました: {output_path}")
plt.close()

# 統計サマリーを表示
print("\n" + "="*80)
print("【総合分析サマリー】")
print("="*80)

print("\n■ 24時間別投稿数（上位5時間）:")
top5_hours = hour_stats.sort_values('投稿数', ascending=False).head()
for i, (hour, row) in enumerate(top5_hours.iterrows(), 1):
    count = int(row['投稿数'])
    percentage = (count / len(df)) * 100
    print(f"  {i}. {hour}時台: {count}件 ({percentage:.1f}%)")

print("\n■ 時間帯別統計:")
total_videos = time_stats['投稿数'].sum()
for period in time_stats.index:
    count = int(time_stats.loc[period, '投稿数'])
    mean_views = int(time_stats.loc[period, '平均再生回数'])
    percentage = (count / total_videos) * 100
    print(f"\n  {period}:")
    print(f"    投稿数: {count:,}件 ({percentage:.1f}%)")
    print(f"    平均再生回数: {mean_views:,}回")

# パラドックスの発見
max_count_idx = time_stats['投稿数'].idxmax()
max_views_idx = time_stats['平均再生回数'].idxmax()

print(f"\n■ 重要な発見:")
print(f"  最も投稿が多い時間帯: {max_count_idx}")
print(f"    投稿数: {int(time_stats.loc[max_count_idx, '投稿数']):,}件 ({time_stats.loc[max_count_idx, '投稿数']/total_videos*100:.1f}%)")
print(f"    平均再生回数: {int(time_stats.loc[max_count_idx, '平均再生回数']):,}回")

print(f"\n  最も平均再生回数が高い時間帯: {max_views_idx}")
print(f"    投稿数: {int(time_stats.loc[max_views_idx, '投稿数']):,}件 ({time_stats.loc[max_views_idx, '投稿数']/total_videos*100:.1f}%)")
print(f"    平均再生回数: {int(time_stats.loc[max_views_idx, '平均再生回数']):,}回")

if max_count_idx != max_views_idx:
    ratio = time_stats.loc[max_views_idx, '平均再生回数'] / time_stats.loc[max_count_idx, '平均再生回数']
    print(f"\n  【パラドックス】")
    print(f"  {max_views_idx}は{max_count_idx}の{ratio:.2f}倍伸びる！")

print(f"\n{'='*80}")
print("完了！")
print(f"{'='*80}")
