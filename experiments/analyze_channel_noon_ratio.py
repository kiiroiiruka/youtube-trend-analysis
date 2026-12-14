"""
チャンネルごとの昼投稿割合を分析
昼投稿経験があるチャンネル vs ないチャンネルで、
各チャンネル内での昼投稿の割合を比較
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")
df = pd.read_csv('results/subscriber_time_videos.csv')
print(f"総動画数: {len(df):,}件")

# 昼投稿かどうかを判定
df['is_noon'] = df['hour'].between(12, 17)

print("\n" + "="*80)
print("【チャンネルごとの昼投稿割合を計算】")
print("="*80)

# チャンネルごとの集計
channel_stats = df.groupby('channel_id').agg({
    'video_id': 'count',  # そのチャンネルの動画数
    'is_noon': 'sum',  # そのチャンネルの昼投稿数
    'subscriber_count': 'first'  # チャンネル登録者数
}).rename(columns={'video_id': 'total_videos', 'is_noon': 'noon_videos'})

# 昼投稿の割合を計算
channel_stats['noon_ratio'] = (channel_stats['noon_videos'] / channel_stats['total_videos']) * 100

# 2件以上投稿しているチャンネルのみに絞る（割合を計算するため）
channel_stats_filtered = channel_stats[channel_stats['total_videos'] >= 2].copy()

print(f"\n総チャンネル数: {len(channel_stats):,}件")
print(f"2件以上投稿しているチャンネル: {len(channel_stats_filtered):,}件")

# 昼投稿経験の有無で分類
has_noon = channel_stats_filtered[channel_stats_filtered['noon_videos'] > 0]
no_noon = channel_stats_filtered[channel_stats_filtered['noon_videos'] == 0]

print(f"\n昼投稿経験あり: {len(has_noon):,}チャンネル")
print(f"昼投稿経験なし: {len(no_noon):,}チャンネル")

# 統計情報
print("\n" + "="*80)
print("【チャンネル内の昼投稿割合】")
print("="*80)

print("\n昼投稿経験ありのチャンネル:")
print(f"  平均昼投稿割合: {has_noon['noon_ratio'].mean():.1f}%")
print(f"  中央値: {has_noon['noon_ratio'].median():.1f}%")
print(f"  平均動画数: {has_noon['total_videos'].mean():.1f}件")
print(f"  平均登録者数: {has_noon['subscriber_count'].mean():,.0f}人")

print("\n昼投稿経験なしのチャンネル:")
print(f"  昼投稿割合: 0.0%（定義通り）")
print(f"  平均動画数: {no_noon['total_videos'].mean():.1f}件")
print(f"  平均登録者数: {no_noon['subscriber_count'].mean():,.0f}人")

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. ヒストグラム：昼投稿割合の分布
ax1 = axes[0, 0]
ax1.hist(has_noon['noon_ratio'], bins=20, color='#FF9B3D', alpha=0.7, edgecolor='black')
ax1.axvline(has_noon['noon_ratio'].mean(), color='red', linestyle='--', linewidth=2, 
           label=f'平均: {has_noon["noon_ratio"].mean():.1f}%')
ax1.set_xlabel('チャンネル内の昼投稿割合 (%)', fontsize=12, fontweight='bold')
ax1.set_ylabel('チャンネル数', fontsize=12, fontweight='bold')
ax1.set_title('チャンネル内の昼投稿割合の分布（昼投稿経験あり）', fontsize=14, fontweight='bold', pad=15)
ax1.legend(fontsize=11)
ax1.grid(axis='y', alpha=0.3)

# 2. 箱ひげ図：昼投稿割合
ax2 = axes[0, 1]

# 昼投稿割合で3グループに分類
low_noon = has_noon[has_noon['noon_ratio'] < 33.3]
mid_noon = has_noon[(has_noon['noon_ratio'] >= 33.3) & (has_noon['noon_ratio'] < 66.6)]
high_noon = has_noon[has_noon['noon_ratio'] >= 66.6]

box_data = [low_noon['subscriber_count'], mid_noon['subscriber_count'], high_noon['subscriber_count']]
labels = [f'低（<33%）\nn={len(low_noon)}', f'中（33-66%）\nn={len(mid_noon)}', f'高（≥66%）\nn={len(high_noon)}']

bp = ax2.boxplot(box_data, tick_labels=labels, patch_artist=True, showmeans=True)
bp['boxes'][0].set_facecolor('#e74c3c')
bp['boxes'][1].set_facecolor('#f39c12')
bp['boxes'][2].set_facecolor('#2ecc71')

ax2.set_ylabel('チャンネル登録者数（対数スケール）', fontsize=12, fontweight='bold')
ax2.set_title('昼投稿割合別のチャンネル規模', fontsize=14, fontweight='bold', pad=15)
ax2.set_yscale('log')
ax2.grid(axis='y', alpha=0.3)

# 3. 散布図：昼投稿割合 vs チャンネル登録者数
ax3 = axes[1, 0]
ax3.scatter(has_noon['noon_ratio'], has_noon['subscriber_count'], 
           alpha=0.5, s=50, color='#FF9B3D', edgecolors='black', linewidth=0.5)
ax3.set_xlabel('チャンネル内の昼投稿割合 (%)', fontsize=12, fontweight='bold')
ax3.set_ylabel('チャンネル登録者数（対数スケール）', fontsize=12, fontweight='bold')
ax3.set_title('昼投稿割合 vs チャンネル規模の相関', fontsize=14, fontweight='bold', pad=15)
ax3.set_yscale('log')
ax3.grid(alpha=0.3)

# 相関係数を計算（簡易版）
try:
    corr = has_noon['noon_ratio'].corr(np.log10(has_noon['subscriber_count']))
    ax3.text(0.05, 0.95, f'相関係数: {corr:.3f}\n(対数スケール)',
            transform=ax3.transAxes, fontsize=11, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
except:
    pass

# 4. チャンネルタイプの比較棒グラフ
ax4 = axes[1, 1]

categories = ['昼投稿経験\nあり', '昼投稿経験\nなし']
avg_subs = [has_noon['subscriber_count'].mean(), no_noon['subscriber_count'].mean()]
channel_counts = [len(has_noon), len(no_noon)]

x = np.arange(len(categories))
width = 0.35

bars1 = ax4.bar(x - width/2, avg_subs, width, label='平均登録者数', color=['#FF9B3D', '#6C5CE7'], alpha=0.8)
ax4_twin = ax4.twinx()
bars2 = ax4_twin.bar(x + width/2, channel_counts, width, label='チャンネル数', color=['#2ecc71', '#95a5a6'], alpha=0.8)

ax4.set_ylabel('平均チャンネル登録者数', fontsize=12, fontweight='bold', color='#FF9B3D')
ax4_twin.set_ylabel('チャンネル数', fontsize=12, fontweight='bold', color='#2ecc71')
ax4.set_title('昼投稿経験の有無による比較', fontsize=14, fontweight='bold', pad=15)
ax4.set_xticks(x)
ax4.set_xticklabels(categories, fontsize=11)
ax4.tick_params(axis='y', labelcolor='#FF9B3D')
ax4_twin.tick_params(axis='y', labelcolor='#2ecc71')
ax4.grid(axis='y', alpha=0.3)

# 値をバーの上に表示
for bar, val in zip(bars1, avg_subs):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(val):,}人',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

for bar, val in zip(bars2, channel_counts):
    height = bar.get_height()
    ax4_twin.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(val):,}ch',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.suptitle('チャンネルごとの昼投稿割合分析', fontsize=17, fontweight='bold', y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.96])

# 保存
output_path = 'results/channel_noon_ratio_analysis.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 詳細な分析
print("\n" + "="*80)
print("【詳細分析】")
print("="*80)

print("\n昼投稿割合別のチャンネル分布:")
print(f"  0%（昼投稿なし）: {len(no_noon):,}チャンネル")
print(f"  1-25%: {len(has_noon[has_noon['noon_ratio'] <= 25]):,}チャンネル")
print(f"  26-50%: {len(has_noon[(has_noon['noon_ratio'] > 25) & (has_noon['noon_ratio'] <= 50)]):,}チャンネル")
print(f"  51-75%: {len(has_noon[(has_noon['noon_ratio'] > 50) & (has_noon['noon_ratio'] <= 75)]):,}チャンネル")
print(f"  76-100%: {len(has_noon[has_noon['noon_ratio'] > 75]):,}チャンネル")

print("\n昼投稿を積極的に活用しているチャンネル（昼投稿割合≥50%）:")
active_noon = has_noon[has_noon['noon_ratio'] >= 50]
print(f"  チャンネル数: {len(active_noon):,}件")
print(f"  平均登録者数: {active_noon['subscriber_count'].mean():,.0f}人")
print(f"  平均動画数: {active_noon['total_videos'].mean():.1f}件")

print("\n昼投稿をあまりしないチャンネル（昼投稿割合<25%）:")
passive_noon = has_noon[has_noon['noon_ratio'] < 25]
print(f"  チャンネル数: {len(passive_noon):,}件")
print(f"  平均登録者数: {passive_noon['subscriber_count'].mean():,.0f}人")
print(f"  平均動画数: {passive_noon['total_videos'].mean():.1f}件")

print("\n" + "="*80)
print("完了！")
print("="*80)

