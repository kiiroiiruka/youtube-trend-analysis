# -*- coding: utf-8 -*-
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from scipy.stats import kruskal

# 日本語フォントの設定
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

def get_duration_category(seconds):
    """動画の長さを3段階でカテゴリ分け"""
    minutes = seconds / 60
    if minutes < 10:
        return '0-10分'
    elif minutes < 20:
        return '10-20分'
    else:
        return '20分以上'

def calculate_confidence_interval(data, confidence=0.95):
    """信頼区間を計算"""
    n = len(data)
    mean = np.mean(data)
    se = stats.sem(data)
    margin = se * stats.t.ppf((1 + confidence) / 2., n-1)
    return mean, mean - margin, mean + margin

# カテゴリーIDとカテゴリー名の対応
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
        category_id = video['snippet'].get('categoryId', 'Unknown')
        category_name = CATEGORY_NAMES.get(category_id, f'Unknown ({category_id})')
        
        data.append({
            'viewCount': view_count,
            'duration': duration_seconds,
            'durationCategory': get_duration_category(duration_seconds),
            'category': category_name
        })
    except Exception as e:
        continue

df = pd.DataFrame(data)

# 動画の長さカテゴリーの順序を定義
duration_order = ['0-10分', '10-20分', '20分以上']

print("\n" + "="*80)
print("統計的分析 - 箱ひげ図 + 信頼区間 + 統計検定")
print("="*80)

# 各動画の長さカテゴリーごとに分析
for duration_cat in duration_order:
    duration_df = df[df['durationCategory'] == duration_cat]
    
    if len(duration_df) == 0:
        continue
    
    print(f"\n【{duration_cat}】(全{len(duration_df)}件)")
    print("-" * 80)
    
    # カテゴリー別の統計(動画数10件以上)
    category_stats = duration_df.groupby('category')['viewCount'].agg([
        ('count', 'count')
    ])
    valid_categories = category_stats[category_stats['count'] >= 10].index.tolist()
    
    # フィルタリング
    filtered_df = duration_df[duration_df['category'].isin(valid_categories)]
    
    if len(valid_categories) < 2:
        print("比較可能なカテゴリーが不足しています")
        continue
    
    # 統計検定: Kruskal-Wallis検定
    groups = [filtered_df[filtered_df['category'] == cat]['viewCount'].values 
              for cat in valid_categories]
    
    if len(groups) >= 2:
        h_stat, p_value = kruskal(*groups)
        print(f"\nKruskal-Wallis検定:")
        print(f"  H統計量: {h_stat:.4f}")
        print(f"  p値: {p_value:.6f}")
        if p_value < 0.05:
            print(f"  → カテゴリー間に統計的に有意な差があります (p < 0.05)")
        else:
            print(f"  → カテゴリー間に統計的に有意な差は見られません (p >= 0.05)")
    
    # 各カテゴリーの信頼区間を計算
    print(f"\n各カテゴリーの統計情報 (95%信頼区間):")
    for cat in valid_categories:
        cat_data = filtered_df[filtered_df['category'] == cat]['viewCount'].values
        mean_val, lower_ci, upper_ci = calculate_confidence_interval(cat_data)
        median_val = np.median(cat_data)
        print(f"  {cat}:")
        print(f"    平均: {mean_val:,.0f}回 [95%CI: {lower_ci:,.0f} - {upper_ci:,.0f}]")
        print(f"    中央値: {median_val:,.0f}回")
        print(f"    サンプル数: {len(cat_data)}件")
    
    # 箱ひげ図 + 信頼区間の作成
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # 上位8カテゴリーに絞る
    top_categories = (filtered_df.groupby('category')['viewCount']
                      .mean()
                      .sort_values(ascending=False)
                      .head(8)
                      .index.tolist())
    
    plot_df = filtered_df[filtered_df['category'].isin(top_categories)]
    
    # データを準備
    plot_data = [plot_df[plot_df['category'] == cat]['viewCount'].values 
                 for cat in top_categories]
    
    # 箱ひげ図
    bp = ax.boxplot(plot_data, 
                    labels=top_categories,
                    patch_artist=True,
                    showmeans=True,
                    meanprops=dict(marker='D', markerfacecolor='blue', 
                                  markeredgecolor='white', markersize=8),
                    medianprops=dict(color='red', linewidth=2),
                    boxprops=dict(facecolor='lightblue', alpha=0.7),
                    whiskerprops=dict(linewidth=1.5),
                    capprops=dict(linewidth=1.5))
    
    # 各箱に異なる色を付ける
    colors = plt.cm.Set3(np.linspace(0, 1, len(top_categories)))
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
    # 95%信頼区間を追加
    positions = range(1, len(top_categories) + 1)
    for i, cat in enumerate(top_categories):
        cat_data = plot_df[plot_df['category'] == cat]['viewCount'].values
        mean_val, lower_ci, upper_ci = calculate_confidence_interval(cat_data)
        
        # 信頼区間のエラーバー
        ax.errorbar(i + 1, mean_val, 
                   yerr=[[mean_val - lower_ci], [upper_ci - mean_val]], 
                   fmt='none', color='blue', linewidth=2, 
                   capsize=8, capthick=2, alpha=0.8, zorder=10)
    
    # グラフの装飾
    ax.set_xticklabels(top_categories, rotation=45, ha='right', fontsize=11)
    ax.set_ylabel('再生回数', fontsize=13, fontweight='bold')
    ax.set_title(f'{duration_cat}の動画 - カテゴリー別再生回数分布\n(箱ひげ図 + 95%信頼区間 + 統計検定)', 
                 fontsize=15, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    # 凡例を追加
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    legend_elements = [
        Patch(facecolor='lightblue', alpha=0.7, label='箱: データの中央50% (IQR)'),
        Line2D([0], [0], color='red', linewidth=2, label='中央値'),
        Line2D([0], [0], marker='D', color='w', markerfacecolor='blue', 
               markersize=8, label='平均値'),
        Line2D([0], [0], color='blue', linewidth=2, label='95%信頼区間')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10, framealpha=0.9)
    
    # y軸を見やすく
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x/1000)}K' if x >= 1000 else f'{int(x)}'))
    
    # 統計検定結果をテキストで追加
    if len(groups) >= 2:
        test_text = f'Kruskal-Wallis検定: H={h_stat:.2f}, p={p_value:.4f}'
        if p_value < 0.05:
            test_text += '\n★ 統計的有意差あり (p < 0.05)'
            text_color = 'green'
        else:
            test_text += '\n有意差なし (p >= 0.05)'
            text_color = 'orange'
        
        ax.text(0.02, 0.98, test_text, transform=ax.transAxes,
                fontsize=10, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
                color=text_color, fontweight='bold')
    
    plt.tight_layout()
    filename = f'results/duration_category_analysis/{duration_cat}_boxplot_statistical.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n保存しました: {filename}")
    plt.close()

