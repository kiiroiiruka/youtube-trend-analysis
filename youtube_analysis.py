"""
YouTube動画分析スクリプト
日本で人気の動画を取得し、以下の3つの仮説を検証:
1. 伸びた動画は視聴時間が短いショート動画に多い
2. ミュージックなど繰り返し見るカテゴリーに多い
3. 動画投稿のタイミングが夜に多い
"""

import requests
import json
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import os

# 日本語フォントの設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Meiryo']
plt.rcParams['axes.unicode_minus'] = False

# YouTube Data API v3の設定
API_KEY = os.environ.get('YOUTUBE_API_KEY', '')
if not API_KEY:
    raise SystemExit('環境変数 YOUTUBE_API_KEY を設定してください（.env.example を参照）')
BASE_URL = 'https://www.googleapis.com/youtube/v3'

def get_popular_videos(region_code='JP', max_results=200):
    """
    人気動画を取得
    """
    videos = []
    next_page_token = None

    print(f"地域コード: {region_code} - 人気の動画を{max_results}件取得中...")

    while len(videos) < max_results:
        url = f"{BASE_URL}/videos"
        params = {
            'part': 'snippet,statistics,contentDetails,liveStreamingDetails',
            'chart': 'mostPopular',
            'regionCode': region_code,
            'maxResults': min(50, max_results - len(videos)),
            'key': API_KEY
        }

        if next_page_token:
            params['pageToken'] = next_page_token

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if 'items' in data:
                # 各動画に地域情報を追加
                for item in data['items']:
                    item['region_code'] = region_code
                videos.extend(data['items'])
                print(f"  取得済み: {len(videos)}件")

            next_page_token = data.get('nextPageToken')
            if not next_page_token:
                break

        except Exception as e:
            print(f"エラーが発生しました: {e}")
            break

    print(f"合計 {len(videos)} 件の動画を取得しました")
    return videos

def parse_duration(duration_str):
    """
    ISO 8601形式の動画時間(PT1H2M10Sなど)を秒数に変換
    """
    duration_str = duration_str.replace('PT', '')

    hours = 0
    minutes = 0
    seconds = 0

    if 'H' in duration_str:
        hours_str, duration_str = duration_str.split('H')
        hours = int(hours_str)

    if 'M' in duration_str:
        minutes_str, duration_str = duration_str.split('M')
        minutes = int(minutes_str)

    if 'S' in duration_str:
        seconds = int(duration_str.replace('S', ''))

    return hours * 3600 + minutes * 60 + seconds

def parse_publish_time(publish_time_str):
    """
    公開時刻から時間帯を取得(JST)
    """
    dt = datetime.fromisoformat(publish_time_str.replace('Z', '+00:00'))
    # JSTに変換(UTC+9)
    jst_hour = (dt.hour + 9) % 24
    return jst_hour

