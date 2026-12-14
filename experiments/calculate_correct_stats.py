"""
正しい統計値を計算
analyzed_data.csv（JST）から全ての統計を再計算
"""

import pandas as pd
import numpy as np

print("="*80)
print("正しい統計値の計算（JST基準）")
print("="*80)

# データ読み込み
df = pd.read_csv('results/analyzed_data.csv')
print(f"\n総動画数: {len(df):,}件")

# 全体の時間帯別統計
print("\n【全体の時間帯別統計】")
time_periods = df.groupby('time_period').agg({
    'view_count': ['count', 'mean', 'median']
}).round(0)

order = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']
for period in order:
    if period in time_periods.index:
        count = int(time_periods.loc[period, ('view_count', 'count')])
        mean_views = int(time_periods.loc[period, ('view_count', 'mean')])
        percentage = (count / len(df)) * 100
        print(f"\n{period}:")
        print(f"  動画数: {count:,}件 ({percentage:.1f}%)")
        print(f"  平均再生回数: {mean_views:,}回")

# 24時間別の統計
print(f"\n{'='*80}")
print("【24時間別の統計（JST）】")
print(f"{'='*80}")

hour_stats = df.groupby('publish_hour').size().sort_index()
peak_hour = hour_stats.idxmax()
peak_count = hour_stats.max()

print(f"\nピーク時刻: {peak_hour}時台")
print(f"ピーク時の投稿数: {peak_count}件 ({peak_count/len(df)*100:.1f}%)")

print("\n投稿数が多い時刻 Top 5:")
top5 = hour_stats.nlargest(5)
for i, (hour, count) in enumerate(top5.items(), 1):
    pct = (count / len(df)) * 100
    print(f"  {i}. {hour}時台: {count}件 ({pct:.1f}%)")

# チャンネル登録者数が分かる場合は追加分析
# （APIで取得したデータがあれば）
print(f"\n{'='*80}")
print("レポート用の重要な数値")
print(f"{'='*80}")

# 最多投稿時間帯
most_common_period = df['time_period'].value_counts().idxmax()
most_common_count = df['time_period'].value_counts().max()
most_common_pct = (most_common_count / len(df)) * 100

print(f"\n最多投稿時間帯: {most_common_period}")
print(f"  {most_common_count}件 ({most_common_pct:.1f}%)")

print("\n")
