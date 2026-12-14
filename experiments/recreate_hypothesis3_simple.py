"""
仮説3のグラフを再作成（シンプル版）
analyzed_data.csvから正しいJST時刻でグラフを生成
"""

import pandas as pd
import matplotlib.pyplot as plt

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")
df = pd.read_csv('results/analyzed_data.csv')
print(f"総動画数: {len(df):,}件")

# 仮説3: 投稿時間帯別の分析
fig = plt.figure(figsize=(15, 10))

# 時間帯別の平均再生回数
ax1 = plt.subplot(2, 2, 1)
time_period_stats = df.groupby('time_period')['view_count'].agg(['mean', 'count'])
order = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']
time_period_stats = time_period_stats.reindex([o for o in order if o in time_period_stats.index])

colors_time = ['#2D3561', '#FFD93D', '#FF9B3D', '#6C5CE7']
bars = ax1.bar(range(len(time_period_stats)), time_period_stats['mean'], 
               color=colors_time[:len(time_period_stats)], edgecolor='black', linewidth=1.5)

ax1.set_xticks(range(len(time_period_stats)))
ax1.set_xticklabels(time_period_stats.index, rotation=45, ha='right')
ax1.set_ylabel('平均再生回数', fontsize=12)
ax1.set_title('時間帯別の平均再生回数', fontsize=13, fontweight='bold', pad=15)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

for i, (idx, row) in enumerate(time_period_stats.iterrows()):
    ax1.text(i, row['mean'], f"{int(row['mean']):,}回\n(n={int(row['count'])})",
            ha='center', va='bottom', fontsize=10, fontweight='bold')

# 時間帯別の動画数（円グラフ）
ax2 = plt.subplot(2, 2, 2)
time_counts = df['time_period'].value_counts().reindex([o for o in order if o in df['time_period'].unique()])

wedges, texts, autotexts = ax2.pie(time_counts, labels=time_counts.index, autopct='%1.1f%%',
                                     colors=colors_time[:len(time_counts)], startangle=90,
                                     textprops={'fontsize': 11, 'weight': 'bold'})

for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontsize(10)
    autotext.set_weight('bold')

ax2.set_title('時間帯別の投稿数分布', fontsize=13, fontweight='bold', pad=15)

# 24時間別の投稿数分布
ax3 = plt.subplot(2, 1, 2)
hour_stats = df.groupby('publish_hour')['view_count'].agg(['mean', 'count'])
hour_stats = hour_stats.reindex(range(24), fill_value=0)

# 時間帯ごとに色分け
hour_colors = []
for h in range(24):
    if 0 <= h < 6:
        hour_colors.append('#2D3561')  # 深夜
    elif 6 <= h < 12:
        hour_colors.append('#FFD93D')  # 朝
    elif 12 <= h < 18:
        hour_colors.append('#FF9B3D')  # 昼
    else:
        hour_colors.append('#6C5CE7')  # 夜

bars = ax3.bar(hour_stats.index, hour_stats['count'], color=hour_colors, 
               edgecolor='black', linewidth=0.5, alpha=0.8)

# ピーク時刻を強調
max_hour = hour_stats['count'].idxmax()
max_count = hour_stats['count'].max()
bars[max_hour].set_color('coral')
bars[max_hour].set_edgecolor('darkred')
bars[max_hour].set_linewidth(2)
bars[max_hour].set_alpha(1.0)

ax3.set_xlabel('投稿時刻 (JST)', fontsize=13, fontweight='bold')
ax3.set_ylabel('動画数', fontsize=13, fontweight='bold')
ax3.set_title('24時間別の投稿数分布（ピーク時刻はオレンジで強調）', fontsize=14, fontweight='bold', pad=15)
ax3.set_xticks(range(0, 24, 2))
ax3.set_xticklabels([f'{h}時' for h in range(0, 24, 2)])
ax3.grid(axis='y', alpha=0.3, linestyle='--')

# 時間帯の背景色
ax3.axvspan(-0.5, 5.5, alpha=0.15, color='#2D3561', label='深夜(0-6時)')
ax3.axvspan(5.5, 11.5, alpha=0.15, color='#FFD93D', label='朝(6-12時)')
ax3.axvspan(11.5, 17.5, alpha=0.15, color='#FF9B3D', label='昼(12-18時)')
ax3.axvspan(17.5, 23.5, alpha=0.15, color='#6C5CE7', label='夜(18-24時)')

# ピーク時刻の注釈
ax3.annotate(f'ピーク: {max_hour}時台\n({int(max_count)}件)',
            xy=(max_hour, max_count), xytext=(max_hour, max_count + 50),
            ha='center', fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='coral', edgecolor='darkred', linewidth=2),
            arrowprops=dict(arrowstyle='->', color='darkred', lw=2))

ax3.legend(loc='center left', fontsize=10, framealpha=0.9, bbox_to_anchor=(1.02, 0.5))

plt.suptitle('仮説3: 投稿時間による視聴回数の傾向分析（登録者数データ含む）', 
             fontsize=16, fontweight='bold', y=0.995)

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/hypothesis3_time_analysis.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 統計情報を出力
print("\n" + "="*80)
print("【時間帯別統計（JST基準）】")
print("="*80)

for period in order:
    if period in time_period_stats.index:
        count = int(time_period_stats.loc[period, 'count'])
        mean_views = int(time_period_stats.loc[period, 'mean'])
        percentage = (count / len(df)) * 100
        print(f"\n{period}:")
        print(f"  動画数: {count:,}件 ({percentage:.1f}%)")
        print(f"  平均再生回数: {mean_views:,}回")

print(f"\n{'='*80}")
print("【24時間別統計】")
print(f"{'='*80}")
print(f"\nピーク時刻: {max_hour}時台 (JST)")
print(f"ピーク時の投稿数: {int(max_count)}件 ({max_count/len(df)*100:.1f}%)")

# 上位5時刻を表示
top5_hours = hour_stats['count'].nlargest(5)
print(f"\n投稿数が多い時刻 Top 5 (JST):")
for i, (hour, count) in enumerate(top5_hours.items(), 1):
    percentage = (count / len(df)) * 100
    print(f"  {i}. {hour}時台: {int(count)}件 ({percentage:.1f}%)")

print(f"\n{'='*80}")
print("完了！正しいJST時刻でグラフを作成しました")
print(f"{'='*80}")

