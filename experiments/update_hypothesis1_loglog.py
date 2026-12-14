# -*- coding: utf-8 -*-
"""
仮説1のグラフを両対数スケールで再生成し、新しい相関係数を計算
"""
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

# カテゴリー名マッピング
CATEGORY_NAMES = {
    '1': 'Film & Animation',
    '10': 'Music',
    '17': 'Sports',
    '20': 'Gaming',
    '22': 'People & Blogs',
    '24': 'Entertainment'
}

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
        category_id = video['snippet'].get('categoryId', 'Unknown')
        category_name = CATEGORY_NAMES.get(category_id, 'Other')

        if view_count > 0 and duration_minutes > 0:
            data.append({
                'viewCount': view_count,
                'durationMinutes': duration_minutes,
                'category': category_name
            })
    except Exception as e:
        continue

df = pd.DataFrame(data)

print(f"有効なデータ数: {len(df)}件\n")

# =============================================================================
# 1. 全体分析 (hypothesis1_video_duration.png の両対数版)
# =============================================================================
print("="*80)
print("1. 全体分析 - 両対数スケール")
print("="*80)

# 通常の相関係数
corr_normal = df['durationMinutes'].corr(df['viewCount'])
print(f"通常スケールの相関係数: {corr_normal:.4f}")

# 両対数での相関係数
log_duration = np.log10(df['durationMinutes'])
log_views = np.log10(df['viewCount'])
corr_loglog = np.corrcoef(log_duration, log_views)[0, 1]
print(f"両対数スケールの相関係数: {corr_loglog:.4f}")

# べき乗回帰
z = np.polyfit(log_duration, log_views, 1)
print(f"べき乗の傾き (指数): {z[0]:.4f}")
print(f"(負 = 短い動画ほど再生回数が多い)\n")

# グラフ作成
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# 左: 通常スケール
ax1.scatter(df['durationMinutes'], df['viewCount'], alpha=0.3, s=15, color='steelblue')
ax1.set_xlabel('動画の長さ (分)', fontsize=13)
ax1.set_ylabel('再生回数', fontsize=13)
ax1.set_title(f'全体分析: 動画の長さ vs 再生回数\n(通常スケール、相関係数: {corr_normal:.3f})',
             fontsize=14, fontweight='bold')
ax1.grid(alpha=0.3)

# 右: 両対数スケール
ax2.scatter(df['durationMinutes'], df['viewCount'], alpha=0.3, s=15, color='coral')
ax2.set_xlabel('動画の長さ (分、対数スケール)', fontsize=13)
ax2.set_ylabel('再生回数 (対数スケール)', fontsize=13)
ax2.set_xscale('log')
ax2.set_yscale('log')
ax2.set_title(f'全体分析: 動画の長さ vs 再生回数\n(両対数スケール、相関係数: {corr_loglog:.3f})',
             fontsize=14, fontweight='bold')
ax2.grid(alpha=0.3, which='both', linestyle='--', linewidth=0.5)

# 回帰線
x_line = np.logspace(np.log10(df['durationMinutes'].min()),
                     np.log10(df['durationMinutes'].max()), 100)
y_line = 10 ** (z[0] * np.log10(x_line) + z[1])
ax2.plot(x_line, y_line, "r-", alpha=0.8, linewidth=2.5,
        label=f'べき乗回帰 (傾き={z[0]:.3f})')
ax2.legend(fontsize=11, loc='upper right')

plt.tight_layout()
plt.savefig('results/hypothesis1_video_duration.png', dpi=300, bbox_inches='tight')
print("保存しました: results/hypothesis1_video_duration.png\n")

# =============================================================================
# 2. カテゴリー別分析 (hypothesis1_category_duration.png の両対数版)
# =============================================================================
print("="*80)
print("2. カテゴリー別分析 - 両対数スケール")
print("="*80)

target_categories = ['Sports', 'Film & Animation', 'Music', 'Gaming']
category_results = {}

for cat in target_categories:
    cat_df = df[df['category'] == cat]
    if len(cat_df) < 10:
        continue

    # 通常の相関
    corr = cat_df['durationMinutes'].corr(cat_df['viewCount'])

    # 両対数の相関
    log_d = np.log10(cat_df['durationMinutes'])
    log_v = np.log10(cat_df['viewCount'])
    corr_log = np.corrcoef(log_d, log_v)[0, 1]

    # べき乗回帰
    z_cat = np.polyfit(log_d, log_v, 1)

    category_results[cat] = {
        'count': len(cat_df),
        'corr_normal': corr,
        'corr_loglog': corr_log,
        'power_slope': z_cat[0],
        'df': cat_df,
        'z': z_cat
    }

    print(f"\n{cat}:")
    print(f"  データ数: {len(cat_df)}件")
    print(f"  通常相関: {corr:.4f}")
    print(f"  両対数相関: {corr_log:.4f}")
    print(f"  べき乗傾き: {z_cat[0]:.4f}")

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
axes = axes.flatten()

