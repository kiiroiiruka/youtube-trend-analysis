"""
Gamingカテゴリーを除外した全体分析
正の相関を持つGamingを除外することで、より明確な傾向を見る
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォントの設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

def create_duration_analysis_comparison(df):
    """
    全体とGaming除外の比較グラフを作成
    """
    fig = plt.figure(figsize=(20, 14))
    
    # カテゴリーの順序を定義
    duration_order = ['0-5分', '5-10分', '10-15分', '15-20分', '20分以上']
    
    # ==================== 元の全体分析 ====================
    # サブプロット1: 全体の散布図 + トレンドライン
    plt.subplot(3, 3, 1)
    plt.scatter(df['duration_minutes'], df['view_count'], alpha=0.4, s=40,
                color='#4ECDC4', edgecolors='black', linewidth=0.5)

    # 対数変換したデータで線形回帰
    log_duration = np.log10(df['duration_minutes'])
    log_views = np.log10(df['view_count'])
    z = np.polyfit(log_duration, log_views, 1)
    p = np.poly1d(z)

    x_trend = np.logspace(np.log10(df['duration_minutes'].min()),
                          np.log10(df['duration_minutes'].max()), 100)
    y_trend = 10 ** p(np.log10(x_trend))
    plt.plot(x_trend, y_trend, "r--", linewidth=2.5,
             label=f'トレンドライン (傾き: {z[0]:.2f})')

    correlation = log_duration.corr(log_views)
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('動画の長さ (分) [対数スケール]', fontsize=11)
    plt.ylabel('再生回数 [対数スケール]', fontsize=11)
    plt.title(f'【全カテゴリー】動画の長さと再生回数 (両対数)\n相関係数: {correlation:.3f} (N={len(df)}件)',
              fontsize=12, fontweight='bold')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3, which='both')
    
    # サブプロット2: 全体の動画数
    plt.subplot(3, 3, 2)
    duration_stats = df.groupby('duration_category')['view_count'].agg(['mean', 'count', 'sum'])
    duration_stats = duration_stats.reindex(duration_order)
    
    colors_duration = ['#FF6B6B', '#FFA07A', '#FFD700', '#98D8C8', '#6C5CE7']
    bars1 = plt.bar(range(len(duration_stats)), duration_stats['count'], color=colors_duration)
    plt.xticks(range(len(duration_stats)), duration_order, rotation=45)
    plt.ylabel('動画数', fontsize=11)
    plt.title('【全カテゴリー】動画の長さ別の動画数', fontsize=12, fontweight='bold')
    for i, (idx, row) in enumerate(duration_stats.iterrows()):
        plt.text(i, row['count'], f"{int(row['count'])}",
                ha='center', va='bottom', fontsize=9)
    plt.grid(axis='y', alpha=0.3)
    
    # サブプロット3: 全体の平均再生回数
    plt.subplot(3, 3, 3)
    bars2 = plt.bar(range(len(duration_stats)), duration_stats['mean'], color=colors_duration)
    plt.xticks(range(len(duration_stats)), duration_order, rotation=45)
    plt.ylabel('平均再生回数', fontsize=11)
    plt.title('【全カテゴリー】動画の長さ別の平均再生回数', fontsize=12, fontweight='bold')
    for i, (idx, row) in enumerate(duration_stats.iterrows()):
        plt.text(i, row['mean'], f"{int(row['mean']):,}",
                ha='center', va='bottom', fontsize=8)
    plt.grid(axis='y', alpha=0.3)
    
    # ==================== Gaming除外分析 ====================
    df_no_gaming = df[df['category'] != 'Gaming'].copy()
    
    # サブプロット4: Gaming除外の散布図 + トレンドライン
    plt.subplot(3, 3, 4)
    plt.scatter(df_no_gaming['duration_minutes'], df_no_gaming['view_count'],
                alpha=0.5, s=40, color='#E74C3C', edgecolors='black', linewidth=0.5)

    # 対数変換したデータで線形回帰
    log_duration_ng = np.log10(df_no_gaming['duration_minutes'])
    log_views_ng = np.log10(df_no_gaming['view_count'])
    z_no_gaming = np.polyfit(log_duration_ng, log_views_ng, 1)
    p_no_gaming = np.poly1d(z_no_gaming)

    x_trend_no_gaming = np.logspace(np.log10(df_no_gaming['duration_minutes'].min()),
                                     np.log10(df_no_gaming['duration_minutes'].max()), 100)
    y_trend_no_gaming = 10 ** p_no_gaming(np.log10(x_trend_no_gaming))
    plt.plot(x_trend_no_gaming, y_trend_no_gaming, "b--", linewidth=2.5,
             label=f'トレンドライン (傾き: {z_no_gaming[0]:.2f})')

    correlation_no_gaming = log_duration_ng.corr(log_views_ng)
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('動画の長さ (分) [対数スケール]', fontsize=11)
    plt.ylabel('再生回数 [対数スケール]', fontsize=11)
    plt.title(f'【Gaming除外】動画の長さと再生回数 (両対数)\n相関係数: {correlation_no_gaming:.3f} (N={len(df_no_gaming)}件)',
              fontsize=12, fontweight='bold', color='#E74C3C')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3, which='both')
    
    # サブプロット5: Gaming除外の動画数
    plt.subplot(3, 3, 5)
    duration_stats_no_gaming = df_no_gaming.groupby('duration_category')['view_count'].agg(['mean', 'count', 'sum'])
    duration_stats_no_gaming = duration_stats_no_gaming.reindex(duration_order)
    
    bars3 = plt.bar(range(len(duration_stats_no_gaming)), duration_stats_no_gaming['count'], 
                    color=colors_duration)
    plt.xticks(range(len(duration_stats_no_gaming)), duration_order, rotation=45)
    plt.ylabel('動画数', fontsize=11)
    plt.title('【Gaming除外】動画の長さ別の動画数', fontsize=12, fontweight='bold', color='#E74C3C')
    for i, (idx, row) in enumerate(duration_stats_no_gaming.iterrows()):
        plt.text(i, row['count'], f"{int(row['count'])}",
                ha='center', va='bottom', fontsize=9)
    plt.grid(axis='y', alpha=0.3)
    
    # サブプロット6: Gaming除外の平均再生回数
    plt.subplot(3, 3, 6)
    bars4 = plt.bar(range(len(duration_stats_no_gaming)), duration_stats_no_gaming['mean'], 
                    color=colors_duration)
    plt.xticks(range(len(duration_stats_no_gaming)), duration_order, rotation=45)
    plt.ylabel('平均再生回数', fontsize=11)
    plt.title('【Gaming除外】動画の長さ別の平均再生回数', fontsize=12, fontweight='bold', color='#E74C3C')
    for i, (idx, row) in enumerate(duration_stats_no_gaming.iterrows()):
        plt.text(i, row['mean'], f"{int(row['mean']):,}",
                ha='center', va='bottom', fontsize=8)
    plt.grid(axis='y', alpha=0.3)
    
    # ==================== 比較統計 ====================
    # サブプロット7: カテゴリー別相関係数
    plt.subplot(3, 3, 7)
    
    categories_to_show = ['Gaming', 'Music', 'Entertainment', 'People & Blogs', 
                          'Film & Animation', 'Sports']
    category_correlations = {}
    
    for category in categories_to_show:
        cat_df = df[df['category'] == category]
        if len(cat_df) >= 2:
            corr = cat_df['duration_minutes'].corr(cat_df['view_count'])
            category_correlations[category] = corr
    
    sorted_cats = sorted(category_correlations.items(), key=lambda x: x[1], reverse=True)
    cat_names = [c[0] for c in sorted_cats]
    cat_corrs = [c[1] for c in sorted_cats]
    
    colors = ['#2ecc71' if c > 0 else '#e74c3c' for c in cat_corrs]
    colors[cat_names.index('Gaming')] = '#f39c12'  # Gamingを強調
    
    bars5 = plt.barh(range(len(cat_names)), cat_corrs, color=colors)
    plt.yticks(range(len(cat_names)), cat_names, fontsize=10)
    plt.xlabel('相関係数', fontsize=11)
    plt.title('カテゴリー別の相関係数\n（Gaming=正の相関）', fontsize=12, fontweight='bold')
    plt.axvline(x=0, color='black', linestyle='-', linewidth=1)
    plt.grid(axis='x', alpha=0.3)
    
    for i, (name, corr) in enumerate(sorted_cats):
        plt.text(corr, i, f' {corr:.3f}', va='center', fontsize=9)
    
    # サブプロット8: 相関係数の比較
    plt.subplot(3, 3, 8)
    comparison_data = {
        '全カテゴリー': correlation,
        'Gaming除外': correlation_no_gaming
    }
    
    bars6 = plt.bar(range(len(comparison_data)), comparison_data.values(), 
                    color=['#4ECDC4', '#E74C3C'], alpha=0.8, edgecolor='black', linewidth=2)
    plt.xticks(range(len(comparison_data)), comparison_data.keys(), fontsize=11)
    plt.ylabel('相関係数', fontsize=11)
    plt.title('相関係数の変化\n（Gamingの影響）', fontsize=12, fontweight='bold')
    plt.axhline(y=0, color='black', linestyle='-', linewidth=1)
    plt.grid(axis='y', alpha=0.3)
    
    for i, (label, value) in enumerate(comparison_data.items()):
        plt.text(i, value, f'{value:.3f}', ha='center', 
                va='bottom' if value > 0 else 'top', fontsize=11, fontweight='bold')
    
    # 変化量を表示
    change = correlation_no_gaming - correlation
    plt.text(0.5, min(comparison_data.values()) * 0.5, 
            f'変化: {change:+.3f}\n({abs(change/correlation)*100:.1f}%変化)',
            ha='center', fontsize=10, bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5))
    
    # サブプロット9: 統計サマリー
    ax9 = plt.subplot(3, 3, 9)
    ax9.axis('off')
    
    summary_text = f"""
