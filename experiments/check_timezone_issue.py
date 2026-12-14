"""
タイムゾーンの問題を検証
analyzed_data.csvから国別の分布と投稿時刻を分析
"""

import pandas as pd
import json
from datetime import datetime
from collections import Counter

print("="*80)
print("【タイムゾーン問題の検証】")
print("="*80)

# analyzed_data.csv を読み込み
df = pd.read_csv('results/analyzed_data.csv')
print(f"\n総動画数: {len(df):,}件")

# 国別の分布
print("\n【国別の分布】")
region_counts = df['region_code'].value_counts()
print(region_counts.head(10).to_string())

# publish_hourの分布を確認
print("\n【投稿時刻の分布（UTC）】")
hour_counts = df['publish_hour'].value_counts().sort_index()
for hour in range(24):
    count = hour_counts.get(hour, 0)
    pct = (count / len(df)) * 100
    bar = '█' * int(pct * 2)
    mark = ' ⭐' if hour == 10 else ''
    print(f"  {hour:2d}時: {count:4d}件 ({pct:5.2f}%) {bar}{mark}")

# 10時台が多い理由を検証
print("\n【10時台（UTC）の詳細分析】")
hour_10 = df[df['publish_hour'] == 10]
print(f"  10時台の総動画数: {len(hour_10)}件")

print("\n  10時台の国別内訳:")
hour_10_regions = hour_10['region_code'].value_counts().head(10)
for region, count in hour_10_regions.items():
    pct = (count / len(hour_10)) * 100
    print(f"    {region}: {count}件 ({pct:.1f}%)")

# raw_dataから実際のpublishedAtを確認
print("\n【publishedAtのタイムゾーン確認】")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

# 最初の5件のpublishedAtを表示
print("\n  サンプル（最初の5件）:")
for i, video in enumerate(raw_data[:5]):
    published_at = video['snippet'].get('publishedAt', '')
    dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
    print(f"    {i+1}. {published_at}")
    print(f"       → UTC {dt.hour}時")
    print(f"       → JST {(dt.hour + 9) % 24}時（日本時間）")

# 重要な発見
print("\n" + "="*80)
print("【重要な発見】")
print("="*80)
print("""
1. YouTubeのpublishedAtはUTC（協定世界時）
2. 元のプログラムはUTCをそのまま使用
3. 30カ国のデータが混在
4. 各国のローカル時間に変換していない

【影響】:
- 「10時に投稿が多い」は UTC 10時
- 日本の投稿なら JST 19時（夜）
- アメリカ東部なら EST 5時（朝）
- ヨーロッパなら CET 11時（昼）

【結論】:
グラフの「10時台」は各国の現地時間ではなく、
UTC 10時を示している可能性が高い。

「1万未満のチャンネルが10時に投稿が多い」という結論は、
タイムゾーンの問題で誤解を招く可能性がある。
""")

# subscriber_time_analysis.csvも確認
print("\n【subscriber_time_analysis.csvの確認】")
sub_df = pd.read_csv('results/subscriber_time_analysis.csv')
one_man = sub_df[sub_df['subscriber_tier'] == '1万未満']
if len(one_man) > 0:
    morning_count = one_man['朝(6-12時)_count'].values[0]
    morning_pct = one_man['朝(6-12時)_percent'].values[0]
    print(f"  1万未満: 朝(6-12時) {morning_count}件 ({morning_pct:.1f}%)")
    print(f"  ※この「朝」はUTC 6-12時")
    print(f"  ※日本時間では JST 15-21時（昼〜夜）")

print("\n" + "="*80)
print("【推奨事項】")
print("="*80)
print("""
1. タイムゾーンを修正する（推奨）:
   - 各動画のregion_codeに応じてローカル時間に変換
   - または、日本のデータのみで再分析

2. レポートを修正する（暫定対応）:
   - 「UTC時刻での分析」と明記
   - 「投稿時刻の最適化」の結論を保留
   - グラフのX軸ラベルを「UTC」に変更

3. 分析を再実行する:
   - 国別に分けて分析
   - 主要国（日本、米国、英国など）ごとに最適時刻を特定
""")

print("="*80)

