"""
カテゴリー別の中央値統計を計算
平均値だけでなく中央値も表示することで、外れ値の影響を考慮
"""

import pandas as pd

def calculate_category_stats():
    # データ読み込み
    print("データを読み込んでいます...")
    df = pd.read_csv('results/analyzed_data.csv')
    print(f"合計 {len(df)} 件のデータを読み込みました\n")
    
    # カテゴリー別の統計を計算
    category_stats = df.groupby('category')['view_count'].agg([
        ('mean', 'mean'),
        ('median', 'median'),
        ('count', 'count')
    ]).sort_values('mean', ascending=False)
    
    print("="*80)
    print("カテゴリー別統計（平均値と中央値）")
    print("="*80)
    print()
    
    # 全カテゴリーの統計を表示
    print(f"{'順位':<4} {'カテゴリー':<25} {'平均再生回数':>15} {'中央値':>15} {'動画数':>8}")
    print("-"*80)
    
    for i, (category, row) in enumerate(category_stats.iterrows(), 1):
        mean_val = int(row['mean'])
        median_val = int(row['median'])
        count_val = int(row['count'])
        
        # 平均と中央値の差が大きい場合は警告マーク
        ratio = mean_val / median_val if median_val > 0 else 0
        warning = " ⚠️" if ratio > 3 else ""
        
        print(f"{i:<4} {category:<25} {mean_val:>15,}回 {median_val:>15,}回 {count_val:>8}件{warning}")
    
    print()
    print("⚠️: 平均値が中央値の3倍以上 → 外れ値（バズった動画）の影響が大きい")
    print()
    
    # Top 5を詳しく表示
    print("="*80)
    print("Top 5カテゴリーの詳細")
    print("="*80)
    print()
    
    top5 = category_stats.head(5)
    
    for i, (category, row) in enumerate(top5.iterrows(), 1):
        mean_val = int(row['mean'])
        median_val = int(row['median'])
        count_val = int(row['count'])
        
        print(f"\n【{i}位】{category}")
        print(f"  動画数: {count_val}件")
        print(f"  平均再生回数: {mean_val:,}回")
        print(f"  中央値: {median_val:,}回")
        print(f"  平均/中央値の比率: {mean_val/median_val:.2f}倍")
        
        if mean_val > median_val * 2:
            print(f"  → 平均値が中央値の{mean_val/median_val:.1f}倍。一部の動画が極端に伸びている")
        elif count_val < 10:
            print(f"  → サンプル数が少ない（{count_val}件）ため、信頼性は限定的")
        else:
            print(f"  → 平均値と中央値が近く、安定した傾向")
    
    # Musicカテゴリーの詳細
    music_stats = category_stats.loc['Music']
    print(f"\n\n【参考】Musicカテゴリーの統計")
    print(f"  動画数: {int(music_stats['count'])}件")
    print(f"  平均再生回数: {int(music_stats['mean']):,}回")
    print(f"  中央値: {int(music_stats['median']):,}回")
    print(f"  順位: {list(category_stats.index).index('Music') + 1}位")
    
    print("\n" + "="*80)
    
    return category_stats

if __name__ == '__main__':
    stats = calculate_category_stats()
