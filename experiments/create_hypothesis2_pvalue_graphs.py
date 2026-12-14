"""
仮説2：P値の大きさを比較する棒グラフ
People & Blogsの特異性を視覚的に示す
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

# 仮説2のデータを読み込み
df = pd.read_csv('results/hypothesis2_pvalue_results.csv')

# P値でソート（大きい順）
df_sorted = df.sort_values('pearson_p', ascending=False)

print("仮説2のP値ランキング（大きい順）")
print("=" * 60)
for i, (_, row) in enumerate(df_sorted.iterrows(), 1):
    p_val = row['pearson_p']
    if p_val < 0.001:
        p_str = "< 0.001"
    else:
        p_str = f"{p_val:.4f}"
    print(f"{i}位 {row['category']:<20} P値={p_str:>10}")

# ==========================================
# グラフ1：P値の直接比較（通常スケール）
# ==========================================
fig, axes = plt.subplots(2, 1, figsize=(14, 12))

# グラフ1-1：P値の棒グラフ（通常スケール）
ax1 = axes[0]

# 色分け：People & Blogsは特別な色
colors = []
for cat in df_sorted['category']:
    if cat == 'People & Blogs':
        colors.append('#E74C3C')  # 赤：有意でない
    else:
        colors.append('#3498DB')  # 青：有意

bars = ax1.bar(range(len(df_sorted)), df_sorted['pearson_p'], color=colors, 
               edgecolor='black', linewidth=2)

ax1.set_xticks(range(len(df_sorted)))
ax1.set_xticklabels(df_sorted['category'], fontsize=12, fontweight='bold')
ax1.set_ylabel('P値', fontsize=13, fontweight='bold')
ax1.set_title('【仮説2】各カテゴリーのP値比較\n（青=p<0.001有意, 赤=p=0.104有意でない）', 
              fontsize=15, fontweight='bold', pad=20)

# 有意水準ライン（p=0.05）
ax1.axhline(y=0.05, color='red', linestyle='--', linewidth=2.5, label='有意水準（p=0.05）', alpha=0.8)

# P値をラベルとして表示
for i, (_, row) in enumerate(df_sorted.iterrows()):
    p_val = row['pearson_p']
    if p_val < 0.001:
        label = 'p < 0.001\n(***)'
    else:
        label = f'p = {p_val:.3f}\n(n.s.)'
    ax1.text(i, p_val + 0.005, label, ha='center', va='bottom', 
             fontsize=11, fontweight='bold')

ax1.set_ylim(0, 0.12)
ax1.grid(axis='y', alpha=0.3)
ax1.legend(fontsize=12, loc='upper left')

# ==========================================
# グラフ1-2：相関係数とP値の関係（散布図）
# ==========================================
ax2 = axes[1]

colors_scatter = []
for cat in df_sorted['category']:
    if cat == 'People & Blogs':
        colors_scatter.append('#E74C3C')
    else:
        colors_scatter.append('#3498DB')

for i, (_, row) in enumerate(df_sorted.iterrows()):
    ax2.scatter(row['pearson_r'], row['pearson_p'], s=500, 
               color=colors_scatter[i], edgecolor='black', linewidth=2, zorder=3)
    # カテゴリー名をラベルとして表示
    ax2.text(row['pearson_r'], row['pearson_p'] + 0.006, row['category'], 
            ha='center', va='bottom', fontsize=10, fontweight='bold')

ax2.axhline(y=0.05, color='red', linestyle='--', linewidth=2.5, label='有意水準（p=0.05）', alpha=0.8)
ax2.set_xlabel('相関係数', fontsize=13, fontweight='bold')
ax2.set_ylabel('P値', fontsize=13, fontweight='bold')
ax2.set_title('【仮説2】相関係数とP値の関係\n（右上：知名度依存が高く有意, 左上：知名度依存が低く有意, 左下：知名度依存が低く有意でない）', 
              fontsize=14, fontweight='bold', pad=20)

ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=12, loc='upper left')
ax2.set_ylim(-0.01, 0.12)

plt.tight_layout()
plt.savefig('results/hypothesis2_pvalue_comparison.png', 
            dpi=300, bbox_inches='tight')
print("\n✓ グラフを保存しました: hypothesis2_pvalue_comparison.png")
plt.close()

# ==========================================
# グラフ2：シンプル比較版（横棒グラフ）
# ==========================================
fig, ax = plt.subplots(figsize=(12, 8))

# P値でソート（大きい順）
df_sorted2 = df.sort_values('pearson_p', ascending=True)

colors2 = []
for cat in df_sorted2['category']:
    if cat == 'People & Blogs':
        colors2.append('#E74C3C')
    else:
        colors2.append('#3498DB')

bars = ax.barh(range(len(df_sorted2)), df_sorted2['pearson_p'], 
               color=colors2, edgecolor='black', linewidth=2)

ax.set_yticks(range(len(df_sorted2)))
ax.set_yticklabels(df_sorted2['category'], fontsize=12, fontweight='bold')
ax.set_xlabel('P値 [大きいほど有意でない]', fontsize=13, fontweight='bold')
ax.set_title('【仮説2】各カテゴリーのP値ランキング\n有意水準（p=0.05）を超えるのはPeople & Blogsだけ', 
             fontsize=15, fontweight='bold', pad=20)

# 有意水準ライン
ax.axvline(x=0.05, color='red', linestyle='--', linewidth=2.5, label='有意水準（p=0.05）', alpha=0.8)

# P値をラベルとして表示
for i, (_, row) in enumerate(df_sorted2.iterrows()):
    p_val = row['pearson_p']
    if p_val < 0.001:
        label = 'p < 0.001 ***'
    else:
        label = f'p = {p_val:.3f} (n.s.)'
    ax.text(p_val + 0.003, i, label, va='center', fontsize=11, fontweight='bold')

ax.set_xlim(0, 0.12)
ax.grid(axis='x', alpha=0.3)
ax.legend(fontsize=12, loc='lower right')

plt.tight_layout()
plt.savefig('results/hypothesis2_pvalue_simple_comparison.png', 
            dpi=300, bbox_inches='tight')
print("✓ グラフを保存しました: hypothesis2_pvalue_simple_comparison.png")
plt.close()

print("\n" + "=" * 60)
print("【P値の解釈】")
print("=" * 60)
print("• p < 0.001：有意（有意水準p<0.05を満たす）")
print("• p = 0.104：有意ではない（有意水準p<0.05を超える）")
print("\nPeople & Blogsだけが有意ではない理由：")
print("→ 登録者数と再生回数の相関が弱すぎる（r=0.084）")
print("→ つまり、無名でも再生数を獲得できる可能性が高い")
