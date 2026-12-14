"""
24時間の分単位分析をシンプルで分かりやすく表示
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import json
from datetime import datetime

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("データを読み込んでいます...")

# raw_data.jsonから読み込む
with open('results/raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# データフレーム化
records = []
for item in data:
    published_at_str = item['snippet']['publishedAt']
    
    # UTC時刻をパース
    published_at_utc = datetime.strptime(published_at_str.replace('Z', '+00:00').split('+')[0], '%Y-%m-%dT%H:%M:%S')
    
    # JSTに変換（UTC+9）
    hour_jst = (published_at_utc.hour + 9) % 24
    minute_jst = published_at_utc.minute
    
    records.append({
        'video_id': item['id'],
        'hour_jst': hour_jst,
        'minute_jst': minute_jst,
        'view_count': int(item['statistics'].get('viewCount', 0)),
    })

df = pd.DataFrame(records)
print(f"総動画数: {len(df):,}件")

# 10分単位でグループ化
df['minute_group'] = (df['minute_jst'] // 10) * 10
df['time_label'] = df.apply(lambda x: f"{int(x['hour_jst']):02d}:{int(x['minute_group']):02d}", axis=1)

# 各時間×10分単位グループの平均再生回数を計算
time_stats = df.groupby('time_label')['view_count'].agg(['mean', 'count']).reset_index()
time_stats = time_stats[time_stats['count'] >= 3]  # 3件以上のみ
time_stats = time_stats.sort_values('mean', ascending=False)

print(f"\n分析対象: {len(time_stats)}個の時間帯")

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(18, 12))

# ===== グラフ1: トップ20の時間帯 =====
ax1 = axes[0, 0]

top20 = time_stats.head(20)
colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.9, len(top20)))

bars = ax1.barh(range(len(top20)), top20['mean'], color=colors, edgecolor='black', linewidth=1.5)

# トップ3を強調
for i in range(min(3, len(bars))):
    bars[i].set_edgecolor('darkred')
    bars[i].set_linewidth(3)

ax1.set_yticks(range(len(top20)))
ax1.set_yticklabels(top20['time_label'], fontsize=10)
ax1.set_xlabel('平均再生回数', fontsize=13, fontweight='bold')
ax1.set_title('【最も伸びる時間帯】トップ20', fontsize=15, fontweight='bold', pad=15)
ax1.grid(axis='x', alpha=0.3, linestyle='--')
ax1.invert_yaxis()

# 値を表示
for i, (idx, row) in enumerate(top20.iterrows()):
    ax1.text(row['mean'], i, f" {int(row['mean']):,}回 (n={int(row['count'])})", 
            va='center', fontsize=9, fontweight='bold')

# ===== グラフ2: 時間帯別のベストタイミング =====
ax2 = axes[0, 1]

# 主要な時間帯のベストタイミング
key_hours = [0, 6, 9, 12, 13, 14, 15, 16, 17, 18, 21, 23]
best_times = []
best_views = []
best_labels = []

for hour in key_hours:
    hour_data = time_stats[time_stats['time_label'].str.startswith(f"{hour:02d}:")]
    if len(hour_data) > 0:
        best = hour_data.iloc[0]
        best_times.append(hour)
        best_views.append(best['mean'])
        best_labels.append(best['time_label'])
    else:
        best_times.append(hour)
        best_views.append(0)
        best_labels.append(f"{hour:02d}:??")

# 時間帯で色分け
colors2 = []
for h in best_times:
    if 0 <= h < 6:
        colors2.append('#2D3561')  # 深夜
    elif 6 <= h < 12:
        colors2.append('#FFD93D')  # 朝
    elif 12 <= h < 18:
        colors2.append('#FF9B3D')  # 昼
    else:
        colors2.append('#6C5CE7')  # 夜

bars2 = ax2.bar(best_times, best_views, color=colors2, edgecolor='black', linewidth=1.5, alpha=0.85)

# トップ3を強調
top3_indices = np.argsort(best_views)[-3:]
for idx in top3_indices:
    if best_views[idx] > 0:
        bars2[idx].set_edgecolor('darkred')
        bars2[idx].set_linewidth(3)
        bars2[idx].set_alpha(1.0)

ax2.set_xlabel('時間帯', fontsize=13, fontweight='bold')
ax2.set_ylabel('最高平均再生回数', fontsize=13, fontweight='bold')
ax2.set_title('【主要時間帯】それぞれのベストタイミング', fontsize=15, fontweight='bold', pad=15)
ax2.set_xticks(best_times)
ax2.set_xticklabels([f'{h}時' for h in best_times], rotation=45, ha='right')
ax2.grid(axis='y', alpha=0.3, linestyle='--')

# ラベルを表示
for i, (h, v, label) in enumerate(zip(best_times, best_views, best_labels)):
    if v > 100000:  # 10万回以上のみ表示
        minute = label.split(':')[1]
        ax2.text(h, v, f'\n{minute}分台',
                ha='center', va='bottom', fontsize=9, fontweight='bold', rotation=0)

# ===== グラフ3: ワースト10（避けるべき時間帯） =====
ax3 = axes[1, 0]

worst10 = time_stats.tail(10).sort_values('mean', ascending=True)
colors3 = ['lightcoral'] * len(worst10)

bars3 = ax3.barh(range(len(worst10)), worst10['mean'], color=colors3, edgecolor='black', linewidth=1.5, alpha=0.7)

ax3.set_yticks(range(len(worst10)))
ax3.set_yticklabels(worst10['time_label'], fontsize=10)
ax3.set_xlabel('平均再生回数', fontsize=13, fontweight='bold')
ax3.set_title('【避けるべき時間帯】ワースト10', fontsize=15, fontweight='bold', pad=15, color='darkred')
ax3.grid(axis='x', alpha=0.3, linestyle='--')
ax3.invert_yaxis()

# 値を表示
for i, (idx, row) in enumerate(worst10.iterrows()):
    ax3.text(row['mean'], i, f" {int(row['mean']):,}回", 
            va='center', fontsize=9)

# ===== グラフ4: 簡単まとめ =====
ax4 = axes[1, 1]
ax4.axis('off')

# テキストでまとめ
summary_text = f"""
【最も伸びる時間帯 トップ5】

