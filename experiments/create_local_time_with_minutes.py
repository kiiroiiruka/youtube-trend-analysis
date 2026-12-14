"""
現地時刻基準のデータに分情報を追加
subscriber_time_videos.csvに分情報を追加する
"""

import pandas as pd
import json
from datetime import datetime, timedelta
import pytz

print("データを読み込んでいます...")

# raw_data.jsonから読み込む
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 国別のタイムゾーン設定
country_timezones = {
    'JP': 'Asia/Tokyo', 'US': 'America/New_York', 'GB': 'Europe/London',
    'IN': 'Asia/Kolkata', 'BR': 'America/Sao_Paulo', 'DE': 'Europe/Berlin',
    'FR': 'Europe/Paris', 'KR': 'Asia/Seoul', 'CA': 'America/Toronto',
    'MX': 'America/Mexico_City', 'ES': 'Europe/Madrid', 'IT': 'Europe/Rome',
    'AU': 'Australia/Sydney', 'RU': 'Europe/Moscow', 'NL': 'Europe/Amsterdam',
    'TR': 'Europe/Istanbul', 'SA': 'Asia/Riyadh', 'CH': 'Europe/Zurich',
    'PL': 'Europe/Warsaw', 'BE': 'Europe/Brussels', 'SE': 'Europe/Stockholm',
    'AR': 'America/Argentina/Buenos_Aires', 'NO': 'Europe/Oslo',
    'AT': 'Europe/Vienna', 'DK': 'Europe/Copenhagen', 'FI': 'Europe/Helsinki',
    'IE': 'Europe/Dublin', 'PT': 'Europe/Lisbon', 'CL': 'America/Santiago',
    'CO': 'America/Bogota'
}

# データフレーム化
records = []
for item in data:
    country_code = item.get('country', 'US')
    tz_name = country_timezones.get(country_code, 'UTC')
    timezone = pytz.timezone(tz_name)

    # UTC時刻をパース
    published_at_str = item['snippet']['publishedAt']
    published_at_utc = datetime.strptime(published_at_str.replace('Z', '+00:00').split('+')[0], '%Y-%m-%dT%H:%M:%S')
    published_at_utc = pytz.utc.localize(published_at_utc)

    # 現地時刻に変換
    published_at_local = published_at_utc.astimezone(timezone)
    hour_local = published_at_local.hour
    minute_local = published_at_local.minute

    channel_stats = item.get('channelStatistics', {})

    records.append({
        'video_id': item['id'],
        'channel_id': item['snippet']['channelId'],
        'published_at': published_at_str,
        'country': country_code,
        'hour': hour_local,
        'minute': minute_local,
        'view_count': int(item['statistics'].get('viewCount', 0)),
        'subscriber_count': int(channel_stats.get('subscriberCount', 0)) if channel_stats else 0,
    })

df = pd.DataFrame(records)

# subscriber_tierを追加
def get_subscriber_tier(count):
    if count < 10000:
        return '1万未満'
    elif count < 100000:
        return '1-10万'
    elif count < 1000000:
        return '10-100万'
    elif count < 10000000:
        return '100万-1000万'
    else:
        return '1000万以上'

df['subscriber_tier'] = df['subscriber_count'].apply(get_subscriber_tier)

print(f"総動画数: {len(df):,}件")
print("現地時刻基準のデータに分情報を追加しました")

# 保存
output_path = 'results/subscriber_time_videos_with_minutes.csv'
df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"\n保存しました: {output_path}")

# サンプル表示
print("\nサンプルデータ:")
print(df[['video_id', 'country', 'hour', 'minute', 'view_count', 'subscriber_count']].head(10))