【分析結果サマリー】

▼全カテゴリー
• 動画数: {len(df):,}件
• 相関係数: {correlation:.3f}
• 傾き: {z[0]:.1f}

▼Gaming除外
• 動画数: {len(df_no_gaming):,}件
• 相関係数: {correlation_no_gaming:.3f}
• 傾き: {z_no_gaming[0]:.1f}

▼Gaming単体
• 動画数: {len(df[df['category']=='Gaming']):,}件
• 相関係数: {category_correlations.get('Gaming', 0):.3f}

【結論】
Gamingは唯一正の相関を持つ
カテゴリー。これを除外すると
全体の負の相関が{abs(change/correlation)*100:.1f}%
強まり、より明確な傾向が
見られる。
    """
    
    ax9.text(0.1, 0.9, summary_text, fontsize=11, verticalalignment='top',
            family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.suptitle('Gaming除外による全体相関の変化分析', 
                fontsize=16, fontweight='bold', y=0.98)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig('results/hypothesis1_no_gaming_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ グラフを保存しました: results/hypothesis1_no_gaming_comparison.png")
    
    return correlation, correlation_no_gaming, category_correlations

def main():
    print("データを読み込んでいます...")
    df = pd.read_csv('results/analyzed_data.csv')
    print(f"合計 {len(df)} 件のデータを読み込みました")
    
    print("\nGaming除外分析を実行中...")
    corr_all, corr_no_gaming, cat_corrs = create_duration_analysis_comparison(df)
    
    print("\n" + "="*80)
    print("分析結果")
    print("="*80)
    print(f"\n全カテゴリーの相関係数: {corr_all:.3f}")
    print(f"Gaming除外の相関係数: {corr_no_gaming:.3f}")
    print(f"変化量: {corr_no_gaming - corr_all:+.3f} ({abs((corr_no_gaming - corr_all)/corr_all)*100:.1f}%変化)")
    
    print("\n【カテゴリー別相関係数】")
    for cat, corr in sorted(cat_corrs.items(), key=lambda x: x[1], reverse=True):
        direction = "正" if corr > 0 else "負"
        print(f"  {cat}: {corr:.3f} ({direction}の相関)")
    
    print("\n" + "="*80)
    print("完了！")

if __name__ == '__main__':
    main()
