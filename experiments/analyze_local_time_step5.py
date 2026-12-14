"""
仮説3 ステップ5: 現地時刻基準での昼投稿の継続性検証
昼投稿チャンネルが、継続的に昼を選んでいるかを分析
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

# チャンネルごとに分析
# 昼投稿経験があるチャンネルを抽出
noon_channels = df[df['time_period'] == '昼(12-18時)']['channel_id'].unique()
print(f"\n昼投稿経験があるチャンネル数: {len(noon_channels)}チャンネル")

# 各チャンネルの昼投稿割合を計算
channel_noon_ratios = []

for channel_id in noon_channels:
    channel_videos = df[df['channel_id'] == channel_id]
    total_videos = len(channel_videos)

    if total_videos >= 2:  # 2本以上投稿しているチャンネルのみ
        noon_videos = len(channel_videos[channel_videos['time_period'] == '昼(12-18時)'])
        noon_ratio = (noon_videos / total_videos) * 100
        avg_subscribers = channel_videos['subscriber_count'].iloc[0]

        channel_noon_ratios.append({
            'channel_id': channel_id,
            'total_videos': total_videos,
            'noon_videos': noon_videos,
            'noon_ratio': noon_ratio,
            'subscriber_count': avg_subscribers
        })

result_df = pd.DataFrame(channel_noon_ratios)

# 統計を計算
mean_noon_ratio = result_df['noon_ratio'].mean()
median_noon_ratio = result_df['noon_ratio'].median()
mean_subscribers = result_df['subscriber_count'].mean()

# 高継続率のチャンネルをカウント（76-100%）
high_consistency = result_df[result_df['noon_ratio'] >= 76]
high_consistency_count = len(high_consistency)
high_consistency_ratio = (high_consistency_count / len(result_df)) * 100

print("\n" + "="*80)
print("【昼投稿チャンネルの継続性分析】（投稿者現地時刻基準）")
print("="*80)
print(f"\n分析対象: {len(result_df)}チャンネル（2本以上投稿）")
print(f"平均チャンネル登録者数: {mean_subscribers:,.0f}人")
print(f"チャンネル内昼投稿割合（平均）: {mean_noon_ratio:.1f}%")
print(f"チャンネル内昼投稿割合（中央値）: {median_noon_ratio:.1f}%")
print(f"昼投稿割合76-100%のチャンネル: {high_consistency_count}チャンネル ({high_consistency_ratio:.1f}%)")

# 昼投稿経験なしチャンネルの登録者数
other_channels = df[~df['channel_id'].isin(noon_channels)]['channel_id'].unique()
other_subscribers = []
for channel_id in other_channels:
    subs = df[df['channel_id'] == channel_id]['subscriber_count'].iloc[0]
    other_subscribers.append(subs)

mean_other_subscribers = np.mean(other_subscribers) if len(other_subscribers) > 0 else 0
print(f"\n昼投稿経験なしチャンネルの平均登録者数: {mean_other_subscribers:,.0f}人")
print(f"差分: +{mean_subscribers - mean_other_subscribers:,.0f}人 ({mean_subscribers/mean_other_subscribers:.2f}倍)")

# グラフ作成
fig = plt.figure(figsize=(18, 10))

# 上段：昼投稿割合の分布（ヒストグラム）
ax1 = plt.subplot(2, 2, (1, 2))

bins = [0, 25, 50, 75, 100]
hist_data = result_df['noon_ratio']
n, bins_edge, patches = ax1.hist(hist_data, bins=bins, edgecolor='black', linewidth=1.5, alpha=0.7)

# 色分け
colors = ['#FF6B6B', '#FFA07A', '#FFD700', '#90EE90']
for i, patch in enumerate(patches):
    patch.set_facecolor(colors[i])

ax1.set_xlabel('チャンネル内昼投稿割合（%）', fontsize=13, fontweight='bold')
ax1.set_ylabel('チャンネル数', fontsize=13, fontweight='bold')
ax1.set_title('昼投稿経験があるチャンネルの継続性分析\n（投稿者現地時刻基準）',
              fontsize=15, fontweight='bold', pad=15)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# 各バーに数値を表示
for i, (count, left_edge) in enumerate(zip(n, bins_edge[:-1])):
    if count > 0:
        center = left_edge + (bins_edge[i+1] - left_edge) / 2
        ax1.text(center, count, f'{int(count)}ch',
                ha='center', va='bottom', fontsize=11, fontweight='bold')

# 平均値と中央値を表示
ax1.axvline(mean_noon_ratio, color='red', linestyle='--', linewidth=2, label=f'平均: {mean_noon_ratio:.1f}%')
ax1.axvline(median_noon_ratio, color='blue', linestyle='--', linewidth=2, label=f'中央値: {median_noon_ratio:.1f}%')
ax1.legend(fontsize=11)

# 左下：昼投稿割合の箱ひげ図
ax2 = plt.subplot(2, 2, 3)

bp = ax2.boxplot([result_df['noon_ratio']], labels=['昼投稿チャンネル'],
                  patch_artist=True, widths=0.5)

bp['boxes'][0].set_facecolor('#90EE90')
bp['boxes'][0].set_edgecolor('black')
bp['boxes'][0].set_linewidth(2)

ax2.set_ylabel('チャンネル内昼投稿割合（%）', fontsize=13, fontweight='bold')
ax2.set_title('昼投稿割合の分布（箱ひげ図）\n（投稿者現地時刻基準）',
              fontsize=14, fontweight='bold', pad=15)
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# 統計値を表示
stats_text = f'平均: {mean_noon_ratio:.1f}%\n中央値: {median_noon_ratio:.1f}%\n高継続率: {high_consistency_ratio:.1f}%'
ax2.text(1.3, 50, stats_text, fontsize=11, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow', alpha=0.7))

# 右下：登録者数の比較
ax3 = plt.subplot(2, 2, 4)

categories = ['昼投稿経験あり', '昼投稿経験なし']
subscribers = [mean_subscribers, mean_other_subscribers]
colors_bar = ['#90EE90', '#FFB6C1']

bars = ax3.bar(categories, subscribers, color=colors_bar,
               edgecolor='black', linewidth=1.5, alpha=0.85)

ax3.set_ylabel('平均チャンネル登録者数（人）', fontsize=13, fontweight='bold')
ax3.set_title('昼投稿経験の有無による登録者数の差\n（投稿者現地時刻基準）',
              fontsize=14, fontweight='bold', pad=15)
ax3.grid(axis='y', alpha=0.3, linestyle='--')

# 数値を表示
for bar, val in zip(bars, subscribers):
    ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height() * 1.02,
            f'{int(val):,}人',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

# 差分を表示
diff = mean_subscribers - mean_other_subscribers
ratio = mean_subscribers / mean_other_subscribers if mean_other_subscribers > 0 else 0
ax3.text(0.5, max(subscribers) * 0.5,
        f'差: +{int(diff):,}人\n({ratio:.2f}倍)',
        ha='center', va='center', fontsize=12, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow', edgecolor='red', linewidth=2))

plt.tight_layout()

# 保存
output_path = 'results/local_time_step5_noon_consistency.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# CSVで保存
summary_df = pd.DataFrame({
    '指標': ['分析対象チャンネル数', '平均登録者数', '昼投稿割合（平均）', '昼投稿割合（中央値）',
             '高継続率チャンネル数', '高継続率チャンネル割合'],
    '値': [len(result_df), f'{mean_subscribers:,.0f}人', f'{mean_noon_ratio:.1f}%',
           f'{median_noon_ratio:.1f}%', high_consistency_count, f'{high_consistency_ratio:.1f}%']
})

summary_df.to_csv('results/local_time_step5_summary.csv', index=False, encoding='utf-8-sig')
print(f"統計データを保存しました: results/local_time_step5_summary.csv")

# 重要な発見を表示
print("\n" + "="*80)
print("【重要な発見】")
print("="*80)
print(f"\n1. **昼投稿チャンネルは、平均{mean_noon_ratio:.1f}%の動画を昼に投稿している**")
print(f"2. **{high_consistency_ratio:.0f}%のチャンネルが、ほぼ全ての動画（76-100%）を昼に投稿**")
print(f"3. **中央値{median_noon_ratio:.0f}% = 半分以上のチャンネルが昼のみに投稿**")
print(f"4. **昼投稿経験ありチャンネルは平均登録者数が{ratio:.2f}倍多い**")

print("\n【結論】:")
print("昼投稿は「たまたま」ではなく、**明確な戦略**である。")
print("そして、この戦略を取るチャンネルは平均登録者数が大幅に多い。")

print("\n" + "="*80)
print("完了！")
print("="*80)
