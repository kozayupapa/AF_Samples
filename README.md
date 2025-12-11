# AlphaEarth Foundations サンプルプログラム

Google Earth Engine (GEE) の AlphaEarth Foundations (AEF) を活用した地理空間情報分析のサンプルプロジェクトです。

## プロジェクト概要

このプロジェクトは、AlphaEarth Foundations の衛星埋め込みデータセット（GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL）を使用した以下の地理空間分析機能の原理検討を目的としています。

### 実装済みの機能

1. **年次変化の可視化** ✅: 2 つの異なる年の衛星データを比較し、地表の変化を検出
2. **建物検出（キプロス）** ✅: 参照地点との類似度に基づいて建物をポリゴンとして検出
3. **農地検出（熊本）** ✅: 水田と畑を別々に検出し、ポリゴンとして出力

### 実装予定の機能

1. **高変化ホットスポットの検出**: 特定領域内で大きな変化が発生した場所を特定
2. **類似地点の検索（セマンティック検索）**: 参照地点と類似した地理空間特性を持つ場所を検索

## AlphaEarth Foundations について

AlphaEarth Foundations (AEF) は、地球の陸地と沿岸水のすべての 10 メートルピクセルに対して、64 次元の数値表現（埋め込み）を提供します。

### 主な特徴

- **データ範囲**: 2017 年〜2024 年の年次データ
- **解像度**: 10 メートル
- **次元数**: 64 次元（A00〜A63 のバンド）
- **対象領域**: 地球の陸地と沿岸水

### 技術的アプローチ

本プロジェクトでは、**ベクトル類似度（ドット積）** を中心的な計算手法として使用します。AEF の埋め込みベクトルは単位長ベクトルであるため、2 つのベクトル間のドット積は類似性の指標となります。

- **ドット積 ≈ 1.0**: 高い類似性（変化が少ない）
- **ドット積 < 1.0**: 低い類似性（変化が大きい）

## 開発アプローチ

### フェーズ 1: 原理検討（現在のフェーズ）

Python Jupyter Notebook を使用した原理検証と機能の動作確認を行います。

- GEE Python API を使用した直接的な実装
- インタラクティブな分析と可視化
- アルゴリズムの検証と最適化

### フェーズ 2: フルスタックアプリケーション（将来）

検証が完了した機能を、以下の 3 層アーキテクチャで実装予定：

- **フロントエンド**: React + Mapbox GL JS
- **バックエンド**: Python + FastAPI
- **計算レイヤー**: Google Earth Engine

## 環境設定

### 前提条件

1. **Google Cloud Platform (GCP) プロジェクト**

   - GCP プロジェクトの作成
   - 課金の有効化

2. **Google Earth Engine への登録**

   - [Earth Engine 登録ページ](https://earthengine.google.com/) でプロジェクトを登録
   - 商用または非商用利用の選択

3. **必要な API の有効化**
   - Google Earth Engine API
   - Service Usage API

### サービスアカウントの設定

1. GCP コンソールでサービスアカウントを作成
2. 必要な IAM ロールを付与：

   - `roles/earthengine.writer` - Earth Engine リソース書き込み
   - `roles/serviceusage.serviceUsageConsumer` - Service Usage コンシューマー

3. JSON キーファイルをダウンロード

### Python 環境のセットアップ

```bash
# 仮想環境の作成
python -m venv venv

# 仮想環境の有効化
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 必要なパッケージのインストール
pip install -r requirements.txt
```

### 認証情報の設定

環境変数 `GOOGLE_APPLICATION_CREDENTIALS` にサービスアカウントの JSON キーファイルのパスを設定：

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/service-account-key.json"
```

**重要**: サービスアカウントキーファイルは `.gitignore` に追加し、バージョン管理にコミットしないでください。

## ディレクトリ構造

```
AF_Samples/
├── README.md                          # このファイル
├── requirements.txt                   # Python依存パッケージ
├── .gitignore                         # Git除外設定
├── notebooks/                         # Jupyter Notebooks
│   ├── 01_setup_and_authentication.ipynb    # 環境設定と認証
│   ├── 02_temporal_change_analysis.ipynb    # 年次変化分析
│   ├── 03_building_detection_cyprus.ipynb   # 建物検出（キプロス）
│   ├── 04_agriculture_detection.ipynb       # 農地検出（水田・畑）
│   ├── 03_change_hotspots.ipynb             # ホットスポット検出
│   └── 04_similarity_search.ipynb           # 類似性検索
├── src/                               # 共通ユーティリティ
│   ├── __init__.py
│   ├── gee_utils.py                   # GEE関連ユーティリティ
│   └── visualization.py               # 可視化ヘルパー関数
├── output/                            # 出力ファイル
│   └── *.geojson                     # 検出結果（GeoJSON）
└── docs/                              # ドキュメント
    ├── AlphaEarthFoundationsサンプルプログラム開発計画.md
    ├── building_detection_implementation_plan.md
    └── agriculture_detection_implementation_plan.md
```

## 使用方法

### 1. 環境の確認

```bash
# Jupyter Notebook の起動
jupyter notebook
```

### 2. ノートブックの実行順序

1. `01_setup_and_authentication.ipynb` - 環境設定と認証の確認
2. `02_temporal_change_analysis.ipynb` - 年次変化の可視化
3. `03_change_hotspots.ipynb` - ホットスポット検出
4. `04_similarity_search.ipynb` - 類似性検索

## データセット

### GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL

- **提供元**: Google DeepMind
- **解像度**: 10m
- **バンド数**: 64 (A00-A63)
- **時系列**: 2017-2024（年次）
- **データカタログ**: [Earth Engine Data Catalog](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL)

## 主要な計算手法

### ドット積による類似度計算

```python
import ee

# 2つの年の画像を取得
image_year1 = ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL') \
    .filterDate(f'{year1}-01-01', f'{year1}-12-31') \
    .mosaic()

image_year2 = ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL') \
    .filterDate(f'{year2}-01-01', f'{year2}-12-31') \
    .mosaic()

# ドット積による類似度計算
dot_product = image_year1.multiply(image_year2).reduce(ee.Reducer.sum())

# 変化の大きさ（1 - 類似度）
change_magnitude = ee.Image(1).subtract(dot_product)
```

## 参考資料

### 公式ドキュメント

- [Earth Engine Python API](https://developers.google.com/earth-engine/guides/python_install)
- [AlphaEarth Foundations](https://deepmind.google/discover/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/)
- [Satellite Embedding Dataset](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL)

### チュートリアル

- [Introduction to the Satellite Embedding Dataset](https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-01-introduction)
- [Similarity Search with Satellite Embedding](https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-05-similarity-search)

## ライセンス

このプロジェクトはサンプルコードです。使用する際は Google Earth Engine の利用規約に従ってください。

## 貢献

このプロジェクトは原理検討段階です。問題や改善提案がある場合は、Issue を作成してください。

## 注意事項

- Google Earth Engine の使用にはクラウドプロジェクトの登録が必要です
- 大規模な計算を実行する際は、GEE の使用量制限に注意してください
- サービスアカウントキーは決して公開リポジトリにコミットしないでください

## バージョン履歴

- **v0.1.0** (2025-10-19): 初期リリース - Jupyter Notebook による原理検討フェーズ
