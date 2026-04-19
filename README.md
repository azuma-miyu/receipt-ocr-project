# レシートOCR・自動Excel転記ツール

確定申告用に、レシート画像（JPG）をGemini APIで一括読み取りし、日付・支払先・金額・勘定科目をExcelに自動転記するツールです。

## 機能

- `data/input/` フォルダ内のJPG画像を一括処理
- 100枚単位でバッチ処理し、APIレート制限に対応
- 処理済みファイルをスキップし、重複登録を防止
- 抽出結果を `data/output/receipt_data.xlsx` に出力

## 前提条件

### 1. Gemini APIキーの設定

本ツールはAPIキーをOSの環境変数から取得します。事前に以下の環境変数を設定してください。

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY = "your_api_key_here"
```

**Windows (システム環境変数として永続設定):**
```powershell
[System.Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "your_api_key_here", "User")
```

### 2. 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

## 使い方

1. `data/input/` フォルダに処理対象のレシート画像（`.jpg`）を配置します。
2. プロジェクトルートで以下のコマンドを実行します。

```bash
python src/receipt_ocr.py
```

3. 処理完了後、`data/output/receipt_data.xlsx` に結果が出力されます。

## 出力フォーマット

| ファイル名 | 日付 | 支払先 | 金額 | 中項目 | 小項目 |
|-----------|------|--------|------|--------|--------|
| receipt_001.jpg | 2025/01/15 | コーナン | 1980 | その他 | ホームセンター |

## ディレクトリ構成

```
receipt-ocr-project/
├── .gitignore
├── README.md
├── requirements.txt
├── src/
│   └── receipt_ocr.py
└── data/
    ├── input/        # 処理前のレシート画像を配置
    └── output/       # 出力Excelが生成される
```

## 注意事項

- `data/input/` および `data/output/` 内のファイルはGitの管理対象外です（個人情報保護のため）。
- APIの利用にはGemini APIキーが必要です。Google AI Studioから取得してください。
