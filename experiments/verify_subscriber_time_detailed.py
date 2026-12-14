"""
登録者数別の投稿時間分析 - 詳細検証版
既存のCSVファイルを読み込んで、1万未満の10時台投稿を検証
"""

import json
import pandas as pd
from datetime import datetime

print("=" * 80)
print("【検証】subscriber_time_analysis.png の分析結果")
print("=" * 80)

# 1. 元のプログラムと同じロジックで処理
print("\n■ ステップ1: データ読み込み")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
print(f"   総動画数: {len(data):,}件")

# 2. 動画情報を抽出
videos = []
for video in data:
    try:
        published_at = video['snippet'].get('publishedAt', '')
        dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        
        video_info = {
            'video_id': video['id'],
            'channel_id': video['snippet']['channelId'],
            'hour': dt.hour,
            'view_count': int(video['statistics'].get('viewCount', 0))
        }
        videos.append(video_info)
    except (KeyError, ValueError):
        continue

df = pd.DataFrame(videos)
print(f"   処理済み動画数: {len(df):,}件")

# 3. analyzed_data.csvから登録者数情報を取得
# （元のプログラムではAPIで取得していたが、ここでは既存データを利用）
print("\n■ ステップ2: 登録者数情報を取得")

# analyzed_data.csvが6000件の完全なデータを持っているか確認
analyzed_df = pd.read_csv('results/analyzed_data.csv')
print(f"   analyzed_data.csv: {len(analyzed_df):,}件")

# video_idでマージできるか確認
print(f"   raw_dataとの重複確認...")
common_ids = set(df['video_id']) & set(analyzed_df['video_id'])
print(f"   共通のvideo_id: {len(common_ids):,}件")

# 元のプログラムではチャンネルIDから登録者数を取得していた
# analyzed_dataにはその情報がないため、元のプログラムが使用した
# チャンネル情報を再取得する必要がある

# ここでは、hourly_posts_filtered.csvが存在するか確認
try:
    hourly_df = pd.read_csv('results/hourly_posts_filtered.csv')
    print(f"\n   hourly_posts_filtered.csv が見つかりました: {len(hourly_df):,}件")
    print(f"   カラム: {list(hourly_df.columns)}")
    if 'subscriber_tier' in hourly_df.columns:
        print("\n   ✓ 登録者数別の時間データが利用可能")
        
        # 1万未満の時刻別集計
        one_man = hourly_df[hourly_df['subscriber_tier'] == '1万未満']
        print(f"\n■ ステップ3: 1万未満チャンネルの詳細分析")
        print(f"   総動画数: {len(one_man):,}件")
        
        if 'hour' in hourly_df.columns:
            hour_counts = one_man['hour'].value_counts().sort_index()
            
            print(f"\n   【時刻別投稿数】")
            for hour in range(24):
                count = hour_counts.get(hour, 0)
                percentage = (count / len(one_man)) * 100 if len(one_man) > 0 else 0
                bar = '█' * int(percentage)
                mark = ' ⭐' if count == hour_counts.max() else ''
                print(f"   {hour:2d}時: {count:3d}件 ({percentage:5.2f}%) {bar}{mark}")
            
            # 統計情報
            print(f"\n   【統計】")
            print(f"   最多時刻: {hour_counts.idxmax()}時 ({hour_counts.max()}件)")
            print(f"   最少時刻: {hour_counts.idxmin()}時 ({hour_counts.min()}件)")
            print(f"   平均: {hour_counts.mean():.1f}件/時")
            print(f"   標準偏差: {hour_counts.std():.1f}件")
            
            # 10時台の特異性を検証
            hour_10_count = hour_counts.get(10, 0)
            mean_count = hour_counts.mean()
            std_count = hour_counts.std()
            z_score = (hour_10_count - mean_count) / std_count if std_count > 0 else 0
            
            print(f"\n   【10時台の分析】")
            print(f"   10時台投稿数: {hour_10_count}件")
            print(f"   全体平均から: {hour_10_count - mean_count:+.1f}件")
            print(f"   Zスコア: {z_score:.2f}")
            if abs(z_score) > 2:
                print(f"   ⚠️  統計的に有意な異常値（|Z| > 2）")
            elif abs(z_score) > 1:
                print(f"   ℹ️  やや多いが許容範囲内（1 < |Z| < 2）")
            else:
                print(f"   ✓ 正常範囲内（|Z| < 1）")
except FileNotFoundError:
    print(f"\n   hourly_posts_filtered.csv が見つかりません")
    print(f"   元のプログラムを実行する必要があります")

# 4. subscriber_time_analysis.csvの確認
print(f"\n■ ステップ4: subscriber_time_analysis.csv の確認")
sub_df = pd.read_csv('results/subscriber_time_analysis.csv')
print(sub_df.to_string())

print("\n" + "=" * 80)
print("検証完了")
print("=" * 80)

# 5. 結論
print(f"\n■ 【結論】")
print(f"   グラフの10時台のオレンジは「1万未満の層で最も多い時刻」を示します。")
print(f"   これが本当に異常かを判定するには:")
print(f"   1) 他の時刻と比較して極端に多いか（Zスコア）")
print(f"   2) 特定のチャンネルが大量投稿していないか")
print(f"   3) データ収集の偏りがないか")
print(f"   を確認する必要があります。")