for idx, cat in enumerate(target_categories):
    if cat not in category_results:
        continue

    result = category_results[cat]
    ax = axes[idx]

    # 両対数スケール
    ax.scatter(result['df']['durationMinutes'], result['df']['viewCount'],
              alpha=0.4, s=20, color='coral')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('動画の長さ (分、対数)', fontsize=12)
    ax.set_ylabel('再生回数 (対数)', fontsize=12)
    ax.set_title(f'{cat}\n(両対数、相関={result["corr_loglog"]:.3f}、傾き={result["power_slope"]:.3f})',
                fontsize=13, fontweight='bold')
    ax.grid(alpha=0.3, which='both', linestyle='--', linewidth=0.5)

    # 回帰線
    x_line = np.logspace(np.log10(result['df']['durationMinutes'].min()),
                         np.log10(result['df']['durationMinutes'].max()), 100)
    y_line = 10 ** (result['z'][0] * np.log10(x_line) + result['z'][1])
    ax.plot(x_line, y_line, "r-", alpha=0.8, linewidth=2.5)

plt.tight_layout()
plt.savefig('results/hypothesis1_category_duration.png', dpi=300, bbox_inches='tight')
print("\n保存しました: results/hypothesis1_category_duration.png\n")

# =============================================================================
# 3. 外れ値除去後の比較 (outlier_removed_comparison.png の両対数版)
# =============================================================================
print("="*80)
print("3. 外れ値除去後の比較 - 両対数スケール")
print("="*80)

# IQR法で外れ値除去
def remove_outliers_iqr(df_input, column):
    Q1 = df_input[column].quantile(0.25)
    Q3 = df_input[column].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    return df_input[(df_input[column] >= lower) & (df_input[column] <= upper)]

outlier_results = {}

for cat in target_categories:
    if cat not in category_results:
        continue

    cat_df = category_results[cat]['df'].copy()

    # 外れ値除去前
    log_d_before = np.log10(cat_df['durationMinutes'])
    log_v_before = np.log10(cat_df['viewCount'])
    corr_before = np.corrcoef(log_d_before, log_v_before)[0, 1]

    # 外れ値除去
    cat_df_clean = remove_outliers_iqr(cat_df, 'viewCount')

    # 外れ値除去後
    log_d_after = np.log10(cat_df_clean['durationMinutes'])
    log_v_after = np.log10(cat_df_clean['viewCount'])
    corr_after = np.corrcoef(log_d_after, log_v_after)[0, 1]
    z_after = np.polyfit(log_d_after, log_v_after, 1)

    outlier_results[cat] = {
        'corr_before': corr_before,
        'corr_after': corr_after,
        'df_clean': cat_df_clean,
        'z': z_after,
        'removed': len(cat_df) - len(cat_df_clean)
    }

    print(f"\n{cat}:")
    print(f"  除去前: {len(cat_df)}件 (両対数相関: {corr_before:.4f})")
    print(f"  除去後: {len(cat_df_clean)}件 (両対数相関: {corr_after:.4f})")
    print(f"  除去数: {len(cat_df) - len(cat_df_clean)}件")

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
axes = axes.flatten()

for idx, cat in enumerate(target_categories):
    if cat not in outlier_results:
        continue

    result = outlier_results[cat]
    ax = axes[idx]

    # 両対数スケール
    ax.scatter(result['df_clean']['durationMinutes'], result['df_clean']['viewCount'],
              alpha=0.4, s=20, color='green')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('動画の長さ (分、対数)', fontsize=12)
    ax.set_ylabel('再生回数 (対数)', fontsize=12)
    ax.set_title(f'{cat} (外れ値除去後)\n(両対数相関={result["corr_after"]:.3f}、除去数={result["removed"]}件)',
                fontsize=13, fontweight='bold')
    ax.grid(alpha=0.3, which='both', linestyle='--', linewidth=0.5)

    # 回帰線
    x_line = np.logspace(np.log10(result['df_clean']['durationMinutes'].min()),
                         np.log10(result['df_clean']['durationMinutes'].max()), 100)
    y_line = 10 ** (result['z'][0] * np.log10(x_line) + result['z'][1])
    ax.plot(x_line, y_line, "r-", alpha=0.8, linewidth=2.5)

plt.tight_layout()
plt.savefig('results/outlier_removed_comparison.png', dpi=300, bbox_inches='tight')
print("\n保存しました: results/outlier_removed_comparison.png\n")

# =============================================================================
# まとめ
# =============================================================================
print("="*80)
print("まとめ: 両対数スケールでの分析結果")
print("="*80)
print(f"\n全体:")
print(f"  通常スケール相関: {corr_normal:.4f}")
print(f"  両対数スケール相関: {corr_loglog:.4f}")
print(f"  べき乗の傾き: {z[0]:.4f}")

print(f"\nカテゴリー別 (両対数相関):")
for cat in target_categories:
    if cat in category_results:
        print(f"  {cat}: {category_results[cat]['corr_loglog']:.4f} (傾き: {category_results[cat]['power_slope']:.4f})")

print(f"\n外れ値除去後 (両対数相関):")
for cat in target_categories:
    if cat in outlier_results:
        print(f"  {cat}: {outlier_results[cat]['corr_after']:.4f}")

print("\n分析完了!")
