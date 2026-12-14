"""
各国ごとの時間帯別平均再生回数を比較するグラフを作成
どの時間帯が最も再生されているかを国別に可視化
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

# 各国・時間帯別の平均再生回数を集計
time_periods = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']
country_view_data = []

for country in top_countries:
    country_df = df[df['region_name'] == country]
    row_data = {'country': country}

    for period in time_periods:
        period_df = country_df[country_df['time_period'] == period]
        if len(period_df) > 0:
            avg_views = period_df['view_count'].mean()
            row_data[period] = avg_views
        else:
            row_data[period] = 0

    country_view_data.append(row_data)

# DataFrameに変換
result_df = pd.DataFrame(country_view_data)

# 昼(12-18時)の平均再生回数で降順ソート
result_df = result_df.sort_values('昼(12-18時)', ascending=False)

print("\n各国の時間帯別平均再生回数:")
print(result_df)

# グラフを作成
fig, ax = plt.subplots(figsize=(18, 10))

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

    # 各棒の上に数値を表示（万回単位）
    for j, (bar, val) in enumerate(zip(bars, values)):
        if val > 0:
            height = bar.get_height()
            # 1万回以上の場合のみ表示
            if val >= 10000:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(val/10000)}万',
                       ha='center', va='bottom', fontsize=7, fontweight='bold')

ax.set_xlabel('国名', fontsize=13, fontweight='bold')
ax.set_ylabel('平均再生回数（回）', fontsize=13, fontweight='bold')
ax.set_title('各国ごとの時間帯別平均再生回数の比較（投稿者現地時刻基準）\nTop 15カ国',
             fontsize=15, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(countries, rotation=45, ha='right', fontsize=11)
ax.legend(loc='upper right', fontsize=11, framealpha=0.9)
ax.grid(axis='y', alpha=0.3, linestyle='--')

# Y軸を読みやすくフォーマット
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y/10000)}万' if y >= 10000 else f'{int(y)}'))

plt.tight_layout()

# 保存
output_path = 'results/country_view_by_time_comparison.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nグラフを保存しました: {output_path}")
plt.close()

# 統計情報をCSVで保存
result_df.to_csv('results/country_view_by_time_stats.csv', index=False, encoding='utf-8-sig')
print(f"統計データを保存しました: results/country_view_by_time_stats.csv")

# サマリー情報を表示
print("\n" + "="*80)
print("【各国の時間帯別平均再生回数サマリー】")
print("="*80)

for country in countries:
    country_data = result_df[result_df['country'] == country].iloc[0]

    # 各時間帯の平均再生回数を取得
    period_views = {period: country_data[period] for period in time_periods}

    # 最大の時間帯を特定
    max_period = max(period_views, key=period_views.get)
    max_views = period_views[max_period]

    print(f"\n{country}:")
    print(f"  最多再生時間帯: {max_period} (平均{int(max_views):,}回)")
    for period in time_periods:
        views = country_data[period]
        print(f"    {period}: 平均{int(views):,}回")

# 昼(12-18時)が最多の国をカウント
noon_max_countries = []
for country in countries:
    country_data = result_df[result_df['country'] == country].iloc[0]
    period_views = {period: country_data[period] for period in time_periods}
    max_period = max(period_views, key=period_views.get)
    if max_period == '昼(12-18時)':
        noon_max_countries.append(country)

print(f"\n{'='*80}")
print(f"【重要な発見】")
print(f"{'='*80}")
print(f"昼(12-18時)が最も再生される国: {len(noon_max_countries)}カ国 / {len(countries)}カ国")
print(f"該当国: {', '.join(noon_max_countries)}")

print(f"\n{'='*80}")
print("完了！")
print(f"{'='*80}")
