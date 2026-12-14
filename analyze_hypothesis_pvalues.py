"""
仮説1と仮説2のP値計算とグラフ描画
統計的有意性を示すためのスクリプト
"""

import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
import requests
import time

# 日本語フォントの設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

# YouTube Data API設定
API_KEY = os.environ.get('YOUTUBE_API_KEY', '')
BASE_URL = 'https://www.googleapis.com/youtube/v3'

# カテゴリー名マッピング
CATEGORY_NAMES = {
    '1': 'Film & Animation',
    '2': 'Autos & Vehicles',
    '10': 'Music',
    '15': 'Pets & Animals',
    '17': 'Sports',
    '19': 'Travel & Events',
    '20': 'Gaming',
    '22': 'People & Blogs',
    '23': 'Comedy',
    '24': 'Entertainment',
    '25': 'News & Politics',
    '26': 'Howto & Style',
    '27': 'Education',
    '28': 'Science & Technology',
    '29': 'Nonprofits & Activism'
}

def get_channel_info(channel_ids):
    """チャンネル情報を取得する（最大50件ずつ）"""
    all_channel_info = {}
    
    for i in range(0, len(channel_ids), 50):
        batch = channel_ids[i:i+50]
        channel_ids_str = ','.join(batch)
        
        url = f"{BASE_URL}/channels"
        params = {
            'part': 'statistics',
            'id': channel_ids_str,
            'key': API_KEY
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            for item in data.get('items', []):
                channel_id = item['id']
                stats_data = item.get('statistics', {})
                subscriber_count = stats_data.get('subscriberCount')
                
                if subscriber_count:
                    all_channel_info[channel_id] = int(subscriber_count)
            
            time.sleep(0.1)
            
        except Exception as e:
            print(f"エラー: {e}")
            continue
    
    return all_channel_info


def get_significance_label(p_value):
    """P値から有意性ラベルを返す"""
    if p_value < 0.001:
        return '***'
    elif p_value < 0.01:
        return '**'
    elif p_value < 0.05:
        return '*'
    else:
        return 'n.s.'


def format_pvalue(p_value):
    """P値を適切な形式でフォーマット"""
    if p_value < 0.001:
        return 'p < 0.001'
    elif p_value < 0.01:
        return f'p = {p_value:.3f}'
    elif p_value < 0.05:
        return f'p = {p_value:.3f}'
    else:
        return f'p = {p_value:.3f}'


# =============================================================================
# データの読み込みと準備
# =============================================================================
print("=" * 80)
print("仮説1・仮説2のP値分析")
print("=" * 80)

print("\nデータを読み込んでいます...")

# analyzed_data.csvが存在すれば使用、なければraw_dataから作成
try:
    df = pd.read_csv('results/analyzed_data.csv')
    print(f"analyzed_data.csvから読み込み: {len(df)}件")
except:
    with open('results/raw_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    videos = []
    for video in data:
        try:
            video_info = {
                'video_id': video['id'],
                'channel_id': video['snippet']['channelId'],
                'category_id': video['snippet']['categoryId'],
                'view_count': int(video['statistics'].get('viewCount', 0)),
                'duration_minutes': video.get('duration_minutes', 0)
            }
            videos.append(video_info)
        except (KeyError, ValueError):
            continue
    
    df = pd.DataFrame(videos)
    print(f"raw_data.jsonから読み込み: {len(df)}件")

# カテゴリー名を追加（存在しない場合）
if 'category' not in df.columns:
    df['category'] = df['category_id'].astype(str).map(CATEGORY_NAMES)
    df = df[df['category'].notna()]

print(f"分析対象動画数: {len(df)}件")


# =============================================================================
# 仮説1: カテゴリー別の動画長さと再生回数の相関分析（P値付き）
# =============================================================================
print("\n" + "=" * 80)
print("仮説1: カテゴリー別の動画長さと再生回数の相関（両対数）")
print("=" * 80)

# カテゴリーごとの相関分析
hypothesis1_results = []

for category in df['category'].unique():
    cat_df = df[df['category'] == category].copy()
    
    # 最低30件必要
    if len(cat_df) < 30:
        continue
    
    # 両対数変換
    cat_df = cat_df[cat_df['duration_minutes'] > 0]
    cat_df = cat_df[cat_df['view_count'] > 0]
    
    if len(cat_df) < 30:
        continue
    
    log_duration = np.log10(cat_df['duration_minutes'])
    log_views = np.log10(cat_df['view_count'])
    
    # Pearson相関係数とP値
    pearson_r, pearson_p = stats.pearsonr(log_duration, log_views)
    
    # Spearman順位相関係数とP値
    spearman_r, spearman_p = stats.spearmanr(log_duration, log_views)
    
    hypothesis1_results.append({
        'category': category,
        'n': len(cat_df),
        'pearson_r': pearson_r,
        'pearson_p': pearson_p,
        'spearman_r': spearman_r,
        'spearman_p': spearman_p
    })

h1_df = pd.DataFrame(hypothesis1_results)
h1_df = h1_df.sort_values('pearson_r', ascending=False)

print(f"\n{'カテゴリー':<25} {'N':>6} {'Pearson r':>10} {'P値':>12} {'有意性':>6}")
print("-" * 70)
for _, row in h1_df.iterrows():
    sig = get_significance_label(row['pearson_p'])
    print(f"{row['category']:<25} {row['n']:>6} {row['pearson_r']:>10.3f} {format_pvalue(row['pearson_p']):>12} {sig:>6}")

# =============================================================================
# 仮説1のグラフ作成
# =============================================================================
fig, axes = plt.subplots(1, 2, figsize=(18, 8))

# 左: 相関係数と有意性
ax1 = axes[0]
colors = []
for p in h1_df['pearson_p']:
    if p < 0.001:
        colors.append('#2E86AB')  # 濃い青（非常に有意）
    elif p < 0.01:
        colors.append('#A23B72')  # 紫（有意）
    elif p < 0.05:
        colors.append('#F18F01')  # オレンジ（有意）
    else:
        colors.append('#C73E1D')  # 赤（有意でない）

bars = ax1.barh(range(len(h1_df)), h1_df['pearson_r'], color=colors, edgecolor='black')
ax1.set_yticks(range(len(h1_df)))
ax1.set_yticklabels(h1_df['category'], fontsize=11)
ax1.set_xlabel('Pearson相関係数 (両対数)', fontsize=12, fontweight='bold')
ax1.set_title('仮説1: カテゴリー別 動画長さと再生回数の相関\n（色: 青=p<0.001, 紫=p<0.01, オレンジ=p<0.05, 赤=有意でない）', 
              fontsize=14, fontweight='bold')
ax1.axvline(x=0, color='black', linestyle='-', linewidth=1)
ax1.grid(axis='x', alpha=0.3)

# 相関係数とP値をラベルとして表示
for i, (_, row) in enumerate(h1_df.iterrows()):
    sig = get_significance_label(row['pearson_p'])
    label = f"r={row['pearson_r']:.3f} ({format_pvalue(row['pearson_p'])} {sig})"
    x_pos = row['pearson_r'] + 0.01 if row['pearson_r'] >= 0 else row['pearson_r'] - 0.01
    ha = 'left' if row['pearson_r'] >= 0 else 'right'
    ax1.text(x_pos, i, label, va='center', ha=ha, fontsize=9, fontweight='bold')

# 右: P値の可視化（-log10スケール）
ax2 = axes[1]
neg_log_p = -np.log10(h1_df['pearson_p'].values)

# 有意水準のライン
significance_lines = {
    'p=0.05': -np.log10(0.05),
    'p=0.01': -np.log10(0.01),
    'p=0.001': -np.log10(0.001)
}

bars2 = ax2.barh(range(len(h1_df)), neg_log_p, color=colors, edgecolor='black')
ax2.set_yticks(range(len(h1_df)))
ax2.set_yticklabels(h1_df['category'], fontsize=11)
ax2.set_xlabel('-log₁₀(P値) [大きいほど有意]', fontsize=12, fontweight='bold')
ax2.set_title('仮説1: 統計的有意性 (P値)\n（縦線: 有意水準）', fontsize=14, fontweight='bold')

# 有意水準のラインを追加
for label, value in significance_lines.items():
    ax2.axvline(x=value, color='gray', linestyle='--', linewidth=1.5, alpha=0.7)
    ax2.text(value + 0.1, len(h1_df) - 0.5, label, fontsize=10, color='gray')

ax2.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig('results/hypothesis1_pvalue_analysis.png', dpi=300, bbox_inches='tight')
print("\n✓ 仮説1のP値グラフを保存しました: results/hypothesis1_pvalue_analysis.png")
plt.close()


# =============================================================================
# 仮説2: カテゴリー別のチャンネル登録者数と再生回数の相関分析（P値付き）
# =============================================================================
print("\n" + "=" * 80)
print("仮説2: カテゴリー別のチャンネル登録者数と再生回数の相関")
print("=" * 80)

# チャンネル登録者数の取得
if 'subscriber_count' not in df.columns or df['subscriber_count'].isna().all():
    print("\nチャンネル登録者数を取得しています...")
    
    if 'channel_id' not in df.columns:
        # raw_dataから取得
        with open('results/raw_data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        channel_ids = {}
        for video in data:
            try:
                vid = video['id']
                cid = video['snippet']['channelId']
                channel_ids[vid] = cid
            except:
                continue
        
        df['channel_id'] = df['video_id'].map(channel_ids)
    
    unique_channels = df['channel_id'].dropna().unique().tolist()
    print(f"ユニークなチャンネル数: {len(unique_channels)}件")
    
    channel_info = {}
    for i in range(0, len(unique_channels), 50):
        batch = unique_channels[i:i+50]
        batch_info = get_channel_info(batch)
        channel_info.update(batch_info)
        print(f"  {min(i+50, len(unique_channels))}/{len(unique_channels)} チャンネル情報を取得済み")
    
    df['subscriber_count'] = df['channel_id'].map(channel_info)

# 登録者数が取得できた動画のみを対象
df_with_subs = df[df['subscriber_count'].notna()].copy()
print(f"\n登録者数が公開されている動画: {len(df_with_subs)}件")

# カテゴリーごとの相関分析
hypothesis2_results = []

for category in df_with_subs['category'].unique():
    cat_df = df_with_subs[df_with_subs['category'] == category].copy()
    
    # 最低30件必要
    if len(cat_df) < 30:
        continue
    
    # Pearson相関係数とP値
    pearson_r, pearson_p = stats.pearsonr(cat_df['subscriber_count'], cat_df['view_count'])
    
    # Spearman順位相関係数とP値
    spearman_r, spearman_p = stats.spearmanr(cat_df['subscriber_count'], cat_df['view_count'])
    
    hypothesis2_results.append({
        'category': category,
        'n': len(cat_df),
        'pearson_r': pearson_r,
        'pearson_p': pearson_p,
        'spearman_r': spearman_r,
        'spearman_p': spearman_p
    })

h2_df = pd.DataFrame(hypothesis2_results)
h2_df = h2_df.sort_values('pearson_r', ascending=False)

print(f"\n{'カテゴリー':<25} {'N':>6} {'Pearson r':>10} {'P値':>12} {'有意性':>6}")
print("-" * 70)
for _, row in h2_df.iterrows():
    sig = get_significance_label(row['pearson_p'])
    print(f"{row['category']:<25} {row['n']:>6} {row['pearson_r']:>10.3f} {format_pvalue(row['pearson_p']):>12} {sig:>6}")

# =============================================================================
# 仮説2のグラフ作成
# =============================================================================
fig, axes = plt.subplots(1, 2, figsize=(18, 8))

# 左: 相関係数と有意性
ax1 = axes[0]
colors = []
for p in h2_df['pearson_p']:
    if p < 0.001:
        colors.append('#2E86AB')  # 濃い青（非常に有意）
    elif p < 0.01:
        colors.append('#A23B72')  # 紫（有意）
    elif p < 0.05:
        colors.append('#F18F01')  # オレンジ（有意）
    else:
        colors.append('#C73E1D')  # 赤（有意でない）

bars = ax1.barh(range(len(h2_df)), h2_df['pearson_r'], color=colors, edgecolor='black')
ax1.set_yticks(range(len(h2_df)))
ax1.set_yticklabels(h2_df['category'], fontsize=11)
ax1.set_xlabel('Pearson相関係数', fontsize=12, fontweight='bold')
ax1.set_title('仮説2: カテゴリー別 登録者数と再生回数の相関\n（色: 青=p<0.001, 紫=p<0.01, オレンジ=p<0.05, 赤=有意でない）', 
              fontsize=14, fontweight='bold')
ax1.axvline(x=0, color='black', linestyle='-', linewidth=1)
ax1.grid(axis='x', alpha=0.3)

# 相関係数とP値をラベルとして表示
for i, (_, row) in enumerate(h2_df.iterrows()):
    sig = get_significance_label(row['pearson_p'])
    label = f"r={row['pearson_r']:.3f} ({format_pvalue(row['pearson_p'])} {sig})"
    x_pos = row['pearson_r'] + 0.01
    ax1.text(x_pos, i, label, va='center', ha='left', fontsize=9, fontweight='bold')

# 右: P値の可視化（-log10スケール）
ax2 = axes[1]
neg_log_p = -np.log10(h2_df['pearson_p'].values.clip(min=1e-300))

bars2 = ax2.barh(range(len(h2_df)), neg_log_p, color=colors, edgecolor='black')
ax2.set_yticks(range(len(h2_df)))
ax2.set_yticklabels(h2_df['category'], fontsize=11)
ax2.set_xlabel('-log₁₀(P値) [大きいほど有意]', fontsize=12, fontweight='bold')
ax2.set_title('仮説2: 統計的有意性 (P値)\n（縦線: 有意水準）', fontsize=14, fontweight='bold')

# 有意水準のラインを追加
for label, value in significance_lines.items():
    ax2.axvline(x=value, color='gray', linestyle='--', linewidth=1.5, alpha=0.7)
    ax2.text(value + 0.1, len(h2_df) - 0.5, label, fontsize=10, color='gray')

ax2.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig('results/hypothesis2_pvalue_analysis.png', dpi=300, bbox_inches='tight')
print("\n✓ 仮説2のP値グラフを保存しました: results/hypothesis2_pvalue_analysis.png")
plt.close()


# =============================================================================
# サマリーグラフ: 両方の仮説を1つにまとめた比較図
# =============================================================================
fig, axes = plt.subplots(2, 2, figsize=(20, 14))

# 仮説1: 相関係数
ax1 = axes[0, 0]
h1_sorted = h1_df.sort_values('pearson_r', ascending=True)
colors1 = ['#E74C3C' if r > 0 else '#3498DB' for r in h1_sorted['pearson_r']]
bars1 = ax1.barh(range(len(h1_sorted)), h1_sorted['pearson_r'], color=colors1, edgecolor='black')
ax1.set_yticks(range(len(h1_sorted)))
ax1.set_yticklabels(h1_sorted['category'], fontsize=10)
ax1.set_xlabel('Pearson相関係数 (両対数)', fontsize=11)
ax1.set_title('【仮説1】動画長さ vs 再生回数\n負の相関 = 短い動画ほど再生数が高い', fontsize=13, fontweight='bold')
ax1.axvline(x=0, color='black', linestyle='-', linewidth=1)
ax1.grid(axis='x', alpha=0.3)

for i, (_, row) in enumerate(h1_sorted.iterrows()):
    sig = get_significance_label(row['pearson_p'])
    ax1.text(row['pearson_r'], i, f" {sig}", va='center', fontsize=10, fontweight='bold')

# 仮説1: P値
ax2 = axes[0, 1]
neg_log_p1 = -np.log10(h1_sorted['pearson_p'].values)
colors1_p = ['#2E86AB' if p < 0.001 else '#F18F01' if p < 0.05 else '#C73E1D' 
             for p in h1_sorted['pearson_p']]
bars2 = ax2.barh(range(len(h1_sorted)), neg_log_p1, color=colors1_p, edgecolor='black')
ax2.set_yticks(range(len(h1_sorted)))
ax2.set_yticklabels(h1_sorted['category'], fontsize=10)
ax2.set_xlabel('-log₁₀(P値)', fontsize=11)
ax2.set_title('【仮説1】統計的有意性\n青=p<0.001 (非常に有意)', fontsize=13, fontweight='bold')
ax2.axvline(x=-np.log10(0.05), color='red', linestyle='--', linewidth=2, label='p=0.05')
ax2.legend(loc='lower right')
ax2.grid(axis='x', alpha=0.3)

# 仮説2: 相関係数
ax3 = axes[1, 0]
h2_sorted = h2_df.sort_values('pearson_r', ascending=True)
colors2 = plt.cm.RdYlGn(np.linspace(0.2, 0.8, len(h2_sorted)))
bars3 = ax3.barh(range(len(h2_sorted)), h2_sorted['pearson_r'], color=colors2, edgecolor='black')
ax3.set_yticks(range(len(h2_sorted)))
ax3.set_yticklabels(h2_sorted['category'], fontsize=10)
ax3.set_xlabel('Pearson相関係数', fontsize=11)
ax3.set_title('【仮説2】登録者数 vs 再生回数\n低い相関 = 無名でも再生数を獲得しやすい', fontsize=13, fontweight='bold')
ax3.axvline(x=0, color='black', linestyle='-', linewidth=1)
ax3.grid(axis='x', alpha=0.3)

for i, (_, row) in enumerate(h2_sorted.iterrows()):
    sig = get_significance_label(row['pearson_p'])
    ax3.text(row['pearson_r'], i, f" {sig}", va='center', fontsize=10, fontweight='bold')

# 仮説2: P値
ax4 = axes[1, 1]
neg_log_p2 = -np.log10(h2_sorted['pearson_p'].values.clip(min=1e-300))
colors2_p = ['#2E86AB' if p < 0.001 else '#F18F01' if p < 0.05 else '#C73E1D' 
             for p in h2_sorted['pearson_p']]
bars4 = ax4.barh(range(len(h2_sorted)), neg_log_p2, color=colors2_p, edgecolor='black')
ax4.set_yticks(range(len(h2_sorted)))
ax4.set_yticklabels(h2_sorted['category'], fontsize=10)
ax4.set_xlabel('-log₁₀(P値)', fontsize=11)
ax4.set_title('【仮説2】統計的有意性\n青=p<0.001 (非常に有意)', fontsize=13, fontweight='bold')
ax4.axvline(x=-np.log10(0.05), color='red', linestyle='--', linewidth=2, label='p=0.05')
ax4.legend(loc='lower right')
ax4.grid(axis='x', alpha=0.3)

plt.suptitle('仮説1・仮説2 統計的有意性分析サマリー\n（*** = p<0.001, ** = p<0.01, * = p<0.05, n.s. = 有意でない）', 
             fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('results/hypothesis_pvalue_summary.png', dpi=300, bbox_inches='tight')
print("\n✓ サマリーグラフを保存しました: results/hypothesis_pvalue_summary.png")
plt.close()

# =============================================================================
# 結果のCSV出力
# =============================================================================
h1_df.to_csv('results/hypothesis1_pvalue_results.csv', index=False, encoding='utf-8-sig')
h2_df.to_csv('results/hypothesis2_pvalue_results.csv', index=False, encoding='utf-8-sig')

print("\n" + "=" * 80)
print("分析完了！")
print("=" * 80)
print("\n生成されたファイル:")
print("  - results/hypothesis1_pvalue_analysis.png  (仮説1のP値グラフ)")
print("  - results/hypothesis2_pvalue_analysis.png  (仮説2のP値グラフ)")
print("  - results/hypothesis_pvalue_summary.png    (サマリーグラフ)")
print("  - results/hypothesis1_pvalue_results.csv   (仮説1の詳細結果)")
print("  - results/hypothesis2_pvalue_results.csv   (仮説2の詳細結果)")

print("\n【結論】")
print("-" * 40)

# 仮説1の結論
h1_significant = h1_df[h1_df['pearson_p'] < 0.05]
h1_negative = h1_df[h1_df['pearson_r'] < 0]
print(f"仮説1: {len(h1_significant)}/{len(h1_df)}カテゴリーで統計的に有意 (p<0.05)")
print(f"       {len(h1_negative)}/{len(h1_df)}カテゴリーで負の相関（短い動画ほど再生数が高い）")

# 仮説2の結論
h2_significant = h2_df[h2_df['pearson_p'] < 0.05]
print(f"\n仮説2: {len(h2_significant)}/{len(h2_df)}カテゴリーで統計的に有意 (p<0.05)")

lowest_corr = h2_df.loc[h2_df['pearson_r'].idxmin()]
highest_corr = h2_df.loc[h2_df['pearson_r'].idxmax()]
print(f"       最も知名度依存が低い: {lowest_corr['category']} (r={lowest_corr['pearson_r']:.3f})")
print(f"       最も知名度依存が高い: {highest_corr['category']} (r={highest_corr['pearson_r']:.3f})")
