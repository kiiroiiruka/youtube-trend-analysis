import pandas as pd

print("=" * 80)
print("仮説1: 動画長さと再生回数の相関 - P値詳細")
print("=" * 80)

df1 = pd.read_csv('results/hypothesis1_pvalue_results.csv')
df1_sorted = df1.sort_values('pearson_p')

print(f"{'カテゴリー':<20} {'N':<8} {'相関係数':<12} {'P値':<20} {'P値（小数）':<15}")
print("-" * 80)
for _, row in df1_sorted.iterrows():
    p_val = row['pearson_p']
    if p_val < 0.001:
        p_str = "< 0.001"
    else:
        p_str = f"{p_val:.6f}"
    print(f"{row['category']:<20} {row['n']:<8} {row['pearson_r']:<12.4f} {p_str:<20} {p_val:.2e}")

print("\n" + "=" * 80)
print("仮説2: 登録者数と再生回数の相関 - P値詳細")
print("=" * 80)

df2 = pd.read_csv('results/hypothesis2_pvalue_results.csv')
df2_sorted = df2.sort_values('pearson_p')

print(f"{'カテゴリー':<20} {'N':<8} {'相関係数':<12} {'P値':<20} {'P値（小数）':<15}")
print("-" * 80)
for _, row in df2_sorted.iterrows():
    p_val = row['pearson_p']
    if p_val < 0.001:
        p_str = "< 0.001"
    else:
        p_str = f"{p_val:.6f}"
    print(f"{row['category']:<20} {row['n']:<8} {row['pearson_r']:<12.4f} {p_str:<20} {p_val:.2e}")
