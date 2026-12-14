"""
外れ値を除去したバージョンのグラフを作成
IQR法（四分位範囲）を使って外れ値を除去
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats as scipy_stats

# 日本語フォントの設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

def remove_outliers_iqr(df, column, multiplier=1.5):
    """
    IQR法で外れ値を除去
    multiplier: IQRに掛ける係数（1.5が標準、3.0だとより緩い）
    """
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    
    lower_bound = Q1 - multiplier * IQR
    upper_bound = Q3 + multiplier * IQR
    
    # 外れ値を除いたデータ
    df_filtered = df[(df[column] >= lower_bound) & (df[column] <= upper_bound)]
    
    return df_filtered, lower_bound, upper_bound

def create_comparison_plot(df, category, ax_original, ax_filtered):
    """
    元のデータと外れ値除去後のデータを比較するプロット
    """
    category_df = df[df['category'] == category].copy()
    
    if len(category_df) < 2:
        ax_original.text(0.5, 0.5, f'{category}\nデータ不足', 
                        ha='center', va='center', fontsize=11)
        ax_filtered.text(0.5, 0.5, f'{category}\nデータ不足',
                        ha='center', va='center', fontsize=11)
        return
    
    # 元のデータでプロット
    ax_original.scatter(category_df['duration_minutes'], category_df['view_count'],
                       alpha=0.5, s=60, color='#4ECDC4', edgecolors='black', linewidth=0.5)
    
    # トレンドライン（元データ）
    if len(category_df) >= 2:
        z = np.polyfit(category_df['duration_minutes'], category_df['view_count'], 1)
        p = np.poly1d(z)
        x_trend = np.linspace(category_df['duration_minutes'].min(), 
                             category_df['duration_minutes'].max(), 100)
        ax_original.plot(x_trend, p(x_trend), "r--", linewidth=2, alpha=0.8)
        
        # 相関係数（元データ）
        corr_original = category_df['duration_minutes'].corr(category_df['view_count'])
        pearson_r, pearson_p = scipy_stats.pearsonr(category_df['duration_minutes'], 
                                                     category_df['view_count'])
        
        ax_original.set_title(
            f'{category} (元データ)\n'
            f'相関係数: {corr_original:.3f} (p={pearson_p:.4f})\n'
            f'動画数: {len(category_df)}件',
            fontsize=10, fontweight='bold'
        )
    
    ax_original.set_xlabel('動画の長さ (分)', fontsize=9)
    ax_original.set_ylabel('再生回数', fontsize=9)
    ax_original.grid(True, alpha=0.3)
    ax_original.ticklabel_format(style='plain', axis='y')
    
    # 外れ値除去（再生回数と動画長さの両方）
    df_temp, _, _ = remove_outliers_iqr(category_df, 'view_count', multiplier=1.5)
    df_filtered, _, _ = remove_outliers_iqr(df_temp, 'duration_minutes', multiplier=1.5)
    
    removed_count = len(category_df) - len(df_filtered)
    
    if len(df_filtered) < 2:
        ax_filtered.text(0.5, 0.5, 
                        f'{category}\n外れ値除去後\nデータ不足',
                        ha='center', va='center', fontsize=11)
        return
    
    # 外れ値除去後のプロット
    ax_filtered.scatter(df_filtered['duration_minutes'], df_filtered['view_count'],
                       alpha=0.6, s=60, color='#FF6B6B', edgecolors='black', linewidth=0.5)
    
    # トレンドライン（外れ値除去後）
    z_filtered = np.polyfit(df_filtered['duration_minutes'], df_filtered['view_count'], 1)
    p_filtered = np.poly1d(z_filtered)
    x_trend_filtered = np.linspace(df_filtered['duration_minutes'].min(),
                                   df_filtered['duration_minutes'].max(), 100)
    ax_filtered.plot(x_trend_filtered, p_filtered(x_trend_filtered), 
                    "b--", linewidth=2, alpha=0.8)
    
    # 相関係数（外れ値除去後）
    corr_filtered = df_filtered['duration_minutes'].corr(df_filtered['view_count'])
    pearson_r_filt, pearson_p_filt = scipy_stats.pearsonr(df_filtered['duration_minutes'],
                                                           df_filtered['view_count'])
    
    # 相関の変化を色で表現
    corr_change = abs(corr_filtered) - abs(corr_original)
    if corr_change > 0.1:
        title_color = '#e74c3c'  # 相関が強まった
    elif corr_change < -0.1:
        title_color = '#3498db'  # 相関が弱まった
    else:
        title_color = '#2ecc71'  # ほぼ変化なし
    
    ax_filtered.set_title(
        f'{category} (外れ値除去後)\n'
        f'相関係数: {corr_filtered:.3f} (p={pearson_p_filt:.4f})\n'
        f'動画数: {len(df_filtered)}件 (除去: {removed_count}件)',
        fontsize=10, fontweight='bold', color=title_color
    )
    
    ax_filtered.set_xlabel('動画の長さ (分)', fontsize=9)
    ax_filtered.set_ylabel('再生回数', fontsize=9)
    ax_filtered.grid(True, alpha=0.3)
    ax_filtered.ticklabel_format(style='plain', axis='y')

def main():
    # データ読み込み
    print("データを読み込んでいます...")
    df = pd.read_csv('results/analyzed_data.csv')
    print(f"合計 {len(df)} 件のデータを読み込みました")
    
    # 動画数が多い上位カテゴリーを取得
    category_counts = df['category'].value_counts()
    top_categories = category_counts[category_counts >= 10].index.tolist()[:6]
    
    if len(top_categories) < 6:
        top_categories = category_counts.index.tolist()[:6]
    
    print(f"\n分析対象カテゴリー: {', '.join(top_categories)}")
    
    # 2行6列のサブプロット（各カテゴリーに元データと外れ値除去後を並べる）
    fig = plt.figure(figsize=(24, 8))
    
    for idx, category in enumerate(top_categories):
        # 元データ
        ax_original = plt.subplot(2, 6, idx + 1)
        # 外れ値除去後
        ax_filtered = plt.subplot(2, 6, idx + 7)
        
        create_comparison_plot(df, category, ax_original, ax_filtered)
    
    plt.suptitle('カテゴリー別 動画長さと再生回数の相関（外れ値除去の比較）\n'
                '上段: 元データ / 下段: 外れ値除去後（IQR法, multiplier=1.5）',
                fontsize=16, fontweight='bold', y=0.98)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig('results/outlier_removed_comparison.png', dpi=300, bbox_inches='tight')
    print("\n✓ グラフを保存しました: results/outlier_removed_comparison.png")
    
    # 統計サマリーを作成
    print("\n" + "="*80)
    print("統計サマリー")
    print("="*80)
    
    for category in top_categories:
        category_df = df[df['category'] == category]
        if len(category_df) < 2:
            continue
        
        # 元の相関
        corr_original = category_df['duration_minutes'].corr(category_df['view_count'])
        
        # 外れ値除去後の相関
        df_temp, _, _ = remove_outliers_iqr(category_df, 'view_count', multiplier=1.5)
        df_filtered, _, _ = remove_outliers_iqr(df_temp, 'duration_minutes', multiplier=1.5)
        
        if len(df_filtered) >= 2:
            corr_filtered = df_filtered['duration_minutes'].corr(df_filtered['view_count'])
            removed_count = len(category_df) - len(df_filtered)
            
            print(f"\n【{category}】")
            print(f"  元データ件数: {len(category_df)}件")
            print(f"  除去された外れ値: {removed_count}件 ({removed_count/len(category_df)*100:.1f}%)")
            print(f"  元の相関係数: {corr_original:.3f}")
            print(f"  外れ値除去後の相関係数: {corr_filtered:.3f}")
            print(f"  相関係数の変化: {corr_filtered - corr_original:+.3f}")
            
            # 相関の解釈
            if corr_filtered < -0.3:
                interpretation = "→ 負の相関あり（長い動画ほど再生回数が少ない傾向）"
            elif corr_filtered > 0.3:
                interpretation = "→ 正の相関あり（長い動画ほど再生回数が多い傾向）"
            else:
                interpretation = "→ 相関なし/弱い相関（動画長さと再生回数に明確な関係なし）"
            
            print(f"  {interpretation}")
    
    print("\n" + "="*80)
    print("完了！")

if __name__ == '__main__':
    main()
