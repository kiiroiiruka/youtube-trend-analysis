"""
チャンネル登録者数層別の昼(12-18時)投稿割合グラフ
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")
df = pd.read_csv('results/subscriber_time_analysis.csv')

# データを確認
print("\n【データ確認】")
print(df.to_string())

# グラフ作成
fig, axes = plt.subplots(1, 2, figsize=(18, 8))

# 登録者数層の順序
tiers = ['1万未満', '1-10万', '10-100万', '100万-1000万', '1000万以上']
colors = ['#34495e', '#e74c3c', '#f39c12', '#3498db', '#9b59b6']

# 各時間帯の割合を取得
noon_pcts = []
morning_pcts = []
evening_pcts = []
midnight_pcts = []
total_videos = []

for tier in tiers:
    row = df[df['subscriber_tier'] == tier]
    if len(row) > 0:
        noon_pcts.append(row['昼(12-18時)_percent'].values[0])
        morning_pcts.append(row['朝(6-12時)_percent'].values[0])
        evening_pcts.append(row['夜(18-24時)_percent'].values[0])
        midnight_pcts.append(row['深夜(0-6時)_percent'].values[0])
        total_videos.append(row['total_videos'].values[0])

# グラフ1: 昼投稿の割合（棒グラフ）
ax1 = axes[0]
x = np.arange(len(tiers))
bars = ax1.bar(x, noon_pcts, color=colors, edgecolor='black', linewidth=1.5, alpha=0.85)

ax1.set_xlabel('チャンネル登録者数', fontsize=13, fontweight='bold')
ax1.set_ylabel('昼(12-18時)の投稿割合 (%)', fontsize=13, fontweight='bold')
ax1.set_title('チャンネル登録者数別：昼(12-18時)投稿の割合', fontsize=15, fontweight='bold', pad=20)
ax1.set_xticks(x)
ax1.set_xticklabels(tiers, rotation=45, ha='right', fontsize=11)
ax1.set_ylim(0, max(noon_pcts) * 1.2)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# 値とサンプル数をバーの上に表示
for i, (bar, pct, total) in enumerate(zip(bars, noon_pcts, total_videos)):
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
            f'{pct:.1f}%\n(n={int(total):,})',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

# 平均線を引く
avg_noon = np.mean(noon_pcts)
ax1.axhline(y=avg_noon, color='red', linestyle='--', linewidth=2, alpha=0.7, label=f'平均: {avg_noon:.1f}%')
ax1.legend(fontsize=11, loc='upper right')

# グラフ2: 全時間帯の積み上げ棒グラフ
ax2 = axes[1]

# 積み上げ棒グラフのデータ
midnight_array = np.array(midnight_pcts)
morning_array = np.array(morning_pcts)
noon_array = np.array(noon_pcts)
evening_array = np.array(evening_pcts)

# 積み上げ
p1 = ax2.bar(x, midnight_array, color='#2D3561', edgecolor='black', linewidth=0.5, label='深夜(0-6時)')
p2 = ax2.bar(x, morning_array, bottom=midnight_array, color='#FFD93D', edgecolor='black', linewidth=0.5, label='朝(6-12時)')
p3 = ax2.bar(x, noon_array, bottom=midnight_array+morning_array, color='#FF9B3D', edgecolor='black', linewidth=0.5, label='昼(12-18時)')
p4 = ax2.bar(x, evening_array, bottom=midnight_array+morning_array+noon_array, color='#6C5CE7', edgecolor='black', linewidth=0.5, label='夜(18-24時)')

ax2.set_xlabel('チャンネル登録者数', fontsize=13, fontweight='bold')
ax2.set_ylabel('投稿割合 (%)', fontsize=13, fontweight='bold')
ax2.set_title('チャンネル登録者数別：時間帯別投稿割合（積み上げ）', fontsize=15, fontweight='bold', pad=20)
ax2.set_xticks(x)
ax2.set_xticklabels(tiers, rotation=45, ha='right', fontsize=11)
ax2.set_ylim(0, 105)
ax2.legend(loc='upper right', fontsize=11, framealpha=0.9)
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# 各セグメントに割合を表示（昼のみ）
for i, (mid_val, morn_val, noon_val) in enumerate(zip(midnight_array, morning_array, noon_array)):
    # 昼の中心位置に表示
    y_pos = mid_val + morn_val + noon_val/2
    ax2.text(i, y_pos, f'{noon_val:.1f}%',
            ha='center', va='center', fontsize=10, fontweight='bold', color='white')

plt.suptitle('チャンネル登録者数と昼投稿の関係分析', fontsize=17, fontweight='bold', y=0.98)
plt.tight_layout(rect=[0, 0, 1, 0.96])

# 保存
output_path = 'results/noon_posting_by_subscriber_tier.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 統計情報を出力
print("\n" + "="*80)
print("【チャンネル登録者数別：昼投稿の割合】")
print("="*80)

for i, tier in enumerate(tiers):
    print(f"\n{tier}:")
    print(f"  総動画数: {int(total_videos[i]):,}件")
    print(f"  昼(12-18時): {noon_pcts[i]:.1f}%")
    print(f"  朝(6-12時): {morning_pcts[i]:.1f}%")
    print(f"  夜(18-24時): {evening_pcts[i]:.1f}%")
    print(f"  深夜(0-6時): {midnight_pcts[i]:.1f}%")

# 傾向分析
print("\n" + "="*80)
print("【傾向分析】")
print("="*80)

max_noon_idx = np.argmax(noon_pcts)
min_noon_idx = np.argmin(noon_pcts)

print(f"\n昼投稿が最も多い層: {tiers[max_noon_idx]} ({noon_pcts[max_noon_idx]:.1f}%)")
print(f"昼投稿が最も少ない層: {tiers[min_noon_idx]} ({noon_pcts[min_noon_idx]:.1f}%)")
print(f"差: {noon_pcts[max_noon_idx] - noon_pcts[min_noon_idx]:.1f}ポイント")

# 相関
print(f"\n【考察】")
if noon_pcts[0] < noon_pcts[2]:  # 1万未満 < 10-100万
    print("✓ 登録者数が増えるほど、昼投稿の割合が高くなる傾向")
else:
    print("✓ 登録者数と昼投稿の割合に明確な相関は見られない")

print("\n" + "="*80)
print("完了！")
print("="*80)