🥇 1位: {top20.iloc[0]['time_label']}分台
     平均 {int(top20.iloc[0]['mean']):,}回

🥈 2位: {top20.iloc[1]['time_label']}分台
     平均 {int(top20.iloc[1]['mean']):,}回

🥉 3位: {top20.iloc[2]['time_label']}分台
     平均 {int(top20.iloc[2]['mean']):,}回

4位: {top20.iloc[3]['time_label']}分台
     平均 {int(top20.iloc[3]['mean']):,}回

5位: {top20.iloc[4]['time_label']}分台
     平均 {int(top20.iloc[4]['mean']):,}回


【時間帯別のおすすめ】

• 深夜なら → {best_labels[0]}分台
• 朝なら → {best_labels[2]}分台
• 昼なら → {best_labels[6]}分台 ⭐
• 夜なら → {best_labels[9]}分台


【避けるべき時間帯】

⚠️ {worst10.iloc[0]['time_label']}分台
   （平均{int(worst10.iloc[0]['mean']):,}回）
"""

ax4.text(0.1, 0.95, summary_text, transform=ax4.transAxes,
        fontsize=13, verticalalignment='top', fontweight='bold',
        bbox=dict(boxstyle='round,pad=1', facecolor='lightyellow', edgecolor='black', linewidth=2))

plt.suptitle('【シンプル版】24時間で何時何分に投稿するのが最適？',
            fontsize=18, fontweight='bold', y=0.995, color='#c0392b')

plt.tight_layout(rect=[0, 0, 1, 0.99])

# 保存
output_path = 'results/24h_minute_simple.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\nシンプル版グラフを保存しました: {output_path}")

# 統計サマリー
print("\n" + "="*80)
print("【シンプル版サマリー】")
print("="*80)

print("\n[TOP] Most popular time slots - Top 5:")
for i, (idx, row) in enumerate(top20.head(5).iterrows(), 1):
    print(f"  {i}. {row['time_label']} - Average {int(row['mean']):,} views (n={int(row['count'])})")

print("\n[Best timing by hour]:")
for h, label in zip([0, 6, 12, 13, 15, 18], [0, 1, 3, 4, 6, 9]):
    print(f"  {h}:xx -> {best_labels[label]}")

print("\n[WORST] Time slots to avoid - Worst 3:")
for i, (idx, row) in enumerate(worst10.head(3).iterrows(), 1):
    print(f"  {i}. {row['time_label']} - Average {int(row['mean']):,} views")

print("\n" + "="*80)
print("完了！")
print("="*80)