# 全体比較: 対数スケールの箱ひげ図
print("\n" + "="*80)
print("全動画長さカテゴリーの比較 (対数スケール)")
print("="*80)

# 主要カテゴリーのみを抽出
main_categories = ['Gaming', 'Music', 'Entertainment', 'Film & Animation', 
                   'People & Blogs', 'Sports']
main_df = df[df['category'].isin(main_categories)]

fig, axes = plt.subplots(1, 3, figsize=(20, 6))
fig.suptitle('動画の長さ別 カテゴリー間比較 (箱ひげ図)', 
             fontsize=16, fontweight='bold')

for idx, duration_cat in enumerate(duration_order):
    ax = axes[idx]
    duration_df = main_df[main_df['durationCategory'] == duration_cat]
    
    # 各カテゴリーで10件以上のデータがあるものだけ
    valid_cats = []
    for cat in main_categories:
        if len(duration_df[duration_df['category'] == cat]) >= 10:
            valid_cats.append(cat)
    
    if len(valid_cats) < 2:
        ax.text(0.5, 0.5, 'データ不足', ha='center', va='center', 
                transform=ax.transAxes, fontsize=14)
        ax.set_title(duration_cat, fontsize=13, fontweight='bold')
        continue
    
    plot_data = [duration_df[duration_df['category'] == cat]['viewCount'].values 
                 for cat in valid_cats]
    
    # 箱ひげ図
    bp = ax.boxplot(plot_data, 
                    labels=valid_cats,
                    patch_artist=True,
                    showmeans=True,
                    meanprops=dict(marker='D', markerfacecolor='blue', markersize=6),
                    medianprops=dict(color='red', linewidth=2))
    
    # 色設定
    colors = plt.cm.Set2(np.linspace(0, 1, len(valid_cats)))
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
    # 対数スケール
    ax.set_yscale('log')
    ax.set_xticklabels(valid_cats, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('再生回数 (対数スケール)', fontsize=11)
    ax.set_title(f'{duration_cat}\n({len(duration_df[duration_df["category"].isin(valid_cats)])}件)', 
                 fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()
plt.savefig('results/duration_category_analysis/all_durations_boxplot_comparison.png', 
            dpi=300, bbox_inches='tight')
print("保存しました: results/duration_category_analysis/all_durations_boxplot_comparison.png")

print("\n" + "="*80)
print("分析完了!")
print("="*80)
print("生成されたグラフ:")
print("  - 各動画長さ別の箱ひげ図 (3個)")
print("  - 全動画長さ比較プロット (1個)")
print("  合計: 4個")
print("\n箱ひげ図の読み方:")
print("  - 箱の中の赤線: 中央値")
print("  - 青いダイヤ: 平均値")
print("  - 箱の範囲: データの中央50% (IQR)")
print("  - ヒゲ: データの範囲 (外れ値を除く)")
print("  - 青いエラーバー: 95%信頼区間")
print("  - ◯の点: 外れ値")
