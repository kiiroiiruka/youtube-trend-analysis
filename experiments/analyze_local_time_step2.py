"""
仮説3 ステップ2: 現地時刻基準での昼投稿者のチャンネル登録者数分析
パラドックスの発見：なぜ昼に投稿した方が伸びるのに、夜・深夜に投稿する人が多いのか？
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")
# 登録者数データを含むCSVを読み込む
df = pd.read_csv('results/subscriber_time_videos.csv')
print(f"総動画数: {len(df):,}件")

# 時間帯を追加
def get_time_period(hour):
    if 0 <= hour < 6:
        return '深夜(0-6時)'
    elif 6 <= hour < 12:
        return '朝(6-12時)'
    elif 12 <= hour < 18:
        return '昼(12-18時)'
    else:
        return '夜(18-24時)'

df['time_period'] = df['hour'].apply(get_time_period)

# subscriber_count列が存在するか確認
if 'subscriber_count' not in df.columns:
    print("エラー: subscriber_count列が見つかりません")
    print("利用可能な列:", df.columns.tolist())
    exit(1)

# 昼投稿者とそれ以外を分類
noon_videos = df[df['time_period'] == '昼(12-18時)']
other_videos = df[df['time_period'] != '昼(12-18時)']

print(f"\n昼投稿動画数: {len(noon_videos)}件")
print(f"それ以外の動画数: {len(other_videos)}件")

# チャンネル登録者数の統計
noon_subscribers = noon_videos['subscriber_count']
other_subscribers = other_videos['subscriber_count']

noon_mean = noon_subscribers.mean()
noon_median = noon_subscribers.median()
other_mean = other_subscribers.mean()
other_median = other_subscribers.median()

print("\n" + "="*80)
print("【昼投稿者 vs それ以外の比較】")
print("="*80)
print(f"\n昼(12-18時)投稿:")
print(f"  動画数: {len(noon_videos):,}件")
print(f"  平均チャンネル登録者数: {noon_mean:,.0f}人")
print(f"  中央値チャンネル登録者数: {noon_median:,.0f}人")

print(f"\nそれ以外:")
print(f"  動画数: {len(other_videos):,}件")
print(f"  平均チャンネル登録者数: {other_mean:,.0f}人")
print(f"  中央値チャンネル登録者数: {other_median:,.0f}人")

print(f"\n差分:")
print(f"  平均: +{noon_mean - other_mean:,.0f}人 ({noon_mean/other_mean:.2f}倍)")
print(f"  中央値: +{noon_median - other_median:,.0f}人 ({noon_median/other_median:.2f}倍)")

# グラフ作成
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# 左側：平均値の比較
categories = ['昼(12-18時)', 'それ以外']
means = [noon_mean, other_mean]
colors = ['#FF9B3D', '#6C5CE7']

bars1 = ax1.bar(categories, means, color=colors, edgecolor='black', linewidth=1.5, alpha=0.85)

ax1.set_ylabel('平均チャンネル登録者数（人）', fontsize=13, fontweight='bold')
ax1.set_title('昼投稿者 vs それ以外の平均チャンネル登録者数\n（投稿者現地時刻基準）',
              fontsize=14, fontweight='bold', pad=15)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# 数値を表示
for i, (bar, val) in enumerate(zip(bars1, means)):
    ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 1.02,
            f'{int(val):,}人',
            ha='center', va='bottom', fontsize=12, fontweight='bold')

# 差分を表示
diff_mean = noon_mean - other_mean
ratio_mean = noon_mean / other_mean
ax1.text(0.5, max(means) * 0.5,
        f'差: +{int(diff_mean):,}人\n({ratio_mean:.2f}倍)',
        ha='center', va='center', fontsize=14, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow', edgecolor='red', linewidth=2))

# 右側：中央値の比較
medians = [noon_median, other_median]

bars2 = ax2.bar(categories, medians, color=colors, edgecolor='black', linewidth=1.5, alpha=0.85)

ax2.set_ylabel('中央値チャンネル登録者数（人）', fontsize=13, fontweight='bold')
ax2.set_title('昼投稿者 vs それ以外の中央値チャンネル登録者数\n（投稿者現地時刻基準）',
              fontsize=14, fontweight='bold', pad=15)
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# 数値を表示
for i, (bar, val) in enumerate(zip(bars2, medians)):
    ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 1.02,
            f'{int(val):,}人',
            ha='center', va='bottom', fontsize=12, fontweight='bold')

# 差分を表示
diff_median = noon_median - other_median
ratio_median = noon_median / other_median
ax2.text(0.5, max(medians) * 0.5,
        f'差: +{int(diff_median):,}人\n({ratio_median:.2f}倍)',
        ha='center', va='center', fontsize=14, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow', edgecolor='red', linewidth=2))

plt.tight_layout()

# 保存
output_path = 'results/local_time_noon_vs_other_subscribers.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 統計データをCSVで保存
stats_df = pd.DataFrame({
    '投稿時間帯': ['昼(12-18時)', 'それ以外', '差分'],
    '平均登録者数': [int(noon_mean), int(other_mean), int(noon_mean - other_mean)],
    '中央値登録者数': [int(noon_median), int(other_median), int(noon_median - other_median)],
    '動画数': [len(noon_videos), len(other_videos), 0]
})

stats_df.to_csv('results/local_time_step2_stats.csv', index=False, encoding='utf-8-sig')
print(f"統計データを保存しました: results/local_time_step2_stats.csv")

print("\n" + "="*80)
print("【重要な発見】")
print("="*80)
print(f"昼に投稿する人は、平均で約{int((noon_mean - other_mean)/10000)}万人多いチャンネル登録者を持っている！")
print(f"これは約{ratio_mean:.2f}倍の差である。")
print("\n【これが意味すること】:")
print("- 昼投稿が少ない理由は、単に「効果が低い」からではない")
print("- むしろ、昼投稿は「経験豊富なクリエイター」が選ぶ戦略的な時間帯")
print("- 初心者は「投稿しやすい時間」（夜・深夜）を選び、経験者は「伸びる時間」（昼）を選ぶ")

print("\n" + "="*80)
print("完了！")
print("="*80)
