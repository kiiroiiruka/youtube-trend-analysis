# YouTube人気動画の再生数要因分析

YouTube Data API v3 で **30か国・約6,000件** の人気動画データを集め、「再生数が伸びる動画に共通する傾向はあるのか」を3つの仮説で検証したプロジェクトです。

大学の授業（情報デザイン演習II）で、3人のチームで取り組みました。私は**データ収集・集計・統計分析・可視化のコード**を担当しました。

## 使用技術

| 用途 | 技術 |
|---|---|
| データ収集 | Python, requests, YouTube Data API v3 |
| 集計・加工 | pandas, numpy |
| 統計分析 | scipy（Pearson / Spearman の相関係数、Kruskal-Wallis 検定、Mann-Whitney U 検定） |
| 可視化 | matplotlib, seaborn |
| 時刻処理 | datetime, pytz（UTC → 投稿者の現地時刻に変換） |

## 仮説と結果

### 仮説1：短い動画が有利かどうかは、カテゴリによって違う

動画の長さと再生数の関係を、カテゴリごとに両対数グラフで分析しました。

![仮説1](results/duration_category_analysis/top6_categories_log_scale_scatter.png)

- Gaming 以外のカテゴリでは、短い動画ほど再生数が多い傾向（負の相関）
- Gaming は長さとの関係がほとんど見られない（相関係数 0.012）

### 仮説2：再生数がチャンネル登録者数に左右される度合いは、カテゴリによって違う

登録者数と再生数の関係を散布図にし、Spearman の相関係数を算出しました。

![仮説2](results/duration_category_analysis/top6_categories_subscriber_scatter_with_trendline.png)

- People & Blogs は相関が最も弱く（0.295）、登録者が少なくても再生数を得やすい
- その他のカテゴリは 0.5 前後で、知名度の影響が比較的大きい

### 仮説3：夜（18〜24時）に投稿された動画の方が再生数が多い

投稿時刻を各国の現地時刻に変換し、時間帯別に比較しました。

![仮説3](results/global_time_period_analysis.png)

- 仮説に反し、平均再生数が最も高いのは**昼（12〜18時）**
- 昼の中では 13時（中央値が最大）と 15時（平均値が最大）が高い

## この分析の限界

- 対象は各国の「人気動画ランキング上位」のみで、伸びなかった動画は含まれていない（生存者バイアス）
- 相関関係は示せても、因果関係までは言えない
- 平均値は一部のヒット動画に引っ張られやすいため、中央値とあわせて確認している

数字で傾向はつかめた一方で、「最終的に見る人が何を感じるか」は数値だけでは説明しきれないことも、この分析から得た学びです。

## 主なスクリプト

| ファイル | 内容 |
|---|---|
| `youtube_analysis.py` | APIからデータを収集し、基本の分析とレポートを作成 |
| `create_log_scale_scatter.py` | 仮説1：長さと再生数の両対数グラフ |
| `create_subscriber_scatter_with_trendline.py` | 仮説2：登録者数と再生数の散布図 |
| `create_global_time_period_graph.py` | 仮説3：時間帯別の比較 |
| `create_noon_hour_boxplot.py` | 仮説3：昼の時間帯を1時間ごとに比較 |
| `analyze_hypothesis_pvalues.py` | 各仮説の統計的検定（p値の算出） |

`experiments/` には、外れ値の除去、タイムゾーンの検証、時間帯を1分単位まで分けた分析など、結論を確かめるために行った追加の検証スクリプトをまとめています。

## 実行方法

```bash
pip install -r requirements.txt

# APIキーを環境変数に設定（.env.example を参照）
export YOUTUBE_API_KEY=your_api_key_here   # Windows: set YOUTUBE_API_KEY=...

# データ収集と基本分析
python youtube_analysis.py

# 個別の分析（どれもリポジトリのルートで実行）
python create_log_scale_scatter.py
python experiments/analyze_duration_category_statistical.py
```

※ APIから取得した生データ（動画ごとのデータ）は、リポジトリに含めていません。実行すると `results/` に再取得されます。集計結果のCSVとグラフは `results/` に含めています。
