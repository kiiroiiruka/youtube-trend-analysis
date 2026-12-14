"""
YouTube投稿の「分」単位競合度分析
各分の投稿数と平均再生回数の関係を散布図で可視化
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import numpy as np

plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データ読み込み...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("分単位で集計...")
videos = []
for video in data:
    try:
        published_at = video['snippet'].get('publishedAt', '')
        dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        minute = dt.minute
        view_count = int(video['statistics'].get('viewCount', 0))
        videos.append({'minute': minute, 'view_count': view_count})
    except Exception:
        continue

df = pd.DataFrame(videos)
minute_stats = df.groupby('minute').agg(post_count=('minute', 'count'), avg_views=('view_count', 'mean')).reset_index()

print("散布図描画...")
plt.figure(figsize=(10,6))
plt.scatter(minute_stats['post_count'], minute_stats['avg_views'], color='#3498db', alpha=0.7)
plt.xlabel('投稿数（分ごと）', fontsize=12)
plt.ylabel('平均再生回数', fontsize=12)
plt.title('分ごとの投稿数と平均再生回数の関係', fontsize=14, fontweight='bold')
plt.grid(True, linestyle='--', alpha=0.3)

# 相関係数
corr = np.corrcoef(minute_stats['post_count'], minute_stats['avg_views'])[0,1]
plt.text(0.98, 0.02, f'相関係数: {corr:.2f}', transform=plt.gca().transAxes,
         fontsize=12, color='darkred', ha='right', va='bottom', bbox=dict(facecolor='white', alpha=0.7))

plt.tight_layout()
plt.savefig('results/minute_competition_scatter.png', dpi=300)
print(f"分単位競合度散布図を保存しました: results/minute_competition_scatter.png")

print(f"相関係数: {corr:.2f}")
if corr < -0.2:
    print("→ 負の相関あり。投稿数が少ない分ほど平均再生回数が高い傾向")
else:
    print("→ 明確な負の相関は見られません")
