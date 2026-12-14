"""
仮説3 ステップ7: 24時間全体の分単位分析（現地時刻基準）
全時間帯で10分単位のトップ10を分析
投稿者現地時刻基準で分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# 現地時刻基準のデータ（分情報付き）を読み込む
df = pd.read_csv('results/subscriber_time_videos_with_minutes.csv')
print(f"総動画数: {len(df):,}件")

# 時刻を「時:分台」形式に変換（10分単位）
df['minute_group'] = (df['minute'] // 10) * 10
df['time_label'] = df['hour'].astype(str) + ':' + df['minute_group'].astype(str).str.zfill(2) + '分台'

# 時刻ごとの統計
time_stats = df.groupby('time_label')['view_count'].agg(['mean', 'count']).reset_index()
time_stats.columns = ['時刻', '平均再生回数', '動画数']

# 動画数が10件以上のものに絞る（信頼性のため）
time_stats = time_stats[time_stats['動画数'] >= 10]

# 平均再生回数でソート
time_stats = time_stats.sort_values('平均再生回数', ascending=False)

print("\n24時間全体のトップ10（10分単位、投稿者現地時刻基準）:")
print(time_stats.head(10).to_string(index=False))

# グラフ作成
fig, ax = plt.subplots(figsize=(16, 10))

top_n = 15
top_times = time_stats.head(top_n)

# カラーマップ
colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(top_times)))

# 横棒グラフ
y_pos = np.arange(len(top_times))
bars = ax.barh(y_pos, top_times['平均再生回数'], color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# トップ3を強調
for i in range(min(3, len(bars))):
    bars[i].set_edgecolor('darkred')
    bars[i].set_linewidth(3)

ax.set_yticks(y_pos)
ax.set_yticklabels(top_times['時刻'], fontsize=12, fontweight='bold')
ax.invert_yaxis()  # 上から順に表示
ax.set_xlabel('平均再生回数', fontsize=14, fontweight='bold')
ax.set_title(f'24時間全体のトップ{top_n}投稿時刻（10分単位、投稿者現地時刻基準）',
            fontsize=16, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3, linestyle='--')

# 数値を表示
for i, (bar, row) in enumerate(zip(bars, top_times.itertuples())):
    value = row.平均再生回数
    count = row.動画数
    ax.text(value, bar.get_y() + bar.get_height()/2,
           f' {int(value):,}回 (n={int(count)})',
           va='center', ha='left', fontsize=10, fontweight='bold')

# ランク番号を追加
for i, bar in enumerate(bars):
    ax.text(-50000, bar.get_y() + bar.get_height()/2,
           f'{i+1}',
           va='center', ha='right', fontsize=12, fontweight='bold', color='darkred')

plt.tight_layout()

# 保存
output_path = 'results/local_time_step7_24h_minute_simple.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# CSVで保存
top_times.to_csv('results/local_time_step7_24h_top_times.csv', index=False, encoding='utf-8-sig')
print(f"統計データを保存しました: results/local_time_step7_24h_top_times.csv")

# トップ3の詳細を表示
print("\n" + "="*80)
print("【トップ3の詳細】（投稿者現地時刻基準）")
print("="*80)
for i, row in enumerate(top_times.head(3).itertuples()):
    print(f"\n{i+1}位: {row.時刻}")
    print(f"   平均再生回数: {int(row.平均再生回数):,}回")
    print(f"   動画数: {int(row.動画数)}件")

# 50分台の特徴を分析
df['is_50min'] = df['minute_group'] == 50
min50_mean = df[df['is_50min']]['view_count'].mean()
other_mean = df[~df['is_50min']]['view_count'].mean()

print("\n" + "="*80)
print("【50分台の特徴分析】（投稿者現地時刻基準）")
print("="*80)
print(f"50分台の平均再生回数: {int(min50_mean):,}回")
print(f"その他の平均再生回数: {int(other_mean):,}回")
print(f"差: {min50_mean/other_mean:.2f}倍")

print("\n" + "="*80)
print("完了！")
print("="*80)
