#!/bin/bash

# 環境変数を設定
source setup_env.sh

# 仮想環境をアクティベート
source venv/bin/activate

# Jupyter Notebookを起動
jupyter notebook
