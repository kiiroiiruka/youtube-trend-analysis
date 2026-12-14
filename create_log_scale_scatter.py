import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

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

# データ読み込み
print("データを読み込んでいます...")
df = pd.read_csv('results/analyzed_data.csv')

# 動画数が多い上位6カテゴリーを取得
category_counts = df['category'].value_counts()
top_6_categories = category_counts.head(6).index.tolist()

print(f"対象カテゴリー: {top_6_categories}")
print(f"グラフを作成中...")

# 2行3列のサブプロット
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

for idx, category in enumerate(top_6_categories):
    ax = axes[idx]
    category_df = df[df['category'] == category].copy()
    
    # 0の値を除外(対数スケールでは0は表示できない)
    category_df = category_df[(category_df['duration_minutes'] > 0) & (category_df['view_count'] > 0)]
    
    if len(category_df) < 2:
        ax.text(0.5, 0.5, f'{category}\nデータ不足',
               ha='center', va='center', fontsize=12)
        ax.set_xticks([])
        ax.set_yticks([])
        continue
    
    # 散布図(両対数スケール)
    ax.scatter(category_df['duration_minutes'], category_df['view_count'],
              alpha=0.5, s=60, color='#4ECDC4', edgecolors='black', linewidth=0.3)
    
    # 対数スケールを設定
    ax.set_xscale('log')
    ax.set_yscale('log')
    
    # トレンドライン(両対数スケール用)
    log_duration = np.log10(category_df['duration_minutes'])
    log_views = np.log10(category_df['view_count'])
    
    # 線形回帰(対数スケール上で)
    z = np.polyfit(log_duration, log_views, 1)
    p = np.poly1d(z)
    
    x_trend = np.logspace(np.log10(category_df['duration_minutes'].min()), 
                          np.log10(category_df['duration_minutes'].max()), 100)
    y_trend = 10 ** p(np.log10(x_trend))
    
    # トレンドラインを太くしてはっきり表示
    ax.plot(x_trend, y_trend, "r-", linewidth=3.5, alpha=0.9, label=f'傾き: {z[0]:.2f}')
    
    # 相関係数(元のデータで計算)
    correlation = category_df['duration_minutes'].corr(category_df['view_count'])
    
    # スピアマン相関係数も計算
    spearman_corr, p_value = stats.spearmanr(category_df['duration_minutes'], 
                                              category_df['view_count'])
    
    # タイトルに情報を含める
    ax.set_title(f'{category}\n相関係数: {correlation:.3f} | 傾き: {z[0]:.2f}\n動画数: {len(category_df)}件',
                fontsize=11, fontweight='bold')
    
    ax.set_xlabel('動画の長さ (分) [対数スケール]', fontsize=10)
    ax.set_ylabel('再生回数 [対数スケール]', fontsize=10)
    ax.grid(True, alpha=0.3, which='both')
    ax.legend(loc='best', fontsize=9)

plt.suptitle('主要6カテゴリーの動画の長さと再生回数の関係(両対数グラフ)', 
             fontsize=16, fontweight='bold', y=0.995)
plt.tight_layout()
plt.savefig('results/duration_category_analysis/top6_categories_log_scale_scatter.png', 
            dpi=300, bbox_inches='tight')
print("保存しました: results/duration_category_analysis/top6_categories_log_scale_scatter.png")

plt.close()

# 統計情報も表示
print("\n" + "="*100)
print("各カテゴリーの統計情報(両対数グラフ用)")
print("="*100)

for category in top_6_categories:
    category_df = df[df['category'] == category].copy()
    category_df = category_df[(category_df['duration_minutes'] > 0) & (category_df['view_count'] > 0)]
    
    if len(category_df) >= 2:
        corr = category_df['duration_minutes'].corr(category_df['view_count'])
        spearman_corr, _ = stats.spearmanr(category_df['duration_minutes'], 
                                          category_df['view_count'])
        
        print(f"\n【{category}】")
        print(f"  動画数: {len(category_df)}件")
        print(f"  ピアソン相関係数: {corr:.3f}")
        print(f"  スピアマン相関係数: {spearman_corr:.3f}")
        print(f"  動画長さ範囲: {category_df['duration_minutes'].min():.1f}分 ~ {category_df['duration_minutes'].max():.1f}分")
        print(f"  再生回数範囲: {int(category_df['view_count'].min()):,}回 ~ {int(category_df['view_count'].max()):,}回")

print("\n" + "="*100)
print("グラフ作成完了!")
print("="*100)
