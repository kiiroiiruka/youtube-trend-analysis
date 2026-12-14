"""
Howto & Styleの4件のチャンネルが全体でどの位置にいるのかを分析
知名度依存を可視化
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import json

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# analyzed_data.csvから基本データを読み込む
df_analyzed = pd.read_csv('results/analyzed_data.csv')
print(f"総動画数: {len(df_analyzed):,}件")

# raw_data.jsonからチャンネル情報を読み込む
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

channel_info = {}
for item in data:
    channel_info[item['id']] = {
        'channel_id': item['snippet']['channelId'],
        'channel_title': item['snippet']['channelTitle'],
    }

# マージ
df_analyzed['channel_id'] = df_analyzed['video_id'].map(lambda x: channel_info.get(x, {}).get('channel_id', ''))
df_analyzed['channel_title'] = df_analyzed['video_id'].map(lambda x: channel_info.get(x, {}).get('channel_title', ''))

# subscriber_time_videos.csvから登録者数を取得
df_subs = pd.read_csv('results/subscriber_time_videos.csv')
subscriber_map = df_subs.set_index('video_id')['subscriber_count'].to_dict()

df_analyzed['subscriber_count'] = df_analyzed['video_id'].map(subscriber_map)
df = df_analyzed[df_analyzed['subscriber_count'].notna()].copy()
df['subscriber_count'] = df['subscriber_count'].astype(int)

print(f"登録者数データがある動画数: {len(df):,}件")

# Howto & Styleの動画を抽出
howto_df = df[df['category'] == 'Howto & Style'].copy()
print(f"\nHowto & Style動画数: {len(howto_df)}件")

# チャンネル別に集約
howto_channels = howto_df.groupby(['channel_id', 'channel_title']).agg({
    'subscriber_count': 'first',
    'view_count': 'mean',
    'video_id': 'count'
}).rename(columns={'video_id': 'video_count'}).reset_index()

print(f"Howto & Styleのチャンネル数: {len(howto_channels)}チャンネル")
print("\nHowto & Styleの各チャンネル:")
for idx, row in howto_channels.iterrows():
    print(f"  - {row['channel_title']}: {int(row['subscriber_count']):,}人 ({int(row['video_count'])}件)")

# 全体のチャンネル登録者数分布
all_channels = df.groupby('channel_id')['subscriber_count'].first().reset_index()
all_channels = all_channels[all_channels['subscriber_count'] > 0]  # 0除外

print(f"\n全チャンネル数: {len(all_channels):,}チャンネル")

# Howto & Styleチャンネルの順位とパーセンタイルを計算
howto_rankings = []
for idx, row in howto_channels.iterrows():
    subs = row['subscriber_count']
    rank = len(all_channels[all_channels['subscriber_count'] > subs]) + 1
    percentile = (rank / len(all_channels)) * 100
    howto_rankings.append({
        'channel_title': row['channel_title'],
        'subscriber_count': subs,
        'rank': rank,
        'percentile': percentile,
        'video_count': row['video_count']
    })

howto_rankings_df = pd.DataFrame(howto_rankings)

print("\n" + "="*80)
print("【Howto & Styleチャンネルの順位】")
print("="*80)
for idx, row in howto_rankings_df.iterrows():
    print(f"{row['channel_title']}:")
    print(f"  登録者数: {int(row['subscriber_count']):,}人")
    print(f"  順位: {int(row['rank'])}位 / {len(all_channels)}チャンネル")
    print(f"  上位: {row['percentile']:.1f}%")
    print()

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(18, 12))

# 各チャンネルの色を定義
colors = ['red', 'darkorange', 'purple', 'green']

# ===== グラフ1: 全チャンネルの登録者数分布（対数スケール）=====
ax1 = axes[0, 0]

# ヒストグラム（対数スケール）
ax1.hist(all_channels['subscriber_count'], bins=50, color='lightblue', 
         edgecolor='black', alpha=0.7, label='全チャンネル')

# Howto & Styleチャンネルを強調
for idx, row in howto_rankings_df.iterrows():
    channel_name = row['channel_title'][:15] + "..." if len(row['channel_title']) > 15 else row['channel_title']
    ax1.axvline(row['subscriber_count'], color=colors[idx], linewidth=3, 
                linestyle='--', alpha=0.8, label=channel_name)

ax1.set_xlabel('チャンネル登録者数', fontsize=13, fontweight='bold')
ax1.set_ylabel('チャンネル数', fontsize=13, fontweight='bold')
ax1.set_title('全チャンネルの登録者数分布とHowto & Styleの位置', fontsize=15, fontweight='bold', pad=15)
ax1.set_xscale('log')
ax1.legend(loc='upper right', fontsize=10)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# ===== グラフ2: 累積分布（パーセンタイル）=====
ax2 = axes[0, 1]

sorted_subs = np.sort(all_channels['subscriber_count'])
percentiles = np.arange(1, len(sorted_subs) + 1) / len(sorted_subs) * 100

ax2.plot(sorted_subs, percentiles, color='blue', linewidth=2, label='全チャンネル')

# Howto & Styleチャンネルをプロット
for idx, row in howto_rankings_df.iterrows():
    ax2.scatter(row['subscriber_count'], 100 - row['percentile'], 
               color=colors[idx], s=300, zorder=5, edgecolor='black', linewidth=2,
               label=f"{row['channel_title'][:15]}...")
    # テキストを円の右側に配置（重ならないように）
    ax2.text(row['subscriber_count'] * 1.5, 100 - row['percentile'], 
            f"上位{row['percentile']:.0f}%", 
            fontsize=9, fontweight='bold', ha='left', va='center',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray', alpha=0.8))

ax2.set_xlabel('チャンネル登録者数', fontsize=13, fontweight='bold')
ax2.set_ylabel('累積パーセンタイル（上位からの%）', fontsize=13, fontweight='bold')
ax2.set_title('Howto & Styleチャンネルの位置（累積分布）', fontsize=15, fontweight='bold', pad=15)
ax2.set_xscale('log')
ax2.legend(loc='upper left', fontsize=9)
ax2.grid(alpha=0.3, linestyle='--')

# ===== グラフ3: 順位の棒グラフ =====
ax3 = axes[1, 0]

ranks = howto_rankings_df['rank'].values
channel_names = [name[:20] + "..." if len(name) > 20 else name 
                 for name in howto_rankings_df['channel_title']]

bars = ax3.barh(range(len(ranks)), ranks, color=colors[:len(ranks)], 
               edgecolor='black', linewidth=2, alpha=0.8)

ax3.set_yticks(range(len(ranks)))
ax3.set_yticklabels(channel_names, fontsize=11)
ax3.set_xlabel('順位（1位が最も登録者数が多い）', fontsize=13, fontweight='bold')
ax3.set_title(f'Howto & Styleチャンネルの順位（全{len(all_channels):,}チャンネル中）', 
             fontsize=15, fontweight='bold', pad=15)
ax3.grid(axis='x', alpha=0.3, linestyle='--')
ax3.invert_yaxis()

# 値を表示
for i, (bar, rank, pct) in enumerate(zip(bars, ranks, howto_rankings_df['percentile'])):
    ax3.text(rank, i, f" {int(rank)}位 (上位{pct:.1f}%)", 
            va='center', fontsize=10, fontweight='bold')

# ===== グラフ4: まとめテキスト =====
ax4 = axes[1, 1]
ax4.axis('off')

avg_percentile = howto_rankings_df['percentile'].mean()
avg_rank = howto_rankings_df['rank'].mean()

summary_text = f"""
【分析結果サマリー】

