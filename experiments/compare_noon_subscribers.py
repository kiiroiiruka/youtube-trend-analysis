"""
昼(12-18時)投稿者 vs それ以外の投稿者のチャンネル登録者数比較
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

# 昼に投稿したかどうかでグループ分け
df['is_noon'] = df['hour'].between(12, 17)  # 12-17時（12-18時）

noon_videos = df[df['is_noon'] == True]
other_videos = df[df['is_noon'] == False]

print(f"\n昼(12-18時)投稿: {len(noon_videos):,}件")
print(f"それ以外: {len(other_videos):,}件")

# 統計情報
print("\n" + "="*80)
print("【チャンネル登録者数の統計】")
print("="*80)

noon_stats = {
    '平均': noon_videos['subscriber_count'].mean(),
    '中央値': noon_videos['subscriber_count'].median(),
    '最小値': noon_videos['subscriber_count'].min(),
    '最大値': noon_videos['subscriber_count'].max(),
}

other_stats = {
    '平均': other_videos['subscriber_count'].mean(),
    '中央値': other_videos['subscriber_count'].median(),
    '最小値': other_videos['subscriber_count'].min(),
    '最大値': other_videos['subscriber_count'].max(),
}

print("\n昼(12-18時)投稿:")
for key, val in noon_stats.items():
    print(f"  {key}: {val:,.0f}人")

print("\nそれ以外の時間帯:")
for key, val in other_stats.items():
    print(f"  {key}: {val:,.0f}人")

# 差分を計算
print("\n【差分】")
print(f"  平均の差: {noon_stats['平均'] - other_stats['平均']:,.0f}人")
print(f"  中央値の差: {noon_stats['中央値'] - other_stats['中央値']:,.0f}人")

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. 箱ひげ図
ax1 = axes[0, 0]
box_data = [noon_videos['subscriber_count'], other_videos['subscriber_count']]
bp = ax1.boxplot(box_data, labels=['昼(12-18時)', 'それ以外'], 
                 patch_artist=True, showmeans=True)

# 色付け
bp['boxes'][0].set_facecolor('#FF9B3D')
bp['boxes'][1].set_facecolor('#6C5CE7')

ax1.set_ylabel('チャンネル登録者数', fontsize=12, fontweight='bold')
ax1.set_title('チャンネル登録者数の分布（箱ひげ図）', fontsize=14, fontweight='bold', pad=15)
ax1.set_yscale('log')  # 対数スケール
ax1.grid(axis='y', alpha=0.3)

# 2. 平均値・中央値の棒グラフ
ax2 = axes[0, 1]
x = np.arange(2)
width = 0.35

means = [noon_stats['平均'], other_stats['平均']]
medians = [noon_stats['中央値'], other_stats['中央値']]

bars1 = ax2.bar(x - width/2, means, width, label='平均', color='#FF9B3D', alpha=0.8)
bars2 = ax2.bar(x + width/2, medians, width, label='中央値', color='#6C5CE7', alpha=0.8)

ax2.set_ylabel('チャンネル登録者数', fontsize=12, fontweight='bold')
ax2.set_title('平均値・中央値の比較', fontsize=14, fontweight='bold', pad=15)
ax2.set_xticks(x)
ax2.set_xticklabels(['昼(12-18時)', 'それ以外'])
ax2.legend(fontsize=11)
ax2.grid(axis='y', alpha=0.3)

# 値をバーの上に表示
for bar in bars1:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(height):,}',
            ha='center', va='bottom', fontsize=9, fontweight='bold')

for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(height):,}',
            ha='center', va='bottom', fontsize=9, fontweight='bold')

# 3. ヒストグラム（対数スケール）
ax3 = axes[1, 0]
bins = np.logspace(np.log10(df['subscriber_count'].min()), 
                   np.log10(df['subscriber_count'].max()), 30)

ax3.hist(noon_videos['subscriber_count'], bins=bins, alpha=0.6, 
        label=f'昼(12-18時) n={len(noon_videos):,}', color='#FF9B3D', edgecolor='black')
ax3.hist(other_videos['subscriber_count'], bins=bins, alpha=0.6,
        label=f'それ以外 n={len(other_videos):,}', color='#6C5CE7', edgecolor='black')

ax3.set_xlabel('チャンネル登録者数（対数スケール）', fontsize=12, fontweight='bold')
ax3.set_ylabel('動画数', fontsize=12, fontweight='bold')
ax3.set_title('チャンネル登録者数の分布（ヒストグラム）', fontsize=14, fontweight='bold', pad=15)
ax3.set_xscale('log')
ax3.legend(fontsize=11)
ax3.grid(axis='y', alpha=0.3)

# 4. 累積分布
ax4 = axes[1, 1]

# データをソート
noon_sorted = np.sort(noon_videos['subscriber_count'])
other_sorted = np.sort(other_videos['subscriber_count'])

# 累積分布を計算
noon_cumsum = np.arange(1, len(noon_sorted) + 1) / len(noon_sorted) * 100
other_cumsum = np.arange(1, len(other_sorted) + 1) / len(other_sorted) * 100

ax4.plot(noon_sorted, noon_cumsum, label='昼(12-18時)', 
        color='#FF9B3D', linewidth=2)
ax4.plot(other_sorted, other_cumsum, label='それ以外',
        color='#6C5CE7', linewidth=2)

ax4.set_xlabel('チャンネル登録者数（対数スケール）', fontsize=12, fontweight='bold')
ax4.set_ylabel('累積割合 (%)', fontsize=12, fontweight='bold')
ax4.set_title('累積分布関数', fontsize=14, fontweight='bold', pad=15)
ax4.set_xscale('log')
ax4.legend(fontsize=11)
ax4.grid(alpha=0.3)

# 50%の線を引く
ax4.axhline(y=50, color='red', linestyle='--', alpha=0.5, linewidth=1)
ax4.text(df['subscriber_count'].max(), 50, '中央値', 
        ha='right', va='bottom', fontsize=10, color='red')

plt.suptitle('昼(12-18時)投稿者 vs それ以外：チャンネル登録者数の比較',
            fontsize=16, fontweight='bold', y=0.995)

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/noon_vs_other_subscribers.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 詳細な統計検定
print("\n" + "="*80)
print("【統計的検定】")
print("="*80)

from scipy import stats

# Mann-Whitney U検定（ノンパラメトリック）
statistic, pvalue = stats.mannwhitneyu(noon_videos['subscriber_count'], 
                                        other_videos['subscriber_count'],
                                        alternative='two-sided')

print(f"\nMann-Whitney U検定:")
print(f"  統計量: {statistic:,.0f}")
print(f"  p値: {pvalue:.6f}")

if pvalue < 0.001:
    print(f"  → 非常に有意な差あり (p < 0.001) ***")
elif pvalue < 0.01:
    print(f"  → 有意な差あり (p < 0.01) **")
elif pvalue < 0.05:
    print(f"  → 有意な差あり (p < 0.05) *")
else:
    print(f"  → 有意な差なし (p ≥ 0.05)")

print("\n" + "="*80)
print("完了！")
print("="*80)

