# note自動投稿システム

Python + Playwrightを使用したnoteへの自動投稿システムです。

## 機能

- ✅ メール/パスワードでのログイン認証
- ✅ Markdown形式のテキスト自動変換
- ✅ 見出し画像のアップロード
- ✅ 下書き保存・公開投稿
- ✅ 競馬予想データとの連携可能

## ファイル構成

```
~/notes/
├── .env                          # 認証情報（Git管理外）
├── note_client.py                # Playwrightクライアント本体
├── test_note_post.py             # 基本的なテスト投稿
├── test_header_image_post.py     # 見出し画像付きテスト投稿
├── create_test_image.py          # テスト画像生成ツール
├── test_header_image.jpg         # サンプル見出し画像
└── README.md                     # このファイル
```

## セットアップ

### 1. 必要なライブラリのインストール

```bash
pip install playwright python-dotenv markdown pillow
playwright install chromium
```

### 2. 認証情報の設定

`.env`ファイルに以下を記載：

```bash
NOTE_EMAIL=your_email@example.com
NOTE_PASSWORD=your_password
```

## 使用例

### 基本的な投稿

```python
from note_client import NotePlaywrightClient
import os
from dotenv import load_dotenv

load_dotenv()

with NotePlaywrightClient(
    os.getenv("NOTE_EMAIL"),
    os.getenv("NOTE_PASSWORD"),
    headless=True
) as client:
    if client.login():
        client.create_article(
            title="記事タイトル",
            content="記事本文",
            publish=False  # 下書き
        )
```

### Markdown形式で投稿

```python
with NotePlaywrightClient(
    os.getenv("NOTE_EMAIL"),
    os.getenv("NOTE_PASSWORD"),
    headless=True
) as client:
    if client.login():
        client.create_article(
            title="Markdown記事",
            content="""# 見出し1

## 見出し2

- リスト1
- リスト2

**太字テキスト**
""",
            publish=True,
            use_markdown=True  # Markdown有効化
        )
```

### 見出し画像付きで投稿

```python
with NotePlaywrightClient(
    os.getenv("NOTE_EMAIL"),
    os.getenv("NOTE_PASSWORD"),
    headless=True
) as client:
    if client.login():
        client.create_article(
            title="画像付き記事",
            content="...",
            publish=True,
            use_markdown=True,
            header_image_path="/path/to/image.jpg"  # 見出し画像
        )
```

## テストスクリプトの実行

```bash
# 基本的なテスト投稿
python test_note_post.py

# 見出し画像付きテスト投稿
python test_header_image_post.py
```

## 競馬予想との連携例

```python
from note_client import NotePlaywrightClient
import os
from dotenv import load_dotenv

def post_race_prediction(race_data):
    """競馬予想をnoteに投稿"""
    load_dotenv()

    # 記事内容を生成
    content = f"""# {race_data['race_name']} AI予想

## 予想結果

- **◎本命**: {race_data['predictions'][0]['horse_name']}
- **○対抗**: {race_data['predictions'][1]['horse_name']}
- **△単穴**: {race_data['predictions'][2]['horse_name']}

## 買い目

{race_data['betting_strategy']}

---
*この予想はAI分析に基づいています*
"""

    with NotePlaywrightClient(
        os.getenv("NOTE_EMAIL"),
        os.getenv("NOTE_PASSWORD"),
        headless=True
    ) as client:
        if client.login():
            client.create_article(
                title=f"{race_data['race_name']} AI予想",
                content=content,
                publish=True,
                use_markdown=True,
                header_image_path=race_data.get('image_path')
            )

# 使用例
race_data = {
    'race_name': '有馬記念',
    'predictions': [
        {'horse_name': 'ドウデュース', 'confidence': 0.85},
        {'horse_name': 'イクイノックス', 'confidence': 0.75},
        {'horse_name': 'ジャスティンパレス', 'confidence': 0.65}
    ],
    'betting_strategy': '3連複: 1-2-3, 1-2-5',
    'image_path': '/path/to/race_image.jpg'
}

post_race_prediction(race_data)
```

## 注意事項

- ⚠️ `.env`ファイルは**絶対にGitにコミットしない**でください
- ⚠️ noteの利用規約を遵守してください
- ⚠️ 過度な自動投稿はアカウント停止のリスクがあります
- ⚠️ パスワードは定期的に変更することを推奨します

## セキュリティ推奨事項

1. noteのパスワードを変更
2. 二段階認証の設定
3. `.gitignore`に`.env`を追加

## ライセンス

このプロジェクトは個人利用を想定しています。
