"""
hypothesis3のグラフの数値が正しいか検証
"""

import pandas as pd

print("="*80)
print("hypothesis3グラフの数値検証")
print("="*80)

# データ読み込み
df = pd.read_csv('results/analyzed_data.csv')
print(f"\n総動画数: {len(df):,}件")

# 時間帯別の統計を計算
print("\n【時間帯別の詳細統計】")
print("="*80)

order = ['深夜(0-6時)', '朝(6-12時)', '昼(12-18時)', '夜(18-24時)']
time_stats = df.groupby('time_period').agg({
    'view_count': ['count', 'mean', 'median', 'sum']
})

for period in order:
    if period in time_stats.index:
        count = int(time_stats.loc[period, ('view_count', 'count')])
        mean = int(time_stats.loc[period, ('view_count', 'mean')])
        median = int(time_stats.loc[period, ('view_count', 'median')])
        total = int(time_stats.loc[period, ('view_count', 'sum')])
        percentage = (count / len(df)) * 100
        
        print(f"\n{period}:")
        print(f"  動画数: {count:,}件 ({percentage:.1f}%)")
        print(f"  平均再生回数: {mean:,}回")
        print(f"  中央値: {median:,}回")
        print(f"  合計再生回数: {total:,}回")

# 24時間別の統計
print(f"\n{'='*80}")
print("【24時間別の統計】")
print(f"{'='*80}")

hour_stats = df.groupby('publish_hour').agg({
    'view_count': ['count', 'mean']
})

# ピーク時刻
peak_hour = hour_stats[('view_count', 'count')].idxmax()
peak_count = int(hour_stats.loc[peak_hour, ('view_count', 'count')])
peak_mean = int(hour_stats.loc[peak_hour, ('view_count', 'mean')])

print(f"\nピーク時刻: {peak_hour}時台")
print(f"  投稿数: {peak_count}件 ({peak_count/len(df)*100:.1f}%)")
print(f"  平均再生回数: {peak_mean:,}回")

# Top 5時刻
print(f"\n投稿数が多い時刻 Top 5:")
top5 = hour_stats[('view_count', 'count')].nlargest(5)
for i, (hour, count) in enumerate(top5.items(), 1):
    count = int(count)
    mean = int(hour_stats.loc[hour, ('view_count', 'mean')])
    pct = (count / len(df)) * 100
    print(f"  {i}. {hour}時台: {count}件 ({pct:.1f}%) - 平均{mean:,}回")

# グラフの値と比較
print(f"\n{'='*80}")
print("【グラフ表示値との照合】")
print(f"{'='*80}")

print("\n✓ グラフに表示されている値:")
print("  深夜(0-6時): 705,574回 (n=2,067)")
print("  朝(6-12時): 466,151回 (n=953)")
print("  昼(12-18時): 1,843,220回 (n=848)")
print("  夜(18-24時): 741,021回 (n=2,132)")

print("\n✓ 実際の計算値:")
for period in order:
    if period in time_stats.index:
        count = int(time_stats.loc[period, ('view_count', 'count')])
        mean = int(time_stats.loc[period, ('view_count', 'mean')])
        print(f"  {period}: {mean:,}回 (n={count:,})")

print(f"\n{'='*80}")

# 一致確認
print("\n【検証結果】")
expected = {
    '深夜(0-6時)': (705574, 2067),
    '朝(6-12時)': (466151, 953),
    '昼(12-18時)': (1843220, 848),
    '夜(18-24時)': (741021, 2132)
}

all_match = True
for period, (exp_mean, exp_count) in expected.items():
    if period in time_stats.index:
        actual_count = int(time_stats.loc[period, ('view_count', 'count')])
        actual_mean = int(time_stats.loc[period, ('view_count', 'mean')])
        
        count_match = actual_count == exp_count
        mean_match = abs(actual_mean - exp_mean) < 10  # 許容誤差±10
        
        if count_match and mean_match:
            print(f"✅ {period}: 一致")
        else:
            print(f"❌ {period}: 不一致")
            print(f"   期待値: {exp_mean:,}回 (n={exp_count})")
            print(f"   実際値: {actual_mean:,}回 (n={actual_count})")
            all_match = False

if all_match:
    print("\n🎉 すべての数値が正しく表示されています！")
else:
    print("\n⚠️ 一部の数値に誤差があります")

print("="*80)

