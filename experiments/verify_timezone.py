"""
タイムゾーン変換が正しいか検証
"""
from datetime import datetime, timedelta
import json

print("="*80)
print("タイムゾーン変換の検証")
print("="*80)

# テストケース1: 通常の時刻
utc_str = '2025-11-24T09:00:03Z'
utc_time = datetime.strptime(utc_str.replace('Z', ''), '%Y-%m-%dT%H:%M:%S')
hour_jst_simple = (utc_time.hour + 9) % 24
minute_jst = utc_time.minute
jst_time_correct = utc_time + timedelta(hours=9)

print(f"\nテスト1: 通常の時刻")
print(f"UTC: {utc_time.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"JST (現在の方法): {hour_jst_simple:02d}:{minute_jst:02d}")
print(f"JST (正確な方法): {jst_time_correct.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"一致: {hour_jst_simple == jst_time_correct.hour and minute_jst == jst_time_correct.minute}")

# テストケース2: 日をまたぐケース
utc_str2 = '2025-11-24T23:55:30Z'
utc_time2 = datetime.strptime(utc_str2.replace('Z', ''), '%Y-%m-%dT%H:%M:%S')
hour_jst_simple2 = (utc_time2.hour + 9) % 24
minute_jst2 = utc_time2.minute
jst_time_correct2 = utc_time2 + timedelta(hours=9)

print(f"\nテスト2: 日をまたぐケース")
print(f"UTC: {utc_time2.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"JST (現在の方法): {hour_jst_simple2:02d}:{minute_jst2:02d}")
print(f"JST (正確な方法): {jst_time_correct2.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"時刻は一致: {hour_jst_simple2 == jst_time_correct2.hour and minute_jst2 == jst_time_correct2.minute}")
print(f"注意: 日付は異なる（{utc_time2.day} -> {jst_time_correct2.day}）が、分析では時刻のみ使用")

# テストケース3: 実際のデータで確認
print(f"\nテスト3: 実際のデータ")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 最初の5件を確認
for i in range(5):
    utc_str = data[i]['snippet']['publishedAt']
    utc_time = datetime.strptime(utc_str.replace('Z', ''), '%Y-%m-%dT%H:%M:%S')
    hour_jst_simple = (utc_time.hour + 9) % 24
    minute_jst = utc_time.minute
    jst_time_correct = utc_time + timedelta(hours=9)
    
    print(f"  {i+1}. UTC: {utc_time.strftime('%H:%M')} -> JST: {hour_jst_simple:02d}:{minute_jst:02d} (正確: {jst_time_correct.strftime('%H:%M')})")

print("\n" + "="*80)
print("結論:")
print("="*80)
print("✓ 時刻の変換は正しく機能しています")
print("✓ (hour + 9) % 24 の方法で時刻は正確に変換されています")
print("✓ 日付をまたぐ場合も、時刻（hour, minute）は正しく計算されています")
print("✓ 分析では時刻のみを使用するため、日付の違いは問題ありません")
print("="*80)

