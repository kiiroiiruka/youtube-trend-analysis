"""
仮説1：P値の大きさを比較する棒グラフ
各カテゴリーの相関の有意性を視覚的に示す
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

# 仮説1のデータを読み込み
df = pd.read_csv('results/hypothesis1_pvalue_results.csv')

# P値でソート（大きい順）
df_sorted = df.sort_values('pearson_p', ascending=False)

print("仮説1のP値ランキング（大きい順）")
print("=" * 70)
for i, (_, row) in enumerate(df_sorted.iterrows(), 1):
    p_val = row['pearson_p']
    if p_val < 0.001:
        p_str = "< 0.001"
    else:
        p_str = f"{p_val:.6f}"
    print(f"{i}位 {row['category']:<20} P値={p_str:>15} | r={row['pearson_r']:>7.3f}")

# ==========================================
# グラフ1：P値の直接比較（縦棒グラフ）
# ==========================================
fig, axes = plt.subplots(2, 1, figsize=(14, 12))

# グラフ1-1：P値の棒グラフ（縦）
ax1 = axes[0]

# 色分け：すべてp<0.01なので同じ色（Sports は p=0.003で少し大きい）
colors = []
for p_val in df_sorted['pearson_p']:
    if p_val < 0.001:
        colors.append('#2E86AB')  # 濃い青：非常に有意
    elif p_val < 0.01:
        colors.append('#A23B72')  # 紫：有意
    else:
        colors.append('#F18F01')  # オレンジ：有意

bars = ax1.bar(range(len(df_sorted)), df_sorted['pearson_p'], color=colors, 
               edgecolor='black', linewidth=2)

ax1.set_xticks(range(len(df_sorted)))
ax1.set_xticklabels(df_sorted['category'], fontsize=12, fontweight='bold')
ax1.set_ylabel('P値', fontsize=13, fontweight='bold')
ax1.set_title('【仮説1】各カテゴリーのP値比較\n（すべてp<0.01で統計的に有意）', 
              fontsize=15, fontweight='bold', pad=20)

# 有意水準ラインを複数表示
ax1.axhline(y=0.05, color='orange', linestyle='--', linewidth=1.5, label='p=0.05', alpha=0.7)
ax1.axhline(y=0.01, color='purple', linestyle='--', linewidth=1.5, label='p=0.01', alpha=0.7)
ax1.axhline(y=0.001, color='blue', linestyle='--', linewidth=1.5, label='p=0.001', alpha=0.7)

# P値をラベルとして表示
for i, (_, row) in enumerate(df_sorted.iterrows()):
    p_val = row['pearson_p']
    if p_val < 0.001:
        label = f'p < 0.001\n(***)'
    elif p_val < 0.01:
        label = f'p = {p_val:.3f}\n(**)'
    else:
        label = f'p = {p_val:.3f}\n(*)'
    ax1.text(i, p_val + 0.0002, label, ha='center', va='bottom', 
             fontsize=10, fontweight='bold')

ax1.set_ylim(0, 0.008)
ax1.grid(axis='y', alpha=0.3)
ax1.legend(fontsize=11, loc='upper right')

# ==========================================
# グラフ1-2：相関係数とP値の関係（散布図）
# ==========================================
ax2 = axes[1]

colors_scatter = []
for p_val in df_sorted['pearson_p']:
    if p_val < 0.001:
        colors_scatter.append('#2E86AB')  # 濃い青
    elif p_val < 0.01:
        colors_scatter.append('#A23B72')  # 紫
    else:
        colors_scatter.append('#F18F01')  # オレンジ

for i, (_, row) in enumerate(df_sorted.iterrows()):
    ax2.scatter(row['pearson_r'], row['pearson_p'], s=600, 
               color=colors_scatter[i], edgecolor='black', linewidth=2, zorder=3)
    # カテゴリー名をラベルとして表示
    ax2.text(row['pearson_r'], row['pearson_p'] + 0.0003, row['category'], 
            ha='center', va='bottom', fontsize=10, fontweight='bold')

ax2.axhline(y=0.05, color='orange', linestyle='--', linewidth=1.5, label='p=0.05', alpha=0.7)
ax2.axhline(y=0.01, color='purple', linestyle='--', linewidth=1.5, label='p=0.01', alpha=0.7)
ax2.axhline(y=0.001, color='blue', linestyle='--', linewidth=1.5, label='p=0.001', alpha=0.7)

ax2.set_xlabel('相関係数（両対数）\n負が大きいほど短い動画が有利', fontsize=12, fontweight='bold')
ax2.set_ylabel('P値', fontsize=13, fontweight='bold')
ax2.set_title('【仮説1】相関係数とP値の関係\n（青=p<0.001最も有意, 紫=p<0.01, オレンジ=p<0.05）', 
              fontsize=14, fontweight='bold', pad=20)

ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=11, loc='upper right')
ax2.set_ylim(-0.0002, 0.008)

plt.tight_layout()
plt.savefig('results/hypothesis1_pvalue_comparison.png', 
            dpi=300, bbox_inches='tight')
print("\n✓ グラフを保存しました: hypothesis1_pvalue_comparison.png")
plt.close()

# ==========================================
# グラフ2：シンプル比較版（横棒グラフ）
# ==========================================
fig, ax = plt.subplots(figsize=(12, 8))

# P値でソート（小さい順）← 有意性が強い順
df_sorted2 = df.sort_values('pearson_p', ascending=True)

colors2 = []
for p_val in df_sorted2['pearson_p']:
    if p_val < 0.001:
        colors2.append('#2E86AB')  # 濃い青
    elif p_val < 0.01:
        colors2.append('#A23B72')  # 紫
    else:
        colors2.append('#F18F01')  # オレンジ

bars = ax.barh(range(len(df_sorted2)), df_sorted2['pearson_p'], 
               color=colors2, edgecolor='black', linewidth=2)

ax.set_yticks(range(len(df_sorted2)))
ax.set_yticklabels(df_sorted2['category'], fontsize=12, fontweight='bold')
ax.set_xlabel('P値 [小さいほど有意]', fontsize=13, fontweight='bold')
ax.set_title('【仮説1】各カテゴリーのP値ランキング\n（すべてp<0.01で非常に有意）', 
             fontsize=15, fontweight='bold', pad=20)

# 有意水準ライン
ax.axvline(x=0.05, color='orange', linestyle='--', linewidth=2, label='p=0.05', alpha=0.8)
ax.axvline(x=0.01, color='purple', linestyle='--', linewidth=2, label='p=0.01', alpha=0.8)
ax.axvline(x=0.001, color='blue', linestyle='--', linewidth=2, label='p=0.001', alpha=0.8)

# P値をラベルとして表示
for i, (_, row) in enumerate(df_sorted2.iterrows()):
    p_val = row['pearson_p']
    if p_val < 0.001:
        label = f'p < 0.001 ***'
    elif p_val < 0.01:
        label = f'p = {p_val:.3f} **'
    else:
        label = f'p = {p_val:.3f} *'
    ax.text(p_val + 0.0002, i, label, va='center', fontsize=11, fontweight='bold')

ax.set_xlim(0, 0.008)
ax.grid(axis='x', alpha=0.3)
ax.legend(fontsize=12, loc='lower right')

plt.tight_layout()
plt.savefig('results/hypothesis1_pvalue_simple_comparison.png', 
            dpi=300, bbox_inches='tight')
print("✓ グラフを保存しました: hypothesis1_pvalue_simple_comparison.png")
plt.close()

# ==========================================
# グラフ3：仮説1と仮説2のP値を並べて比較
# ==========================================
df2 = pd.read_csv('results/hypothesis2_pvalue_results.csv')

fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# 左：仮説1のP値
ax_left = axes[0]
df1_sorted = df.sort_values('pearson_p', ascending=True)

colors1 = ['#2E86AB' if p < 0.001 else '#A23B72' if p < 0.01 else '#F18F01' 
           for p in df1_sorted['pearson_p']]

ax_left.barh(range(len(df1_sorted)), df1_sorted['pearson_p'], 
             color=colors1, edgecolor='black', linewidth=1.5)
ax_left.set_yticks(range(len(df1_sorted)))
ax_left.set_yticklabels(df1_sorted['category'], fontsize=11, fontweight='bold')
ax_left.set_xlabel('P値', fontsize=12, fontweight='bold')
ax_left.set_title('【仮説1】動画長さ vs 再生回数\n（すべてp<0.01で有意）', 
                  fontsize=13, fontweight='bold')
ax_left.axvline(x=0.05, color='red', linestyle='--', linewidth=1.5, alpha=0.7)
ax_left.grid(axis='x', alpha=0.3)
ax_left.set_xlim(0, 0.008)

# 右：仮説2のP値
ax_right = axes[1]
df2_sorted = df2.sort_values('pearson_p', ascending=True)

colors2 = ['#3498DB' if p < 0.05 else '#E74C3C' for p in df2_sorted['pearson_p']]

ax_right.barh(range(len(df2_sorted)), df2_sorted['pearson_p'], 
              color=colors2, edgecolor='black', linewidth=1.5)
ax_right.set_yticks(range(len(df2_sorted)))
ax_right.set_yticklabels(df2_sorted['category'], fontsize=11, fontweight='bold')
ax_right.set_xlabel('P値', fontsize=12, fontweight='bold')
ax_right.set_title('【仮説2】登録者数 vs 再生回数\n（People & Blogsのみ有意でない）', 
                   fontsize=13, fontweight='bold')
ax_right.axvline(x=0.05, color='red', linestyle='--', linewidth=2, label='有意水準(p=0.05)', alpha=0.8)
ax_right.grid(axis='x', alpha=0.3)
ax_right.set_xlim(0, 0.12)
ax_right.legend(fontsize=10)

plt.suptitle('仮説1・仮説2 P値比較（左：すべて有意, 右：1つだけ有意でない）', 
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('results/hypothesis12_pvalue_comparison.png', 
            dpi=300, bbox_inches='tight')
print("✓ グラフを保存しました: hypothesis12_pvalue_comparison.png")
plt.close()

print("\n" + "=" * 70)
print("【仮説1のP値の解釈】")
print("=" * 70)
print("• Entertainment: p < 0.001 (最も強い証拠)")
print("• Music:         p < 0.001")
print("• People & Blogs: p < 0.001")
print("• Gaming:        p < 0.001")
print("• Film & Anim.:  p < 0.001")
print("• Sports:        p = 0.003 (最も弱いが有意)")
print("\n→ すべてp<0.01で統計的に非常に有意！")
print("→ 「短い動画ほど再生数が高い」傾向は本当")
print("=" * 70)