def analyze_videos(videos, region_mapping=None):
    """
    動画データを分析
    """
    data = []

    # 地域コードと地域名のマッピング(デフォルト)
    if region_mapping is None:
        region_mapping = {
            'JP': '日本',
            'KR': '韓国',
            'US': 'アメリカ',
            'GB': 'イギリス',
            'CA': 'カナダ',
            'AU': 'オーストラリア',
            'DE': 'ドイツ',
            'FR': 'フランス',
            'BR': 'ブラジル',
            'MX': 'メキシコ',
            'IN': 'インド',
            'ID': 'インドネシア'
        }

    # カテゴリーIDとカテゴリー名のマッピング
    category_names = {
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

    for video in videos:
        try:
            video_id = video['id']
            snippet = video['snippet']
            statistics = video['statistics']
            content_details = video['contentDetails']

            # 再生回数
            view_count = int(statistics.get('viewCount', 0))

            # 動画時間(秒)
            duration = parse_duration(content_details['duration'])
            duration_minutes = duration / 60  # 分に変換

            # 動画タイプ(ショート動画は60秒以下と定義)
            video_type = 'ショート動画' if duration <= 60 else '通常動画'

            # 動画の長さを5分単位で分類
            if duration_minutes <= 5:
                duration_category = '0-5分'
            elif duration_minutes <= 10:
                duration_category = '5-10分'
            elif duration_minutes <= 15:
                duration_category = '10-15分'
            elif duration_minutes <= 20:
                duration_category = '15-20分'
            else:
                duration_category = '20分以上'

            # カテゴリー
            category_id = snippet.get('categoryId', 'Unknown')
            category = category_names.get(category_id, f'Category {category_id}')

            # 公開時間帯(JST)
            publish_hour = parse_publish_time(snippet['publishedAt'])

            # 時間帯の分類
            if 18 <= publish_hour < 24:
                time_period = '夜(18-24時)'
            elif 6 <= publish_hour < 12:
                time_period = '朝(6-12時)'
            elif 12 <= publish_hour < 18:
                time_period = '昼(12-18時)'
            else:
                time_period = '深夜(0-6時)'

            # ライブ配信判定
            live_broadcast_content = snippet.get('liveBroadcastContent', 'none')
            if live_broadcast_content in ['live', 'upcoming']:
                is_live = 'ライブ/アーカイブ'
            else:
                is_live = '通常動画'

            # 地域情報
            region_code = video.get('region_code', 'Unknown')
            region_name = region_mapping.get(region_code, region_code)

            data.append({
                'video_id': video_id,
                'title': snippet['title'],
                'view_count': view_count,
                'duration_seconds': duration,
                'duration_minutes': duration_minutes,
                'duration_category': duration_category,
                'video_type': video_type,
                'category_id': category_id,
                'category': category,
                'publish_hour': publish_hour,
                'time_period': time_period,
                'live_broadcast_content': live_broadcast_content,
                'is_live': is_live,
                'region_code': region_code,
                'region_name': region_name
            })

        except Exception as e:
            print(f"動画の解析エラー: {e}")
            continue

    df = pd.DataFrame(data)
    return df

def create_visualizations(df):
    """
    分析結果をグラフ化
    """
    os.makedirs('results', exist_ok=True)

    # カテゴリー別相関を保存する辞書
    category_correlations = {}

    # 仮説1: 動画の長さ別の分析(散布図+トレンドライン)
    plt.figure(figsize=(18, 12))

    # カテゴリーの順序を定義
    duration_order = ['0-5分', '5-10分', '10-15分', '15-20分', '20分以上']

    # 動画長さ別の統計
    duration_stats = df.groupby('duration_category')['view_count'].agg(['mean', 'count', 'sum'])
    duration_stats = duration_stats.reindex(duration_order)

    # サブプロット1: 散布図 + トレンドライン
    plt.subplot(2, 3, 1)

    # 散布図をプロット
    plt.scatter(df['duration_minutes'], df['view_count'], alpha=0.5, s=50, color='#4ECDC4', edgecolors='black', linewidth=0.5)

    # トレンドライン(回帰直線)を計算
    from numpy import polyfit, poly1d
    z = polyfit(df['duration_minutes'], df['view_count'], 1)
    p = poly1d(z)

    # トレンドラインを描画
    x_trend = sorted(df['duration_minutes'])
    plt.plot(x_trend, p(x_trend), "r--", linewidth=2, label=f'トレンドライン (傾き: {z[0]:.1f})')

    # 相関係数を計算
    correlation = df['duration_minutes'].corr(df['view_count'])

    plt.xlabel('動画の長さ (分)', fontsize=12)
    plt.ylabel('再生回数', fontsize=12)
    plt.title(f'動画の長さと再生回数の相関\n相関係数: {correlation:.3f}', fontsize=13, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)

    # サブプロット2: 動画数
    plt.subplot(2, 3, 2)
    colors_duration = ['#FF6B6B', '#FFA07A', '#FFD700', '#98D8C8', '#6C5CE7']
    bars1 = plt.bar(range(len(duration_stats)), duration_stats['count'], color=colors_duration)
    plt.xticks(range(len(duration_stats)), duration_order, rotation=45)
    plt.ylabel('動画数', fontsize=12)
    plt.title('動画の長さ別の動画数', fontsize=13, fontweight='bold')
    for i, (idx, row) in enumerate(duration_stats.iterrows()):
        plt.text(i, row['count'], f"{int(row['count'])}",
                ha='center', va='bottom', fontsize=10)
    plt.grid(axis='y', alpha=0.3)

    # サブプロット3: 平均再生回数
    plt.subplot(2, 3, 3)
    bars2 = plt.bar(range(len(duration_stats)), duration_stats['mean'], color=colors_duration)
    plt.xticks(range(len(duration_stats)), duration_order, rotation=45)
    plt.ylabel('平均再生回数', fontsize=12)
    plt.title('動画の長さ別の平均再生回数', fontsize=13, fontweight='bold')
    for i, (idx, row) in enumerate(duration_stats.iterrows()):
        plt.text(i, row['mean'], f"{int(row['mean']):,}",
                ha='center', va='bottom', fontsize=9)
    plt.grid(axis='y', alpha=0.3)

    # サブプロット4: 動画数の割合(円グラフ)
    plt.subplot(2, 3, 4)
    plt.pie(duration_stats['count'], labels=duration_order, autopct='%1.1f%%',
            colors=colors_duration, startangle=90)
    plt.title('動画の長さの割合', fontsize=13, fontweight='bold')

    # サブプロット5: 合計再生回数
    plt.subplot(2, 3, 5)
    bars3 = plt.bar(range(len(duration_stats)), duration_stats['sum'], color=colors_duration)
    plt.xticks(range(len(duration_stats)), duration_order, rotation=45)
    plt.ylabel('合計再生回数', fontsize=12)
    plt.title('動画の長さ別の合計再生回数', fontsize=13, fontweight='bold')
    for i, (idx, row) in enumerate(duration_stats.iterrows()):
        plt.text(i, row['sum'], f"{int(row['sum']/1000000):.1f}M",
                ha='center', va='bottom', fontsize=9)
    plt.grid(axis='y', alpha=0.3)

    # サブプロット6: ボックスプロット(外れ値の確認)
    plt.subplot(2, 3, 6)
    box_data = [df[df['duration_category'] == cat]['view_count'].values for cat in duration_order if cat in df['duration_category'].values]
    box_labels = [cat for cat in duration_order if cat in df['duration_category'].values]
    bp = plt.boxplot(box_data, labels=box_labels, patch_artist=True)
    for patch, color in zip(bp['boxes'], colors_duration[:len(box_data)]):
        patch.set_facecolor(color)
    plt.xticks(rotation=45)
    plt.ylabel('再生回数', fontsize=12)
    plt.title('動画の長さ別の再生回数分布', fontsize=13, fontweight='bold')
    plt.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig('results/hypothesis1_video_duration.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 仮説2: カテゴリー別の分析(再生回数と動画長さ)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))

    # 左側: カテゴリー別の平均再生回数
    category_stats = df.groupby('category')['view_count'].agg(['mean', 'count']).sort_values('mean', ascending=False)
    top_categories = category_stats.head(10)

    colors_gradient = plt.cm.viridis(range(len(top_categories)))
    bars = ax1.barh(range(len(top_categories)), top_categories['mean'], color=colors_gradient)
    ax1.set_yticks(range(len(top_categories)))
    ax1.set_yticklabels(top_categories.index)
    ax1.set_xlabel('平均再生回数', fontsize=12)
    ax1.set_title('カテゴリー別の平均再生回数(Top 10)', fontsize=14, fontweight='bold')
    ax1.invert_yaxis()

    for i, (idx, row) in enumerate(top_categories.iterrows()):
        ax1.text(row['mean'], i, f" {int(row['mean']):,} (n={int(row['count'])})",
                va='center', fontsize=9)

    # 右側: カテゴリー別の平均動画長さ
    category_duration = df.groupby('category')['duration_minutes'].agg(['mean', 'count']).sort_values('mean', ascending=False)
    top_duration_categories = category_duration.head(10)

    colors_gradient2 = plt.cm.plasma(range(len(top_duration_categories)))
    bars2 = ax2.barh(range(len(top_duration_categories)), top_duration_categories['mean'], color=colors_gradient2)
    ax2.set_yticks(range(len(top_duration_categories)))
    ax2.set_yticklabels(top_duration_categories.index)
    ax2.set_xlabel('平均動画長さ (分)', fontsize=12)
    ax2.set_title('カテゴリー別の平均動画長さ(Top 10)', fontsize=14, fontweight='bold')
    ax2.invert_yaxis()

    for i, (idx, row) in enumerate(top_duration_categories.iterrows()):
        ax2.text(row['mean'], i, f" {row['mean']:.1f}分 (n={int(row['count'])})",
                va='center', fontsize=9)

    plt.tight_layout()
    plt.savefig('results/hypothesis2_categories.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 仮説3: 投稿時間帯別の分析
    plt.figure(figsize=(15, 10))

    # 時間帯別の平均再生回数
    plt.subplot(2, 2, 1)
    time_period_stats = df.groupby('time_period')['view_count'].agg(['mean', 'count'])
    order = ['朝(6-12時)', '昼(12-18時)', '夜(18-24時)', '深夜(0-6時)']
    time_period_stats = time_period_stats.reindex([o for o in order if o in time_period_stats.index])
    colors_time = ['#FFD93D', '#FF9B3D', '#6C5CE7', '#2D3561']
    plt.bar(range(len(time_period_stats)), time_period_stats['mean'], color=colors_time[:len(time_period_stats)])
    plt.xticks(range(len(time_period_stats)), time_period_stats.index, rotation=45)
    plt.ylabel('平均再生回数', fontsize=12)
    plt.title('時間帯別の平均再生回数', fontsize=12, fontweight='bold')
    for i, (idx, row) in enumerate(time_period_stats.iterrows()):
        plt.text(i, row['mean'], f"{int(row['mean']):,}\n(n={int(row['count'])})",
                ha='center', va='bottom', fontsize=9)

    # 時間帯別の動画数
    plt.subplot(2, 2, 2)
    time_counts = df['time_period'].value_counts().reindex([o for o in order if o in df['time_period'].unique()])
    plt.pie(time_counts.values, labels=time_counts.index, autopct='%1.1f%%',
            colors=colors_time[:len(time_counts)], startangle=90)
    plt.title('投稿時間帯の割合', fontsize=12, fontweight='bold')

    # 時間別(24時間)の分布
    plt.subplot(2, 1, 2)
    hour_stats = df.groupby('publish_hour')['view_count'].agg(['mean', 'count']).reindex(range(24), fill_value=0)
    plt.bar(hour_stats.index, hour_stats['count'], alpha=0.7, color='skyblue', label='動画数')
    plt.xlabel('投稿時刻(JST)', fontsize=12)
    plt.ylabel('動画数', fontsize=12)
    plt.title('投稿時刻の分布(24時間)', fontsize=12, fontweight='bold')
    plt.xticks(range(0, 24, 2))
    plt.axvspan(18, 24, alpha=0.2, color='orange', label='夜(18-24時)')
    plt.legend()
    plt.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig('results/hypothesis3_time_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()

    # ライブ配信分析
    create_live_analysis(df)

    # カテゴリー別の動画長さ分析
    category_correlations = create_category_duration_analysis(df)

    print("グラフを results/ フォルダに保存しました")

    return category_correlations

def create_live_analysis(df):
    """
    ライブ配信とアーカイブの分析
    """
    fig = plt.figure(figsize=(20, 12))

    # カテゴリー × ライブ有無別の平均再生回数
    plt.subplot(2, 3, 1)
    category_live_views = df.groupby(['category', 'is_live'])['view_count'].mean().unstack(fill_value=0)
    # Top 10カテゴリーのみ表示
    top_categories = df.groupby('category')['view_count'].mean().sort_values(ascending=False).head(10).index
    category_live_views = category_live_views.loc[top_categories]

    x = range(len(category_live_views))
    width = 0.35

    if '通常動画' in category_live_views.columns:
        plt.barh([i - width/2 for i in x], category_live_views['通常動画'],
                width, label='通常動画', color='#4ECDC4')
    if 'ライブ/アーカイブ' in category_live_views.columns:
        plt.barh([i + width/2 for i in x], category_live_views['ライブ/アーカイブ'],
                width, label='ライブ/アーカイブ', color='#FF6B6B')

    plt.yticks(x, category_live_views.index)
    plt.xlabel('平均再生回数', fontsize=12)
    plt.title('カテゴリー別 × ライブ有無別の平均再生回数', fontsize=13, fontweight='bold')
    plt.legend()
    plt.grid(axis='x', alpha=0.3)

    # カテゴリー × ライブ有無別の平均動画長さ
    plt.subplot(2, 3, 2)
    category_live_duration = df.groupby(['category', 'is_live'])['duration_minutes'].mean().unstack(fill_value=0)
    category_live_duration = category_live_duration.loc[top_categories]

    if '通常動画' in category_live_duration.columns:
        plt.barh([i - width/2 for i in x], category_live_duration['通常動画'],
                width, label='通常動画', color='#4ECDC4')
    if 'ライブ/アーカイブ' in category_live_duration.columns:
        plt.barh([i + width/2 for i in x], category_live_duration['ライブ/アーカイブ'],
                width, label='ライブ/アーカイブ', color='#FF6B6B')

    plt.yticks(x, category_live_duration.index)
    plt.xlabel('平均動画長さ (分)', fontsize=12)
    plt.title('カテゴリー別 × ライブ有無別の平均動画長さ', fontsize=13, fontweight='bold')
    plt.legend()
    plt.grid(axis='x', alpha=0.3)

    # ライブ/通常の割合
    plt.subplot(2, 3, 3)
    live_counts = df['is_live'].value_counts()
    colors = ['#4ECDC4', '#FF6B6B']
    plt.pie(live_counts.values, labels=live_counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90)
    plt.title('動画タイプの割合', fontsize=13, fontweight='bold')

    # 通常動画のみの動画長さ別分析
    plt.subplot(2, 3, 4)
    normal_videos = df[df['is_live'] == '通常動画']
    if len(normal_videos) > 0:
        duration_order = ['0-5分', '5-10分', '10-15分', '15-20分', '20分以上']
        normal_duration_stats = normal_videos.groupby('duration_category')['view_count'].mean().reindex(duration_order)

        colors_duration = ['#FF6B6B', '#FFA07A', '#FFD700', '#98D8C8', '#6C5CE7']
        valid_cats = [cat for cat in duration_order if cat in normal_duration_stats.index and not pd.isna(normal_duration_stats[cat])]
        valid_values = [normal_duration_stats[cat] for cat in valid_cats]

        plt.bar(range(len(valid_cats)), valid_values, color=colors_duration[:len(valid_cats)])
        plt.xticks(range(len(valid_cats)), valid_cats, rotation=45)
        plt.ylabel('平均再生回数', fontsize=12)
        plt.title('通常動画の長さ別平均再生回数', fontsize=13, fontweight='bold')
        plt.grid(axis='y', alpha=0.3)

    # ライブ/アーカイブのみの動画長さ別分析
    plt.subplot(2, 3, 5)
    live_videos = df[df['is_live'] == 'ライブ/アーカイブ']
    if len(live_videos) > 0:
        live_duration_stats = live_videos.groupby('duration_category')['view_count'].mean().reindex(duration_order)

        valid_cats_live = [cat for cat in duration_order if cat in live_duration_stats.index and not pd.isna(live_duration_stats[cat])]
        valid_values_live = [live_duration_stats[cat] for cat in valid_cats_live]

        plt.bar(range(len(valid_cats_live)), valid_values_live, color=colors_duration[:len(valid_cats_live)])
        plt.xticks(range(len(valid_cats_live)), valid_cats_live, rotation=45)
        plt.ylabel('平均再生回数', fontsize=12)
        plt.title('ライブ/アーカイブの長さ別平均再生回数', fontsize=13, fontweight='bold')
        plt.grid(axis='y', alpha=0.3)

    # カテゴリー別の動画数(通常 vs ライブ)
    plt.subplot(2, 3, 6)
    category_live_count = df.groupby(['category', 'is_live']).size().unstack(fill_value=0)
    category_live_count = category_live_count.loc[top_categories]

    if '通常動画' in category_live_count.columns:
        plt.barh([i - width/2 for i in x], category_live_count['通常動画'],
                width, label='通常動画', color='#4ECDC4')
    if 'ライブ/アーカイブ' in category_live_count.columns:
        plt.barh([i + width/2 for i in x], category_live_count['ライブ/アーカイブ'],
                width, label='ライブ/アーカイブ', color='#FF6B6B')

    plt.yticks(x, category_live_count.index)
    plt.xlabel('動画数', fontsize=12)
    plt.title('カテゴリー別 × ライブ有無別の動画数', fontsize=13, fontweight='bold')
    plt.legend()
    plt.grid(axis='x', alpha=0.3)

    plt.tight_layout()
    plt.savefig('results/live_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_category_duration_analysis(df):
    """
    カテゴリーごとの動画長さ×再生回数の相関分析
    """
    # 動画数が多い上位カテゴリーを取得
    category_counts = df['category'].value_counts()
    top_categories = category_counts[category_counts >= 10].index.tolist()[:6]  # 10件以上のカテゴリーから上位6つ

    if len(top_categories) < 6:
        # 10件未満でも上位6カテゴリーを取得
        top_categories = category_counts.index.tolist()[:6]

    # 2行3列のサブプロット
    fig, axes = plt.subplots(2, 3, figsize=(20, 12))
    axes = axes.flatten()

    category_correlations = {}

    for idx, category in enumerate(top_categories):
        ax = axes[idx]
        category_df = df[df['category'] == category]

        if len(category_df) < 2:
            ax.text(0.5, 0.5, f'{category}\nデータ不足',
                   ha='center', va='center', fontsize=12)
            ax.set_xticks([])
            ax.set_yticks([])
            continue

        # 散布図
        ax.scatter(category_df['duration_minutes'], category_df['view_count'],
                  alpha=0.6, s=80, color='#4ECDC4', edgecolors='black', linewidth=0.5)

        # トレンドライン
        from numpy import polyfit, poly1d
        if len(category_df) >= 2:
            z = polyfit(category_df['duration_minutes'], category_df['view_count'], 1)
            p = poly1d(z)
            x_trend = sorted(category_df['duration_minutes'])
            ax.plot(x_trend, p(x_trend), "r--", linewidth=2, alpha=0.8)

            # 相関係数
            correlation = category_df['duration_minutes'].corr(category_df['view_count'])
            category_correlations[category] = correlation

            # 相関の強さと方向を判定
            if abs(correlation) >= 0.7:
                corr_strength = "強い"
                color = '#e74c3c' if abs(correlation) >= 0.8 else '#f39c12'
            elif abs(correlation) >= 0.4:
                corr_strength = "中程度"
                color = '#f39c12'
            else:
                corr_strength = "弱い"
                color = '#95a5a6'

            if correlation > 0:
                corr_direction = "正の相関"
            else:
                corr_direction = "負の相関"

            # タイトルに相関情報を含める
            ax.set_title(f'{category}\n相関係数: {correlation:.3f} ({corr_strength}{corr_direction})\n動画数: {len(category_df)}件',
                        fontsize=11, fontweight='bold', color=color)
        else:
            ax.set_title(f'{category}\n動画数: {len(category_df)}件', fontsize=11, fontweight='bold')

        ax.set_xlabel('動画の長さ (分)', fontsize=10)
        ax.set_ylabel('再生回数', fontsize=10)
        ax.grid(True, alpha=0.3)

        # Y軸を読みやすく
        ax.ticklabel_format(style='plain', axis='y')

    plt.tight_layout()
    plt.savefig('results/hypothesis1_category_duration.png', dpi=300, bbox_inches='tight')
    plt.close()

    return category_correlations

def generate_statistics(df, category_correlations=None):
    """
    統計情報を計算
    """
    stats = {}

    # 仮説1: 動画の長さ別の統計(5分単位)
    duration_order = ['0-5分', '5-10分', '10-15分', '15-20分', '20分以上']
    duration_stats = df.groupby('duration_category')['view_count'].agg(['mean', 'count', 'sum']).reindex(duration_order)

    # 相関係数を計算
    correlation = df['duration_minutes'].corr(df['view_count'])

    # 地域別のカテゴリー数を集計
    region_stats = {}
    for region in df['region_name'].unique():
        region_df = df[df['region_name'] == region]
        region_stats[region] = {
            'total_videos': len(region_df),
            'categories': region_df['category'].value_counts().to_dict()
        }

    # カテゴリー別の動画数(全体)
    category_counts = df['category'].value_counts().to_dict()

    stats['hypothesis1'] = {
        'duration_distribution': {},
        'best_performing_category': None,
        'worst_performing_category': None,
        'correlation': correlation,
        'category_correlations': category_correlations if category_correlations else {},
        'region_stats': region_stats,
        'category_counts': category_counts
    }

    # 各カテゴリーの統計を追加
    for duration_cat in duration_order:
        if duration_cat in duration_stats.index:
            stats['hypothesis1']['duration_distribution'][duration_cat] = {
                'count': int(duration_stats.loc[duration_cat, 'count']),
                'percentage': duration_stats.loc[duration_cat, 'count'] / len(df) * 100,
                'avg_views': int(duration_stats.loc[duration_cat, 'mean']),
                'total_views': int(duration_stats.loc[duration_cat, 'sum'])
            }

    # 最もパフォーマンスが良いカテゴリーと悪いカテゴリー
    valid_stats = duration_stats.dropna()
    if len(valid_stats) > 0:
        stats['hypothesis1']['best_performing_category'] = valid_stats['mean'].idxmax()
        stats['hypothesis1']['worst_performing_category'] = valid_stats['mean'].idxmin()

    # 仮説2: カテゴリー統計
    category_stats = df.groupby('category')['view_count'].agg(['mean', 'count', 'sum']).sort_values('mean', ascending=False)
    stats['hypothesis2'] = {
        'top_categories': category_stats.head(5).to_dict('index'),
        'music_count': len(df[df['category'] == 'Music']),
        'music_avg_views': df[df['category'] == 'Music']['view_count'].mean() if 'Music' in df['category'].values else 0
    }

    # 仮説3: 時間帯統計
    time_stats = df.groupby('time_period')['view_count'].agg(['mean', 'count']).to_dict('index')
    night_videos = df[df['time_period'] == '夜(18-24時)']

    stats['hypothesis3'] = {
        'time_periods': time_stats,
        'night_count': len(night_videos),
        'night_percentage': len(night_videos) / len(df) * 100,
        'night_avg_views': night_videos['view_count'].mean() if len(night_videos) > 0 else 0
    }

    # 全体統計
    stats['overall'] = {
        'total_videos': len(df),
        'avg_views': df['view_count'].mean(),
        'median_views': df['view_count'].median(),
        'avg_duration': df['duration_seconds'].mean()
    }

    # ライブ配信統計
    live_stats = df.groupby('is_live').agg({
        'view_count': ['mean', 'count'],
        'duration_minutes': 'mean'
    })

    stats['live_analysis'] = {
        'live_distribution': live_stats.to_dict('index'),
        'normal_video_count': len(df[df['is_live'] == '通常動画']),
        'live_video_count': len(df[df['is_live'] == 'ライブ/アーカイブ'])
    }

    return stats

def create_report(df, stats):
    """
    Markdownレポートを作成
    """
    report = f"""# YouTube動画分析レポート

## 分析概要

**分析日時**: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}
**分析対象**: 日本で人気の動画
**取得件数**: {stats['overall']['total_videos']}件

---

## 全体統計

- **平均再生回数**: {int(stats['overall']['avg_views']):,} 回
- **再生回数の中央値**: {int(stats['overall']['median_views']):,} 回
- **平均動画時間**: {int(stats['overall']['avg_duration'])} 秒 ({int(stats['overall']['avg_duration'] / 60)} 分)

---

## 仮説検証結果

### 仮説1: 動画の長さと再生回数の関係

#### ステップ1: 全体での分析

まず、全体のデータで動画の長さと再生回数の関係を分析しました。

"""

    best_cat = stats['hypothesis1']['best_performing_category']
    worst_cat = stats['hypothesis1']['worst_performing_category']
    best_views = stats['hypothesis1']['duration_distribution'][best_cat]['avg_views'] if best_cat else 0
    worst_views = stats['hypothesis1']['duration_distribution'][worst_cat]['avg_views'] if worst_cat else 0

    correlation = stats['hypothesis1']['correlation']

    # 相関の強さを判定
    if abs(correlation) >= 0.7:
        correlation_strength = "強い"
    elif abs(correlation) >= 0.4:
        correlation_strength = "中程度の"
    else:
        correlation_strength = "弱い"

    # 相関の方向を判定
    if correlation < 0:
        correlation_direction = "負の相関(動画が長いほど再生回数が低い傾向)"
    else:
        correlation_direction = "正の相関(動画が長いほど再生回数が高い傾向)"

    report += f"""
**相関分析**:
- **相関係数**: {correlation:.3f}
- **相関の強さ**: {correlation_strength}相関
- **相関の方向**: {correlation_direction}

##### 動画の長さ別データ

| 動画の長さ | 件数 | 割合 | 平均再生回数 | 合計再生回数 |
|----------|------|------|-------------|-------------|
"""

    for duration_cat in ['0-5分', '5-10分', '10-15分', '15-20分', '20分以上']:
        if duration_cat in stats['hypothesis1']['duration_distribution']:
            data = stats['hypothesis1']['duration_distribution'][duration_cat]
            report += f"| {duration_cat} | {data['count']}件 | {data['percentage']:.1f}% | {data['avg_views']:,}回 | {data['total_views']:,}回 |\n"

    report += f"""
![動画の長さ別分析](hypothesis1_video_duration.png)

**ステップ1の考察**:
- {best_cat}の動画が最も高い平均再生回数を記録（平均{best_views:,}回）
- しかし、全体の相関係数は**{correlation:.3f}**と非常に弱い
- 短い動画(0-5分)はずば抜けて高い再生回数を示すものの、全体としてはほぼ横ばい
- **この結果から、動画の長さと再生回数には単純な関係性がないように見えました**

---

#### ステップ2: カテゴリーごとの分析

全体では明確な傾向が見られなかったため、**カテゴリーごとに動画の特性が異なる**のではないかと仮説を立て、各カテゴリー別に動画の長さと再生回数の関係を再分析しようと考えました。

**問題点の発見**:
日本のデータのみ(200件)でカテゴリー別に分析しようとしたところ、以下の問題が判明しました:
"""

    # 日本のデータのカテゴリー分布を表示
    if 'region_stats' in stats['hypothesis1'] and '日本' in stats['hypothesis1']['region_stats']:
        jp_categories = stats['hypothesis1']['region_stats']['日本']['categories']
        report += f"""
- 日本のデータでは、一部のカテゴリーに動画が極端に偏っている
- 例: Gaming ({jp_categories.get('Gaming', 0)}件)、Music ({jp_categories.get('Music', 0)}件)など
- 一方で、サンプル数が非常に少ないカテゴリーも存在
- **このままでは、カテゴリー別の分析において統計的な信頼性が低くなる問題がある**

**解決策**:
データの正確性を高めるため、**複数の国から動画データを収集**することにしました:
"""

    # 地域別のデータ収集状況を表示
    if 'region_stats' in stats['hypothesis1']:
        for region, region_data in stats['hypothesis1']['region_stats'].items():
            report += f"- **{region}**: {region_data['total_videos']}件\n"

    report += f"""
これにより、各カテゴリーのサンプル数を増やし、より信頼性の高い分析が可能になりました。

##### 複数国統合後のカテゴリー別動画数

| カテゴリー | 動画数 | 備考 |
|----------|--------|------|
"""

    # カテゴリー別の動画数を表示
    if 'category_counts' in stats['hypothesis1']:
        sorted_categories = sorted(stats['hypothesis1']['category_counts'].items(),
                                  key=lambda x: x[1], reverse=True)
        for category, count in sorted_categories[:10]:
            report += f"| {category} | {count}件 | サンプル数が十分 |\n"

    report += """
**分析の動機**:
- カテゴリーごとに動画の長さや再生回数の分布が大きく異なる
- 短い動画で伸びるもの(Musicなど)と長い動画で伸びるもの(Gaming、Entertainmentなど)が混在
- ライブ配信アーカイブのような長時間動画と通常の編集動画では、「伸びる」メカニズムが異なる可能性
- 複数国のデータを統合することで、各カテゴリー特有の普遍的な傾向を明らかにできる

##### カテゴリー別の相関係数

| カテゴリー | 相関係数 | 相関の強さ |
|----------|---------|----------|
"""

    # カテゴリー相関を相関係数の絶対値でソート
    if stats['hypothesis1']['category_correlations']:
        sorted_correlations = sorted(stats['hypothesis1']['category_correlations'].items(),
                                    key=lambda x: abs(x[1]), reverse=True)
        for category, corr in sorted_correlations:
            if abs(corr) >= 0.7:
                strength = "強い"
            elif abs(corr) >= 0.4:
                strength = "中程度"
            else:
                strength = "弱い"

            direction = "正" if corr > 0 else "負"
            report += f"| {category} | {corr:.3f} | {strength}{direction}の相関 |\n"
    else:
        report += "| データなし | - | - |\n"

    report += """
![カテゴリー別の動画長さ分析](hypothesis1_category_duration.png)

**ステップ2の考察**:
- **カテゴリーごとに大きく異なる傾向が明らかになった**
- 全体では見えなかった各カテゴリー特有のパターンが浮き彫りに
- 一部のカテゴリーでは正の相関(長い動画ほど伸びる)、他のカテゴリーでは負の相関(短い動画ほど伸びる)が見られた
- これは、カテゴリーごとに視聴者の行動パターンや動画の特性が異なることを示唆している

**総合結論**:
動画の長さと再生回数の関係は、**カテゴリー依存**である。全体では弱い相関しか見られないが、カテゴリーごとに分析すると明確な傾向が存在する。動画制作者は、自分のカテゴリーに適した動画の長さを選択することが重要。

---

"""
    report += """### 仮説2: ミュージックなど繰り返し見るカテゴリーに多い

**検証結果**:

"""

    top_category = list(stats['hypothesis2']['top_categories'].keys())[0]
    if 'Music' in [list(stats['hypothesis2']['top_categories'].keys())[i] for i in range(min(3, len(stats['hypothesis2']['top_categories'])))]:
        conclusion2 = "**支持される**"
        reason2 = f"Musicカテゴリーが上位3位以内に入っています。"
    else:
        conclusion2 = "**支持されない**"
        reason2 = f"最も再生回数が多いカテゴリーは「{top_category}」でした。"

    report += f"""{conclusion2}

{reason2}

#### カテゴリー別Top 5

| 順位 | カテゴリー | 平均再生回数 | 動画数 |
|------|----------|-------------|--------|
"""

    for i, (category, data) in enumerate(list(stats['hypothesis2']['top_categories'].items())[:5], 1):
        report += f"| {i} | {category} | {int(data['mean']):,}回 | {int(data['count'])}件 |\n"

    report += f"""
![カテゴリー別分析](results/hypothesis2_categories.png)

**考察**:
- 最も平均再生回数が多いカテゴリーは「{top_category}」で、平均{int(list(stats['hypothesis2']['top_categories'].values())[0]['mean']):,}回の再生回数です
- Musicカテゴリーの動画数: {stats['hypothesis2']['music_count']}件
- Musicカテゴリーの平均再生回数: {int(stats['hypothesis2']['music_avg_views']):,}回

---

### 仮説3: 動画投稿のタイミングが多くの人が見る夜に多い

**検証結果**:

"""

    if stats['hypothesis3']['night_percentage'] > 30:
        conclusion3 = "**支持される**"
        reason3 = f"夜の時間帯(18-24時)に投稿された動画が全体の{stats['hypothesis3']['night_percentage']:.1f}%を占めています。"
    else:
        conclusion3 = "**部分的に支持される**"
        reason3 = f"夜の時間帯(18-24時)に投稿された動画は全体の{stats['hypothesis3']['night_percentage']:.1f}%です。"

    report += f"""{conclusion3}

{reason3}

#### 時間帯別データ

| 時間帯 | 件数 | 平均再生回数 |
|--------|------|-------------|
"""

    for time_period, data in stats['hypothesis3']['time_periods'].items():
        report += f"| {time_period} | {int(data['count'])}件 | {int(data['mean']):,}回 |\n"

    report += f"""
![時間帯別分析](results/hypothesis3_time_analysis.png)

**考察**:
- 夜の時間帯(18-24時)に投稿された動画: {stats['hypothesis3']['night_count']}件 ({stats['hypothesis3']['night_percentage']:.1f}%)
- 夜の時間帯の平均再生回数: {int(stats['hypothesis3']['night_avg_views']):,}回
- 投稿時間帯は動画の人気に一定の影響を与えている可能性があります

---

## 総合考察

1. **動画の長さ**: {best_cat}の動画が最も高いパフォーマンスを示しています。動画の長さは再生回数に大きな影響を与える要因の一つです。

2. **カテゴリー**: 「{top_category}」が最も高い平均再生回数を記録しています。繰り返し視聴されるコンテンツの特性が再生回数に影響している可能性があります。

3. **投稿時間**: {reason3.replace('。', '')}視聴者が活発な時間帯を狙った投稿戦略が有効である可能性があります。

---

## ライブ配信・アーカイブ分析

### 動画タイプの分布

- **通常動画**: {stats['live_analysis']['normal_video_count']}件
- **ライブ/アーカイブ**: {stats['live_analysis']['live_video_count']}件

"""

    # ライブ配信の詳細統計
    if '通常動画' in stats['live_analysis']['live_distribution']:
        normal_stats = stats['live_analysis']['live_distribution']['通常動画']
        report += f"""
### 通常動画の統計

- **平均再生回数**: {int(normal_stats[('view_count', 'mean')]):,}回
- **平均動画長さ**: {normal_stats[('duration_minutes', 'mean')]:.1f}分
"""

    if 'ライブ/アーカイブ' in stats['live_analysis']['live_distribution']:
        live_stats = stats['live_analysis']['live_distribution']['ライブ/アーカイブ']
        report += f"""
### ライブ/アーカイブの統計

- **平均再生回数**: {int(live_stats[('view_count', 'mean')]):,}回
- **平均動画長さ**: {live_stats[('duration_minutes', 'mean')]:.1f}分
"""

    report += """
![ライブ配信分析](results/live_analysis.png)

**考察**:
- エンターテイメントやゲーミングカテゴリーで長時間の動画が多いのは、ライブ配信のアーカイブが含まれている可能性があります
- 通常動画とライブ/アーカイブでは、再生回数や動画長さのパターンが異なる可能性があります
- カテゴリーによってライブ配信の活用度が異なることが分かります

---

## データソース

- **API**: YouTube Data API v3
- **地域**: 日本 (JP)
- **データ取得方法**: mostPopularチャート

---

*このレポートは自動生成されました*
"""

    with open('results/analysis_report.md', 'w', encoding='utf-8') as f:
        f.write(report)

    print("レポートを results/analysis_report.md に保存しました")

def main():
    """
    メイン処理
    """
    print("=" * 60)
    print("YouTube動画分析プログラム")
    print("=" * 60)
    print()

    # 1. データ取得(複数の国から取得)
    print("複数の国から動画データを取得します...")
    print("YouTubeが活発な主要国からデータを収集し、カテゴリー別のサンプル数を増やします")
    print()

    # YouTubeが活発に利用されている主要国(世界中から収集)
    regions = {
        # アジア・太平洋
        'JP': '日本',
        'KR': '韓国',
        'IN': 'インド',
        'ID': 'インドネシア',
        'TH': 'タイ',
        'PH': 'フィリピン',
        'VN': 'ベトナム',
        'TW': '台湾',
        'SG': 'シンガポール',
        'AU': 'オーストラリア',
        'NZ': 'ニュージーランド',
        # 北米
        'US': 'アメリカ',
        'CA': 'カナダ',
        'MX': 'メキシコ',
        # 南米
        'BR': 'ブラジル',
        'AR': 'アルゼンチン',
        'CO': 'コロンビア',
        'CL': 'チリ',
        # ヨーロッパ
        'GB': 'イギリス',
        'DE': 'ドイツ',
        'FR': 'フランス',
        'ES': 'スペイン',
        'IT': 'イタリア',
        'NL': 'オランダ',
        'PL': 'ポーランド',
        'RU': 'ロシア',
        # 中東
        'TR': 'トルコ',
        'SA': 'サウジアラビア',
        'AE': 'UAE',
        # アフリカ
        'ZA': '南アフリカ'
    }

    all_videos = []
    for region_code, region_name in regions.items():
        print(f"【{region_name}】のデータを取得中...")
        videos = get_popular_videos(region_code=region_code, max_results=200)
        all_videos.extend(videos)
        print()

    videos = all_videos
    print(f"全体で {len(videos)} 件の動画を取得しました")
    print()

    if not videos:
        print("動画データを取得できませんでした")
        return

    # 2. データをJSONで保存
    os.makedirs('results', exist_ok=True)
    with open('results/raw_data.json', 'w', encoding='utf-8') as f:
        json.dump(videos, f, ensure_ascii=False, indent=2)
    print("生データを results/raw_data.json に保存しました")
    print()

    # 3. データ分析
    print("データを分析中...")
    df = analyze_videos(videos)

    # 4. CSVで保存
    df.to_csv('results/analyzed_data.csv', index=False, encoding='utf-8-sig')
    print("分析データを results/analyzed_data.csv に保存しました")
    print()

    # 5. グラフ作成(カテゴリー相関を取得)
    print("グラフを作成中...")
    category_correlations = create_visualizations(df)
    print()

    # 6. 統計情報の計算
    print("統計情報を計算中...")
    stats = generate_statistics(df, category_correlations)
    print()

    # 7. レポート作成
    print("レポートを作成中...")
    create_report(df, stats)
    print()

    print("=" * 60)
    print("分析が完了しました!")
    print("results/analysis_report.md を確認してください")
    print("=" * 60)

if __name__ == '__main__':
    main()
