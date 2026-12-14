"""
15時台の分単位詳細分析
15:00-15:59の中で、何分に投稿するのが最適かを分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import json
from datetime import datetime

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# raw_data.jsonから読み込む
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# データフレーム化
records = []
for item in data:
    channel_stats = item.get('channelStatistics', {})
    published_at_str = item['snippet']['publishedAt']
    
    # UTC時刻をパース
    published_at_utc = datetime.strptime(published_at_str.replace('Z', '+00:00').split('+')[0], '%Y-%m-%dT%H:%M:%S')
    
    # JSTに変換（UTC+9）
    hour_jst = (published_at_utc.hour + 9) % 24
    minute_jst = published_at_utc.minute
    
    records.append({
        'video_id': item['id'],
        'published_at': published_at_str,
        'hour_jst': hour_jst,
        'minute_jst': minute_jst,
        'view_count': int(item['statistics'].get('viewCount', 0)),
        'subscriber_count': int(channel_stats.get('subscriberCount', 0)) if channel_stats else 0,
    })

df = pd.DataFrame(records)
print(f"総動画数: {len(df):,}件")

# 15時台のみを抽出
df_15h = df[df['hour_jst'] == 15].copy()
print(f"15時台の動画数: {len(df_15h):,}件")

if len(df_15h) < 10:
    print("15時台のデータが少なすぎます。分析を中止します。")
    exit()

# 分単位の統計（10分単位でグループ化）
df_15h['minute_group'] = (df_15h['minute_jst'] // 10) * 10

minute_group_stats = df_15h.groupby('minute_group')['view_count'].agg(['mean', 'median', 'count']).round(0)
print("\n15時台の10分単位統計:")
print(minute_group_stats)

# 詳細な分単位の統計（最低3件以上あるもののみ）
minute_stats = df_15h.groupby('minute_jst')['view_count'].agg(['mean', 'median', 'count']).round(0)
minute_stats = minute_stats[minute_stats['count'] >= 2]  # 2件以上あるもののみ
print("\n15時台の分単位統計（2件以上）:")
print(minute_stats.head(20))

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(18, 12))

# ===== グラフ1: 10分単位の平均再生回数 =====
ax1 = axes[0, 0]

minute_groups = sorted(minute_group_stats.index)
means = [minute_group_stats.loc[m, 'mean'] for m in minute_groups]
counts = [minute_group_stats.loc[m, 'count'] for m in minute_groups]

colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(minute_groups)))
bars = ax1.bar(minute_groups, means, width=8, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# 最大値を強調
if len(means) > 0:
    max_idx = means.index(max(means))
    bars[max_idx].set_color('coral')
    bars[max_idx].set_edgecolor('darkred')
    bars[max_idx].set_linewidth(3)

ax1.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
ax1.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
ax1.set_title('15時台：10分単位の平均再生回数', fontsize=15, fontweight='bold', pad=15)
ax1.set_xticks(minute_groups)
ax1.set_xticklabels([f'{m}分台' for m in minute_groups], rotation=45, ha='right')
ax1.grid(axis='y', alpha=0.3, linestyle='--')

for i, (m, mean, count) in enumerate(zip(minute_groups, means, counts)):
    if mean > 0:
        ax1.text(m, mean, f'{int(mean):,}回\n(n={int(count)})',
                ha='center', va='bottom', fontsize=9, fontweight='bold')

# ===== グラフ2: 分単位の投稿数分布 =====
ax2 = axes[0, 1]

# 全分（0-59）の投稿数
all_minutes = list(range(0, 60))
minute_counts = []
for m in all_minutes:
    count = len(df_15h[df_15h['minute_jst'] == m])
    minute_counts.append(count)

# 5分ごとに色を変える
colors2 = []
for m in all_minutes:
    if m % 10 == 0:
        colors2.append('coral')
    elif m % 5 == 0:
        colors2.append('orange')
    else:
        colors2.append('skyblue')

bars2 = ax2.bar(all_minutes, minute_counts, color=colors2, edgecolor='black', linewidth=0.5, alpha=0.8)

ax2.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
ax2.set_ylabel('動画数', fontsize=13, fontweight='bold')
ax2.set_title('15時台：分単位の投稿数分布', fontsize=15, fontweight='bold', pad=15)
ax2.set_xlim(-1, 60)
ax2.set_xticks(range(0, 60, 10))
ax2.set_xticklabels([f'{m}分' for m in range(0, 60, 10)])
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# ===== グラフ3: 10分単位の中央値再生回数 =====
ax3 = axes[1, 0]

medians = [minute_group_stats.loc[m, 'median'] for m in minute_groups]

bars3 = ax3.bar(minute_groups, medians, width=8, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

# 最大値を強調
if len(medians) > 0:
    max_median_idx = medians.index(max(medians))
    bars3[max_median_idx].set_color('coral')
    bars3[max_median_idx].set_edgecolor('darkred')
    bars3[max_median_idx].set_linewidth(3)

ax3.set_xlabel('投稿時刻（分）', fontsize=13, fontweight='bold')
ax3.set_ylabel('中央値再生回数', fontsize=13, fontweight='bold')
ax3.set_title('15時台：10分単位の中央値再生回数', fontsize=15, fontweight='bold', pad=15)
ax3.set_xticks(minute_groups)
ax3.set_xticklabels([f'{m}分台' for m in minute_groups], rotation=45, ha='right')
ax3.grid(axis='y', alpha=0.3, linestyle='--')

for i, (m, median, count) in enumerate(zip(minute_groups, medians, counts)):
    if median > 0:
        ax3.text(m, median, f'{int(median):,}回',
                ha='center', va='bottom', fontsize=9, fontweight='bold')

# ===== グラフ4: 特定の分（00, 15, 30, 45）vs その他 =====
ax4 = axes[1, 1]

# キリの良い時間（00, 15, 30, 45分）vs その他
round_minutes = [0, 15, 30, 45]
df_15h['is_round_minute'] = df_15h['minute_jst'].isin(round_minutes)

round_stats = df_15h.groupby('is_round_minute')['view_count'].agg(['mean', 'median', 'count'])

categories = ['その他の分', 'キリの良い分\n(00,15,30,45)']
mean_values = [round_stats.loc[False, 'mean'], round_stats.loc[True, 'mean']]
count_values = [round_stats.loc[False, 'count'], round_stats.loc[True, 'count']]

bars4 = ax4.bar(categories, mean_values, color=['skyblue', 'coral'], edgecolor='black', linewidth=2, alpha=0.85)

ax4.set_ylabel('平均再生回数', fontsize=13, fontweight='bold')
ax4.set_title('15時台：キリの良い分 vs その他', fontsize=15, fontweight='bold', pad=15)
ax4.grid(axis='y', alpha=0.3, linestyle='--')

for i, (cat, mean, count) in enumerate(zip(categories, mean_values, count_values)):
    ax4.text(i, mean, f'{int(mean):,}回\n(n={int(count)})',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.suptitle('【超深掘り分析】15時台の中で何分に投稿するのが最適？',
            fontsize=17, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/15h_minute_breakdown.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")

# 統計サマリー
print("\n" + "="*80)
print("【15時台の分単位分析サマリー】")
print("="*80)

if len(minute_group_stats) > 0:
    max_group = minute_groups[max_idx]
    max_mean = means[max_idx]
    print(f"\n■ 最も平均再生回数が高い10分単位: 15:{max_group:02d}分台 ({int(max_mean):,}回)")

if len(minute_stats) > 0:
    best_minute = minute_stats['mean'].idxmax()
    best_mean = minute_stats.loc[best_minute, 'mean']
    best_count = minute_stats.loc[best_minute, 'count']
    print(f"■ 最も平均再生回数が高い分: 15:{int(best_minute):02d}分 ({int(best_mean):,}回、n={int(best_count)})")

print(f"\n■ キリの良い分（00, 15, 30, 45分）vs その他:")
if True in round_stats.index and False in round_stats.index:
    round_mean = round_stats.loc[True, 'mean']
    other_mean = round_stats.loc[False, 'mean']
    round_count = round_stats.loc[True, 'count']
    other_count = round_stats.loc[False, 'count']
    
    print(f"   キリの良い分: 平均{round_mean:,.0f}回 (n={int(round_count)})")
    print(f"   その他の分: 平均{other_mean:,.0f}回 (n={int(other_count)})")
    
    if round_mean > other_mean:
        diff = (round_mean / other_mean - 1) * 100
        print(f"   → キリの良い分の方が{diff:.1f}%高い")
    else:
        diff = (other_mean / round_mean - 1) * 100
        print(f"   → その他の分の方が{diff:.1f}%高い")

# トップ5の分を表示
print(f"\n■ トップ5の投稿分（2件以上）:")
if len(minute_stats) > 0:
    top5 = minute_stats.nlargest(5, 'mean')
    for i, (minute, row) in enumerate(top5.iterrows(), 1):
        print(f"   {i}. 15:{int(minute):02d}分 - 平均{int(row['mean']):,}回 (n={int(row['count'])})")

# 投稿が多い分トップ5
print(f"\n■ 投稿数が多い分トップ5:")
df_minute_counts = df_15h['minute_jst'].value_counts().head(5)
for i, (minute, count) in enumerate(df_minute_counts.items(), 1):
    if minute in minute_stats.index:
        mean_val = minute_stats.loc[minute, 'mean']
        print(f"   {i}. 15:{int(minute):02d}分 - {int(count)}件 (平均{int(mean_val):,}回)")
    else:
        print(f"   {i}. 15:{int(minute):02d}分 - {int(count)}件")

print("\n" + "="*80)
print("完了！")
print("="*80)

# CSVとして保存
minute_stats_export = minute_stats.copy()
minute_stats_export.index.name = 'minute'
minute_stats_export.to_csv('results/15h_minute_stats.csv')
print(f"詳細データを保存しました: results/15h_minute_stats.csv")

