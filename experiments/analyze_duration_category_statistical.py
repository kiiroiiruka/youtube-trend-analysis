# -*- coding: utf-8 -*-
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from scipy import stats
from scipy.stats import kruskal, mannwhitneyu

# 日本語フォントの設定
import matplotlib
matplotlib.rcParams['font.family'] = ['MS Gothic', 'Yu Gothic', 'Meiryo', 'sans-serif']
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

# seabornのスタイル設定
sns.set_style("whitegrid")
sns.set_palette("husl")
sns.set_context("notebook", font_scale=1.2)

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
print("統計的分析 - バイオリンプロット + 信頼区間 + 統計検定")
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
    
    # 統計検定: Kruskal-Wallis検定(外れ値に強い)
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
    ci_data = []
    for cat in valid_categories:
        cat_data = filtered_df[filtered_df['category'] == cat]['viewCount'].values
        mean_val, lower_ci, upper_ci = calculate_confidence_interval(cat_data)
        median_val = np.median(cat_data)
        ci_data.append({
            'category': cat,
            'count': len(cat_data),
            'mean': mean_val,
            'median': median_val,
            'lower_ci': lower_ci,
            'upper_ci': upper_ci
        })
        print(f"  {cat}:")
        print(f"    平均: {mean_val:,.0f}回 [95%CI: {lower_ci:,.0f} - {upper_ci:,.0f}]")
        print(f"    中央値: {median_val:,.0f}回")
        print(f"    サンプル数: {len(cat_data)}件")
    
    # バイオリンプロット + 信頼区間の作成
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # 上位8カテゴリーに絞る(見やすさのため)
    top_categories = (filtered_df.groupby('category')['viewCount']
                      .mean()
                      .sort_values(ascending=False)
                      .head(8)
                      .index.tolist())
    
    plot_df = filtered_df[filtered_df['category'].isin(top_categories)]
    
    # バイオリンプロット
    parts = ax.violinplot(
        [plot_df[plot_df['category'] == cat]['viewCount'].values 
         for cat in top_categories],
        positions=range(len(top_categories)),
        widths=0.7,
        showmeans=False,
        showmedians=False,
        showextrema=False
    )
    
    # バイオリンの色設定
    colors = sns.color_palette("husl", len(top_categories))
    for i, pc in enumerate(parts['bodies']):
        pc.set_facecolor(colors[i])
        pc.set_alpha(0.7)
        pc.set_edgecolor('black')
        pc.set_linewidth(1.5)
    
    # 中央値、平均値、信頼区間を重ねて表示
    positions = range(len(top_categories))
    for i, cat in enumerate(top_categories):
        cat_data = plot_df[plot_df['category'] == cat]['viewCount'].values
        
        # 統計値の計算
        median_val = np.median(cat_data)
        mean_val = np.mean(cat_data)
        q1 = np.percentile(cat_data, 25)
        q3 = np.percentile(cat_data, 75)
        mean_val_calc, lower_ci, upper_ci = calculate_confidence_interval(cat_data)
        
        # 中央値(赤い線)
        ax.plot([i-0.25, i+0.25], [median_val, median_val], 
                color='red', linewidth=2.5, zorder=3, label='中央値' if i == 0 else '')
        
        # 平均値(青い点)
        ax.scatter([i], [mean_val], color='blue', s=100, zorder=4, 
                   marker='D', edgecolors='white', linewidths=1.5,
                   label='平均値' if i == 0 else '')
        
        # 95%信頼区間(エラーバー)
        ax.errorbar([i], [mean_val], yerr=[[mean_val - lower_ci], [upper_ci - mean_val]], 
                    color='blue', linewidth=2, capsize=8, capthick=2, zorder=2,
                    alpha=0.8, label='95%信頼区間' if i == 0 else '')
        
        # 四分位範囲(薄いグレーのボックス)
        ax.plot([i, i], [q1, q3], color='gray', linewidth=6, alpha=0.3, zorder=1)
    
    # グラフの装飾
    ax.set_xticks(positions)
    ax.set_xticklabels(top_categories, rotation=45, ha='right', fontsize=11)
    ax.set_ylabel('再生回数', fontsize=13, fontweight='bold')
    ax.set_title(f'{duration_cat}の動画 - カテゴリー別再生回数分布\n(バイオリンプロット + 統計検定)', 
                 fontsize=15, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.legend(loc='upper right', fontsize=10, framealpha=0.9)
    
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
    filename = f'results/duration_category_analysis/{duration_cat}_violin_statistical.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n保存しました: {filename}")
    plt.close()

# 全体比較: 対数スケールのバイオリンプロット
print("\n" + "="*80)
print("全動画長さカテゴリーの比較 (対数スケール)")
print("="*80)

# 主要カテゴリーのみを抽出
main_categories = ['Gaming', 'Music', 'Entertainment', 'Film & Animation', 
                   'People & Blogs', 'Sports']
main_df = df[df['category'].isin(main_categories)]

fig, axes = plt.subplots(1, 3, figsize=(20, 6))
fig.suptitle('動画の長さ別 カテゴリー間比較 (バイオリンプロット)', 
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
    
    plot_data = duration_df[duration_df['category'].isin(valid_cats)]
    
    # バイオリンプロット
    parts = ax.violinplot(
        [plot_data[plot_data['category'] == cat]['viewCount'].values 
         for cat in valid_cats],
        positions=range(len(valid_cats)),
        widths=0.6,
        showmeans=True,
        showmedians=True,
        showextrema=True
    )
    
    # 色設定
    colors = sns.color_palette("Set2", len(valid_cats))
    for i, pc in enumerate(parts['bodies']):
        pc.set_facecolor(colors[i])
        pc.set_alpha(0.7)
    
    # 対数スケール
    ax.set_yscale('log')
    ax.set_xticks(range(len(valid_cats)))
    ax.set_xticklabels(valid_cats, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('再生回数 (対数スケール)', fontsize=11)
    ax.set_title(f'{duration_cat}\n({len(plot_data)}件)', fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()
plt.savefig('results/duration_category_analysis/all_durations_violin_comparison.png', 
            dpi=300, bbox_inches='tight')
print("保存しました: results/duration_category_analysis/all_durations_violin_comparison.png")

print("\n" + "="*80)
print("分析完了!")
print("="*80)
print("生成されたグラフ:")
print("  - 各動画長さ別のバイオリンプロット (3個)")
print("  - 全動画長さ比較プロット (1個)")
print("  合計: 4個")
print("\n統計検定の解釈:")
print("  - p < 0.05: カテゴリー間に統計的に有意な差がある")
print("  - p >= 0.05: カテゴリー間に統計的に有意な差はない")
print("  - 95%信頼区間: 平均値の信頼できる範囲")
