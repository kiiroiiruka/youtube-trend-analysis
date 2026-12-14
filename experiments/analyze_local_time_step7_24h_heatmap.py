"""
仮説3 ステップ7: 24時間の分単位ヒートマップ（現地時刻基準）
時刻×分のヒートマップで最適な投稿時刻を視覚化
投稿者現地時刻基準で分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# 現地時刻基準のデータ（分情報付き）を読み込む
df = pd.read_csv('results/subscriber_time_videos_with_minutes.csv')
print(f"総動画数: {len(df):,}件")

# 10分単位にグループ化
df['minute_group'] = (df['minute'] // 10) * 10

# 時刻×分グループのマトリックスを作成
heatmap_data = df.pivot_table(
    values='view_count',
    index='hour',
    columns='minute_group',
    aggfunc='mean'
)

# 動画数のマトリックスも作成（信頼性確認用）
count_data = df.pivot_table(
    values='view_count',
    index='hour',
    columns='minute_group',
    aggfunc='count'
)

print("\nヒートマップデータを作成しました")
print(f"時間帯: {heatmap_data.shape[0]}時間")
print(f"分グループ: {heatmap_data.shape[1]}グループ")

# グラフ作成
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))

# ===== ヒートマップ1: 平均再生回数 =====
sns.heatmap(heatmap_data, annot=False, fmt='.0f', cmap='YlOrRd',
            cbar_kws={'label': '平均再生回数'}, ax=ax1,
            linewidths=0.5, linecolor='gray')

ax1.set_xlabel('分グループ', fontsize=13, fontweight='bold')
ax1.set_ylabel('時刻', fontsize=13, fontweight='bold')
ax1.set_title('24時間×分単位の平均再生回数ヒートマップ\n（投稿者現地時刻基準）',
             fontsize=15, fontweight='bold', pad=15)
ax1.set_xticklabels([f'{int(x)}分台' for x in heatmap_data.columns], rotation=45, ha='right')
ax1.set_yticklabels([f'{int(y)}時' for y in heatmap_data.index], rotation=0)

# 最大値の位置を強調
max_val = heatmap_data.max().max()
max_pos = np.where(heatmap_data.values == max_val)
if len(max_pos[0]) > 0:
    max_hour = heatmap_data.index[max_pos[0][0]]
    max_min = heatmap_data.columns[max_pos[1][0]]
    ax1.add_patch(plt.Rectangle((max_pos[1][0], max_pos[0][0]), 1, 1,
                                fill=False, edgecolor='red', linewidth=4))
    ax1.text(max_pos[1][0] + 0.5, max_pos[0][0] + 0.5,
            f'{int(max_hour)}:{int(max_min):02d}分台\n{int(max_val):,}回',
            ha='center', va='center', fontsize=10, fontweight='bold',
            color='white',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='red', edgecolor='white', linewidth=2))

# ===== ヒートマップ2: 動画数 =====
sns.heatmap(count_data, annot=False, fmt='.0f', cmap='Blues',
            cbar_kws={'label': '動画数'}, ax=ax2,
            linewidths=0.5, linecolor='gray')

ax2.set_xlabel('分グループ', fontsize=13, fontweight='bold')
ax2.set_ylabel('時刻', fontsize=13, fontweight='bold')
ax2.set_title('24時間×分単位の動画数ヒートマップ\n（投稿者現地時刻基準）',
             fontsize=15, fontweight='bold', pad=15)
ax2.set_xticklabels([f'{int(x)}分台' for x in count_data.columns], rotation=45, ha='right')
ax2.set_yticklabels([f'{int(y)}時' for y in count_data.index], rotation=0)

# 最多投稿の位置を強調
max_count = count_data.max().max()
max_count_pos = np.where(count_data.values == max_count)
if len(max_count_pos[0]) > 0:
    max_count_hour = count_data.index[max_count_pos[0][0]]
    max_count_min = count_data.columns[max_count_pos[1][0]]
    ax2.add_patch(plt.Rectangle((max_count_pos[1][0], max_count_pos[0][0]), 1, 1,
                                fill=False, edgecolor='darkblue', linewidth=4))
    ax2.text(max_count_pos[1][0] + 0.5, max_count_pos[0][0] + 0.5,
            f'{int(max_count_hour)}:{int(max_count_min):02d}分台\n{int(max_count)}件',
            ha='center', va='center', fontsize=10, fontweight='bold',
            color='white',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='darkblue', edgecolor='white', linewidth=2))

plt.suptitle('24時間全体の分単位分析ヒートマップ（投稿者現地時刻基準）',
            fontsize=17, fontweight='bold', y=0.98, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.96])

# 保存
output_path = 'results/local_time_step7_24h_minute_heatmap.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 統計サマリー
print("\n" + "="*80)
print("【24時間ヒートマップ分析サマリー】（投稿者現地時刻基準）")
print("="*80)

print(f"\n■ 最も平均再生回数が高い時刻: {int(max_hour)}:{int(max_min):02d}分台 ({int(max_val):,}回)")
print(f"■ 最も投稿数が多い時刻: {int(max_count_hour)}:{int(max_count_min):02d}分台 ({int(max_count)}件)")

# 50分台の特徴を表示
if 50 in heatmap_data.columns:
    min50_data = heatmap_data[50].dropna()
    min50_mean = min50_data.mean()
    print(f"\n■ 50分台全体の平均再生回数: {int(min50_mean):,}回")

    # 50分台のトップ5
    min50_top = min50_data.sort_values(ascending=False).head(5)
    print("\n■ 50分台のトップ5:")
    for hour, val in min50_top.items():
        print(f"   {int(hour)}:50分台 - {int(val):,}回")

print("\n" + "="*80)
print("完了！")
print("="*80)
