"""
各国ごとの時間帯別投稿数を比較するグラフを作成
0-6時、6-12時、12-18時、18-24時の4つの時間帯で国ごとに比較
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")
df = pd.read_csv('results/analyzed_data.csv')
print(f"総動画数: {len(df):,}件")

# 各国の投稿数を確認
country_counts = df['region_name'].value_counts()
print(f"\n各国の動画数:")
print(country_counts.head(15))

# 投稿数が多い上位15カ国を選択
top_countries = country_counts.head(15).index.tolist()

# 各国・時間帯別の投稿数を集計
time_periods = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']
country_time_data = []

for country in top_countries:
    country_df = df[df['region_name'] == country]
    row_data = {'country': country}

    for period in time_periods:
        count = len(country_df[country_df['time_period'] == period])
        row_data[period] = count

    country_time_data.append(row_data)

# DataFrameに変換
result_df = pd.DataFrame(country_time_data)
result_df = result_df.sort_values('昼(12-18時)', ascending=False)

print("\n各国の時間帯別投稿数:")
print(result_df)

# グラフを作成
fig, ax = plt.subplots(figsize=(16, 10))

countries = result_df['country'].tolist()
x = np.arange(len(countries))
width = 0.2

colors = ['#2D3561', '#FFD93D', '#FF9B3D', '#6C5CE7']

# 各時間帯の棒グラフを作成
for i, period in enumerate(time_periods):
    values = result_df[period].tolist()
    bars = ax.bar(x + (i - 1.5) * width, values, width,
                   label=period, color=colors[i],
                   edgecolor='black', linewidth=0.8, alpha=0.85)

    # 各棒の上に数値を表示
    for j, (bar, val) in enumerate(zip(bars, values)):
        if val > 0:  # 0より大きい値のみ表示
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(val)}',
                   ha='center', va='bottom', fontsize=7, fontweight='bold')

ax.set_xlabel('国名', fontsize=13, fontweight='bold')
ax.set_ylabel('投稿数（件）', fontsize=13, fontweight='bold')
ax.set_title('各国ごとの時間帯別投稿数の比較（投稿者現地時刻基準）\nTop 15カ国',
             fontsize=15, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(countries, rotation=45, ha='right', fontsize=11)
ax.legend(loc='upper right', fontsize=11, framealpha=0.9)
ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()

# 保存
output_path = 'results/country_time_period_comparison.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 統計情報をCSVで保存
result_df.to_csv('results/country_time_period_stats.csv', index=False, encoding='utf-8-sig')
print(f"統計データを保存しました: results/country_time_period_stats.csv")

# サマリー情報を表示
print("\n" + "="*80)
print("【各国の時間帯別投稿傾向サマリー】")
print("="*80)

for country in countries:
    country_data = result_df[result_df['country'] == country].iloc[0]
    total = sum([country_data[period] for period in time_periods])
    max_period = max(time_periods, key=lambda p: country_data[p])
    max_count = country_data[max_period]
    max_percentage = (max_count / total * 100) if total > 0 else 0

    print(f"\n{country}:")
    print(f"  総投稿数: {int(total)}件")
    print(f"  最多時間帯: {max_period} ({int(max_count)}件, {max_percentage:.1f}%)")
    for period in time_periods:
        count = country_data[period]
        percentage = (count / total * 100) if total > 0 else 0
        print(f"    {period}: {int(count)}件 ({percentage:.1f}%)")

print(f"\n{'='*80}")
print("完了！")
print(f"{'='*80}")
