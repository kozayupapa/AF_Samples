# クイックスタートガイド

このガイドでは、AlphaEarth Foundations サンプルプログラムを最速でセットアップする手順を説明します。

## 前提条件の確認

以下が完了していることを確認してください:

- [ ] Google Cloud Platform アカウントの作成
- [ ] GCP プロジェクトの作成
- [ ] Google Earth Engine への登録（[登録ページ](https://earthengine.google.com/)）
- [ ] Python 3.9+ がインストール済み

## セットアップ手順

### 1. GCP での設定

#### 1.1 必要な API を有効化

```bash
# Google Cloud SDK がインストール済みの場合
gcloud services enable earthengine.googleapis.com
gcloud services enable serviceusage.googleapis.com
```

または、[GCP コンソール](https://console.cloud.google.com/apis/library)で以下を有効化:
- Google Earth Engine API
- Service Usage API

#### 1.2 サービスアカウントの作成

```bash
# サービスアカウントの作成
gcloud iam service-accounts create earth-engine-sa \
    --display-name="Earth Engine Service Account"

# IAM ロールの付与
PROJECT_ID="your-gcp-project-id"  # 実際のプロジェクトIDに置き換え

gcloud projects add-iam-policy-binding ${PROJECT_ID} \
    --member="serviceAccount:earth-engine-sa@${PROJECT_ID}.iam.gserviceaccount.com" \
    --role="roles/earthengine.writer"

gcloud projects add-iam-policy-binding ${PROJECT_ID} \
    --member="serviceAccount:earth-engine-sa@${PROJECT_ID}.iam.gserviceaccount.com" \
    --role="roles/serviceusage.serviceUsageConsumer"

# キーファイルの生成（プロジェクトルート外に保存）
gcloud iam service-accounts keys create ~/gcp-keys/earth-engine-key.json \
    --iam-account=earth-engine-sa@${PROJECT_ID}.iam.gserviceaccount.com
```

**重要:** キーファイルは安全な場所に保存し、決してGitにコミットしないでください。

### 2. ローカル環境のセットアップ

#### 2.1 リポジトリのクローン

```bash
cd /path/to/your/workspace
git clone <repository-url>  # またはこのディレクトリに移動
cd AF_Samples
```

#### 2.2 仮想環境の作成と有効化

```bash
# 仮想環境の作成
python3 -m venv venv

# 仮想環境の有効化
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate
```

#### 2.3 依存パッケージのインストール

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 2.4 環境変数の設定

```bash
# .env ファイルの作成
cp .env.example .env

# .env ファイルを編集
# GCP_PROJECT_ID と GOOGLE_APPLICATION_CREDENTIALS を設定
```

または、シェルで直接設定:

```bash
export GCP_PROJECT_ID="your-gcp-project-id"
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/gcp-keys/earth-engine-key.json"
```

### 3. 動作確認

#### 3.1 基本的なライブラリのインポートテスト

```bash
python -c "import ee, geemap, google.auth; print('✓ Libraries OK')"
```

#### 3.2 カスタムユーティリティのテスト

```bash
python -c "import sys; sys.path.append('src'); from gee_utils import initialize_earth_engine; print('✓ Custom utils OK')"
```

#### 3.3 Earth Engine への接続テスト

```python
# Python インタラクティブシェルで実行
python
```

```python
>>> import ee
>>> import google.auth
>>> import os
>>>
>>> credentials, _ = google.auth.default(scopes=[
...     'https://www.googleapis.com/auth/cloud-platform',
...     'https://www.googleapis.com/auth/earthengine'
... ])
>>>
>>> project_id = os.environ.get('GCP_PROJECT_ID')
>>> ee.Initialize(credentials=credentials, project=project_id)
>>>
>>> # AEF データセットへのアクセステスト
>>> collection = ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL')
>>> size = collection.size().getInfo()
>>> print(f"✓ Connection successful! Image count: {size}")
>>>
>>> exit()
```

### 4. Jupyter Notebook の起動

```bash
# Jupyter Notebook の起動
jupyter notebook
```

ブラウザが開いたら、`notebooks/01_setup_and_authentication.ipynb` を開いて、セルを順番に実行してください。

## トラブルシューティング

### エラー: "Earth Engine initialization failed"

**原因:**
- `GOOGLE_APPLICATION_CREDENTIALS` が設定されていない
- サービスアカウントに必要な IAM ロールが付与されていない
- プロジェクトが Earth Engine に登録されていない

**解決方法:**
1. 環境変数を確認: `echo $GOOGLE_APPLICATION_CREDENTIALS`
2. IAM ロールを確認: GCP コンソール > IAM と管理 > IAM
3. Earth Engine の登録を確認: https://earthengine.google.com/

### エラー: "Permission denied"

**原因:**
サービスアカウントに `roles/serviceusage.serviceUsageConsumer` ロールが付与されていない

**解決方法:**
```bash
gcloud projects add-iam-policy-binding ${PROJECT_ID} \
    --member="serviceAccount:earth-engine-sa@${PROJECT_ID}.iam.gserviceaccount.com" \
    --role="roles/serviceusage.serviceUsageConsumer"
```

### エラー: "Dataset not found"

**原因:**
- プロジェクトが Earth Engine に登録されていない
- Earth Engine API が有効化されていない

**解決方法:**
1. https://earthengine.google.com/ でプロジェクトを登録
2. GCP コンソールで Earth Engine API を有効化

## 次のステップ

環境設定が完了したら、以下のノートブックを順番に実行してください:

1. ✓ `01_setup_and_authentication.ipynb` - 環境設定と認証
2. `02_temporal_change_analysis.ipynb` - 年次変化の可視化
3. `03_change_hotspots.ipynb` - ホットスポット検出
4. `04_similarity_search.ipynb` - 類似性検索

## 参考資料

- [Earth Engine Python API ドキュメント](https://developers.google.com/earth-engine/guides/python_install)
- [AlphaEarth Foundations データセット](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL)
- [geemap ドキュメント](https://geemap.org/)