■ Howto & Styleの4チャンネルの位置:

平均順位: {avg_rank:.0f}位 / {len(all_channels)}チャンネル
平均パーセンタイル: 上位{avg_percentile:.1f}%

各チャンネル:
"""

for idx, row in howto_rankings_df.iterrows():
    summary_text += f"\n{idx+1}. {row['channel_title'][:25]}\n"
    summary_text += f"   登録者数: {int(row['subscriber_count']):,}人\n"
    summary_text += f"   順位: {int(row['rank'])}位 (上位{row['percentile']:.1f}%)\n"

summary_text += f"""

【結論】

{'⚠️ 全てのチャンネルが上位10%以内' if avg_percentile < 10 else '✓ 上位に偏っている' if avg_percentile < 30 else '✓ 比較的分散している'}

Howto & Styleの高い平均再生回数は、
{'知名度（チャンネル登録者数）に大きく依存している可能性が高い。' if avg_percentile < 10 else 'ある程度知名度の影響を受けている。' if avg_percentile < 30 else 'カテゴリー自体の効果もある可能性がある。'}
"""

ax4.text(0.05, 0.95, summary_text, transform=ax4.transAxes,
        fontsize=11, verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round,pad=1', facecolor='lightyellow', edgecolor='black', linewidth=2))

plt.suptitle('【検証】Howto & Styleは知名度に依存しているのか？',
            fontsize=18, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/howto_channels_ranking.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

print("\n" + "="*80)
print("完了！")
print("="*80)

