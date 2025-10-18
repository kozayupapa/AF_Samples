#!/usr/bin/env python3
"""
環境設定のテストスクリプト

このスクリプトは以下を確認します:
1. 必要なライブラリのインポート
2. 環境変数の設定
3. Earth Engine の初期化
4. AlphaEarth Foundations データセットへのアクセス
"""

import sys
import os

def test_imports():
    """必要なライブラリのインポートテスト"""
    print("=" * 60)
    print("1. ライブラリのインポートテスト")
    print("=" * 60)

    try:
        import ee
        print("✓ earthengine-api")
    except ImportError as e:
        print(f"✗ earthengine-api: {e}")
        return False

    try:
        import google.auth
        print("✓ google-auth")
    except ImportError as e:
        print(f"✗ google-auth: {e}")
        return False

    try:
        import geemap
        print("✓ geemap")
    except ImportError as e:
        print(f"✗ geemap: {e}")
        return False

    try:
        import pandas
        print("✓ pandas")
    except ImportError as e:
        print(f"✗ pandas: {e}")
        return False

    try:
        import numpy
        print("✓ numpy")
    except ImportError as e:
        print(f"✗ numpy: {e}")
        return False

    print("\n✓ すべてのライブラリのインポートに成功しました\n")
    return True


def test_credentials():
    """認証情報の確認"""
    print("=" * 60)
    print("2. 認証情報の確認")
    print("=" * 60)

    credentials_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')

    if credentials_path:
        print(f"✓ GOOGLE_APPLICATION_CREDENTIALS: {credentials_path}")

        if os.path.exists(credentials_path):
            print("✓ 認証情報ファイルが存在します")
            return True
        else:
            print("✗ 認証情報ファイルが見つかりません")
            return False
    else:
        print("✗ GOOGLE_APPLICATION_CREDENTIALS 環境変数が設定されていません")
        print("\n以下のコマンドで設定してください:")
        print("export GOOGLE_APPLICATION_CREDENTIALS='/path/to/your/service-account-key.json'")
        return False


def test_ee_initialization(project_id):
    """Earth Engine の初期化テスト"""
    print("\n" + "=" * 60)
    print("3. Earth Engine の初期化")
    print("=" * 60)

    try:
        import ee
        import google.auth

        credentials, _ = google.auth.default(scopes=[
            'https://www.googleapis.com/auth/cloud-platform',
            'https://www.googleapis.com/auth/earthengine'
        ])

        ee.Initialize(credentials=credentials, project=project_id)
        print(f"✓ Earth Engine の初期化に成功しました (プロジェクト: {project_id})")
        return True

    except Exception as e:
        print(f"✗ Earth Engine の初期化に失敗しました: {e}")
        print("\n以下を確認してください:")
        print("1. GOOGLE_APPLICATION_CREDENTIALS が正しく設定されているか")
        print("2. サービスアカウントに必要な IAM ロールが付与されているか")
        print("   - roles/earthengine.writer")
        print("   - roles/serviceusage.serviceUsageConsumer")
        print("3. Earth Engine API が有効化されているか")
        print("4. GCP プロジェクトが Earth Engine に登録されているか")
        return False


def test_aef_access():
    """AlphaEarth Foundations データセットへのアクセステスト"""
    print("\n" + "=" * 60)
    print("4. AlphaEarth Foundations データセットへのアクセス")
    print("=" * 60)

    try:
        import ee

        collection = ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL')
        size = collection.size().getInfo()

        print(f"✓ データセットへのアクセスに成功しました")
        print(f"  画像数: {size}")

        # 最初の画像のバンド情報を取得
        first_image = collection.first()
        band_names = first_image.bandNames().getInfo()
        print(f"  バンド数: {len(band_names)}")
        print(f"  バンド名: {band_names[0]} ~ {band_names[-1]}")

        return True

    except Exception as e:
        print(f"✗ データセットへのアクセスに失敗しました: {e}")
        return False


def test_custom_utils():
    """カスタムユーティリティのインポートテスト"""
    print("\n" + "=" * 60)
    print("5. カスタムユーティリティのテスト")
    print("=" * 60)

    try:
        sys.path.append(os.path.abspath('./src'))

        from gee_utils import (
            load_aef_image,
            compute_dot_product,
            compute_change_magnitude
        )
        print("✓ gee_utils のインポート成功")

        from visualization import (
            create_map,
            add_change_layer,
            get_color_palette
        )
        print("✓ visualization のインポート成功")

        return True

    except ImportError as e:
        print(f"✗ カスタムユーティリティのインポート失敗: {e}")
        return False


def main():
    """メインテスト関数"""
    print("\n" + "=" * 60)
    print("AlphaEarth Foundations 環境設定テスト")
    print("=" * 60 + "\n")

    # プロジェクトIDの確認
    project_id = os.environ.get('GCP_PROJECT_ID')
    if not project_id:
        print("警告: GCP_PROJECT_ID 環境変数が設定されていません")
        project_id = input("GCP プロジェクト ID を入力してください: ").strip()

        if not project_id:
            print("✗ プロジェクトIDが入力されていません。テストを中止します。")
            sys.exit(1)

    print(f"使用するプロジェクト: {project_id}\n")

    # テストの実行
    results = []

    results.append(("ライブラリのインポート", test_imports()))
    results.append(("認証情報の確認", test_credentials()))

    # 認証情報が設定されている場合のみ以降のテストを実行
    if results[1][1]:
        results.append(("Earth Engine の初期化", test_ee_initialization(project_id)))

        if results[2][1]:
            results.append(("AEF データセットへのアクセス", test_aef_access()))

    results.append(("カスタムユーティリティ", test_custom_utils()))

    # 結果のサマリー
    print("\n" + "=" * 60)
    print("テスト結果サマリー")
    print("=" * 60)

    for test_name, success in results:
        status = "✓ 成功" if success else "✗ 失敗"
        print(f"{test_name}: {status}")

    # 全体の結果
    all_passed = all(result[1] for result in results)

    print("\n" + "=" * 60)
    if all_passed:
        print("✓ すべてのテストに合格しました！")
        print("\n次のステップ:")
        print("1. jupyter notebook を起動")
        print("2. notebooks/01_setup_and_authentication.ipynb を開く")
        print("3. セルを順番に実行")
    else:
        print("✗ 一部のテストが失敗しました")
        print("\nエラーメッセージを確認して、環境設定を見直してください")
    print("=" * 60)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
