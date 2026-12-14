# -*- coding: utf-8 -*-
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

# 日本語フォント設定
plt.rcParams['font.family'] = 'MS Gothic'
plt.rcParams['axes.unicode_minus'] = False

def parse_duration(duration_str):
    """ISO 8601形式の動画時間を秒数に変換"""
    duration_str = duration_str.replace('PT', '')
    seconds = 0

    if 'H' in duration_str:
        hours = int(duration_str.split('H')[0])
        seconds += hours * 3600
        duration_str = duration_str.split('H')[1]

    if 'M' in duration_str:
        minutes = int(duration_str.split('M')[0])
        seconds += minutes * 60
        duration_str = duration_str.split('M')[1]

    if 'S' in duration_str:
        seconds += int(duration_str.replace('S', ''))

    return seconds

# データの読み込み
print("データを読み込んでいます...")
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    videos = json.load(f)

# データの整形
data = []
for video in videos:
    try:
        view_count = int(video['statistics'].get('viewCount', 0))
        duration_seconds = parse_duration(video['contentDetails']['duration'])
        duration_minutes = duration_seconds / 60

        if view_count > 0 and duration_minutes > 0:  # 0除算を避ける
            data.append({
                'viewCount': view_count,
                'durationMinutes': duration_minutes
            })
    except Exception as e:
        continue

df = pd.DataFrame(data)

print(f"有効なデータ数: {len(df)}件")

# 相関係数を計算
correlation = df['durationMinutes'].corr(df['viewCount'])
print(f"相関係数 (Pearson): {correlation:.4f}")

# 対数変換したデータの相関係数
log_duration = np.log10(df['durationMinutes'])
log_views = np.log10(df['viewCount'])
log_correlation = np.corrcoef(log_duration, log_views)[0, 1]
print(f"対数変換後の相関係数: {log_correlation:.4f}")

# グラフの作成 (3つのグラフ)
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(20, 6))

# 左: 通常スケール
ax1.scatter(df['durationMinutes'], df['viewCount'], alpha=0.3, s=10, color='steelblue')
ax1.set_xlabel('動画の長さ (分)', fontsize=12)
ax1.set_ylabel('再生回数', fontsize=12)
ax1.set_title(f'動画の長さ vs 再生回数\n(通常スケール、相関係数: {correlation:.4f})',
             fontsize=14, fontweight='bold')
ax1.grid(alpha=0.3)

# 回帰線を追加
z = np.polyfit(df['durationMinutes'], df['viewCount'], 1)
p = np.poly1d(z)
x_line = np.linspace(df['durationMinutes'].min(), df['durationMinutes'].max(), 100)
ax1.plot(x_line, p(x_line), "r--", alpha=0.8, linewidth=2, label=f'回帰線')
ax1.legend(fontsize=10)

# 中央: Y軸のみ対数スケール
ax2.scatter(df['durationMinutes'], df['viewCount'], alpha=0.3, s=10, color='coral')
ax2.set_xlabel('動画の長さ (分)', fontsize=12)
ax2.set_ylabel('再生回数 (対数スケール)', fontsize=12)
ax2.set_yscale('log')
ax2.set_title(f'動画の長さ vs 再生回数\n(Y軸のみ対数)',
             fontsize=14, fontweight='bold')
ax2.grid(alpha=0.3, which='both')

# 対数スケールでの回帰線
log_y = np.log10(df['viewCount'])
z_log = np.polyfit(df['durationMinutes'], log_y, 1)
p_log = np.poly1d(z_log)
y_line_log = 10 ** p_log(x_line)
ax2.plot(x_line, y_line_log, "r--", alpha=0.8, linewidth=2, label='対数回帰線')
ax2.legend(fontsize=10)

# 右: 両対数スケール
ax3.scatter(df['durationMinutes'], df['viewCount'], alpha=0.3, s=10, color='green')
ax3.set_xlabel('動画の長さ (分、対数スケール)', fontsize=12)
ax3.set_ylabel('再生回数 (対数スケール)', fontsize=12)
ax3.set_xscale('log')
ax3.set_yscale('log')
ax3.set_title(f'動画の長さ vs 再生回数\n(両対数スケール、相関係数: {log_correlation:.4f})',
             fontsize=14, fontweight='bold')
ax3.grid(alpha=0.3, which='both')

# 両対数での回帰線
log_x = np.log10(df['durationMinutes'])
z_loglog = np.polyfit(log_x, log_y, 1)
p_loglog = np.poly1d(z_loglog)
x_line_log = np.logspace(np.log10(df['durationMinutes'].min()),
                         np.log10(df['durationMinutes'].max()), 100)
y_line_loglog = 10 ** p_loglog(np.log10(x_line_log))
ax3.plot(x_line_log, y_line_loglog, "r--", alpha=0.8, linewidth=2,
        label=f'べき乗回帰線 (傾き: {z_loglog[0]:.2f})')
ax3.legend(fontsize=10)

print(f"\nべき乗関係の傾き: {z_loglog[0]:.4f}")
print(f"(傾きが負 = 長い動画ほど再生回数が少ない)")

plt.tight_layout()
plt.savefig('results/duration_viewcount_scatter_log.png', dpi=300, bbox_inches='tight')
print("\n保存しました: results/duration_viewcount_scatter_log.png")

plt.show()
