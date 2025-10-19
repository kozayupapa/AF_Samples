#!/bin/bash

# AlphaEarth Foundations 環境変数設定スクリプト
# 使用方法: source setup_env.sh

# .env ファイルのパス
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"

# .env ファイルの存在確認
if [ ! -f "$ENV_FILE" ]; then
    echo "✗ Error: .env file not found at: $ENV_FILE"
    echo "  Please create .env file with your credentials"
    return 1 2>/dev/null || exit 1
fi

# .env ファイルから環境変数を読み込み
# set -a: 以降の全ての変数を自動的にexportする
set -a
source "$ENV_FILE"
set +a

# チルダ展開を手動で行う（必要な場合）
if [[ "$GOOGLE_APPLICATION_CREDENTIALS" == ~* ]]; then
    export GOOGLE_APPLICATION_CREDENTIALS="${GOOGLE_APPLICATION_CREDENTIALS/#\~/$HOME}"
fi

# 確認
echo "============================================"
echo "Environment variables set:"
echo "  GCP_PROJECT_ID: $GCP_PROJECT_ID"
echo "  GOOGLE_APPLICATION_CREDENTIALS: $GOOGLE_APPLICATION_CREDENTIALS"
echo "============================================"

# 認証情報ファイルの存在確認
if [ -f "$GOOGLE_APPLICATION_CREDENTIALS" ]; then
    echo "✓ Credentials file found"
else
    echo "✗ Credentials file not found at: $GOOGLE_APPLICATION_CREDENTIALS"
    echo "  Please check the path"
fi

echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
