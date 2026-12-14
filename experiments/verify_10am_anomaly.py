"""
1万未満のチャンネルで10時投稿が多い現象を検証する
"""

import json
import pandas as pd
from datetime import datetime

print("=" * 70)
print("【検証】1万未満チャンネルの10時投稿異常値")
print("=" * 70)

# データ読み込み
print("\n1. データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"   総動画数: {len(data):,}件")

# analyzed_data.csvも読み込んで確認
analyzed_df = pd.read_csv('results/analyzed_data.csv')
print(f"   analyzed_data.csv: {len(analyzed_df):,}件")

# raw_dataから投稿時刻を抽出
videos = []
for video in data:
    try:
        published_at = video['snippet'].get('publishedAt', '')
        dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        
        video_info = {
            'video_id': video['id'],
            'channel_id': video['snippet']['channelId'],
            'title': video['snippet'].get('title', ''),
            'hour': dt.hour,
            'published_at': published_at,
        }
        videos.append(video_info)
    except (KeyError, ValueError) as e:
        continue

df = pd.DataFrame(videos)
print(f"   投稿時刻を抽出した動画: {len(df):,}件")

# subscriber_time_analysis.csvから登録者数情報を読み込む
sub_analysis = pd.read_csv('results/subscriber_time_analysis.csv')
print(f"\n2. subscriber_time_analysis.csvを確認:")
print(sub_analysis.to_string())

# 元のプログラムと同じロジックでチャンネル登録者数を取得
# （ただし今回は既存のanalyzed_dataを使う）
print(f"\n3. 生データで10時台の投稿を詳細分析...")

# 10時台の投稿を抽出
hour_10_videos = df[df['hour'] == 10].copy()
print(f"\n   10時台投稿の総数: {len(hour_10_videos)}件")

# チャンネルごとの投稿数をカウント
channel_counts = hour_10_videos['channel_id'].value_counts()
print(f"\n   10時台に投稿したユニークチャンネル数: {len(channel_counts)}件")
print(f"\n   【上位10チャンネル（10時台投稿が多い順）】")
for i, (channel_id, count) in enumerate(channel_counts.head(10).items(), 1):
    # タイトル例を取得
    sample_title = hour_10_videos[hour_10_videos['channel_id'] == channel_id]['title'].iloc[0]
    print(f"   {i}. {count}件投稿 - チャンネルID: {channel_id[:20]}...")
    print(f"      サンプルタイトル: {sample_title[:50]}...")

# 時刻別の投稿数分布を確認
print(f"\n4. 全体の時刻別投稿数分布:")
hour_counts = df['hour'].value_counts().sort_index()
for hour in range(24):
    count = hour_counts.get(hour, 0)
    bar = '█' * (count // 50)
    print(f"   {hour:2d}時: {count:4d}件 {bar}")

# 10時台が突出しているかチェック
mean_count = hour_counts.mean()
std_count = hour_counts.std()
hour_10_count = hour_counts.get(10, 0)
z_score = (hour_10_count - mean_count) / std_count

print(f"\n5. 統計的分析:")
print(f"   平均投稿数/時: {mean_count:.1f}件")
print(f"   標準偏差: {std_count:.1f}件")
print(f"   10時台の投稿数: {hour_10_count}件")
print(f"   Zスコア: {z_score:.2f} {'⚠️ 異常値!' if abs(z_score) > 2 else '✓ 正常範囲'}")

# analyzed_data.csvを使って登録者数1万未満のフィルタリング
# （注意: この検証プログラムでは登録者数情報がないため、
# 既存のプログラムの結果を信頼する）
print(f"\n6. subscriber_time_analysis.csvによる1万未満の分析:")
one_man_row = sub_analysis[sub_analysis['subscriber_tier'] == '1万未満']
if len(one_man_row) > 0:
    total = one_man_row['total_videos'].values[0]
    # 時刻別の内訳は元のプログラムで計算されていない
    print(f"   1万未満チャンネルの総動画数: {total}件")
    print(f"   昼(12-18時)の割合: {one_man_row['昼(12-18時)_percent'].values[0]:.1f}%")
    print(f"   朝(6-12時)の割合: {one_man_row['朝(6-12時)_percent'].values[0]:.1f}%")
    print(f"   ※10時台は「朝(6-12時)」に含まれる")

print(f"\n7. 結論:")
print(f"   グラフで10時台がオレンジになっているのは、")
print(f"   「1万未満の登録者数層の中で、10時台が最も投稿数が多い」")
print(f"   という意味です。")
print(f"\n   これが本当に異常なのかを確認するには、")
print(f"   元のプログラムを実行して登録者数別の詳細データを")
print(f"   取得する必要があります。")

print("\n" + "=" * 70)
print("検証完了")
print("=" * 70)

