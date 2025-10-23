"""
noteテストページ作成スクリプト
"""
import os
from datetime import datetime
from dotenv import load_dotenv
from note_client import NotePlaywrightClient


def create_test_page():
    """テストページを作成"""
    # 環境変数から認証情報を読み込み
    load_dotenv()

    email = os.getenv("NOTE_EMAIL")
    password = os.getenv("NOTE_PASSWORD")

    if not email or not password:
        print("エラー: .envファイルにNOTE_EMAILとNOTE_PASSWORDを設定してください")
        return

    # 現在時刻を取得
    now = datetime.now()
    timestamp = now.strftime("%Y年%m月%d日 %H:%M")

    # テストページの内容
    title = f"【テスト投稿】Playwright動作確認 - {timestamp}"

    content = f"""# Playwright動作確認テスト

このページは、Pythonの**Playwright**を使用して自動投稿されたテストページです。

## テスト情報

- **投稿日時**: {timestamp}
- **投稿方法**: Python + Playwright
- **ブラウザ**: Chromium (Headless)

## テスト項目

### ✓ 完了した項目
1. Playwrightのインストール
2. .envファイルでの認証情報管理
3. noteへの自動ログイン
4. 記事作成フォームへのアクセス
5. タイトル・本文の入力
6. 下書き保存

### 動作確認

このテストページが正常に表示されていれば、Playwrightによる自動投稿が成功しています。

## 次のステップ

今後は、競馬予想データをこの仕組みを使って自動投稿できるようになります。

---

*このページは自動生成されたテストコンテンツです*
"""

    print("=" * 60)
    print("noteテストページ作成を開始します")
    print("=" * 60)

    # noteクライアントを使用
    with NotePlaywrightClient(
        email=email,
        password=password,
        headless=True,  # ヘッドレスモード（サーバー環境）
        slow_mo=100  # ゆっくり動作させて確認しやすく
    ) as client:
        # ログイン
        if client.login():
            print("\n" + "=" * 60)
            print("記事作成を開始します")
            print("=" * 60)

            # 記事作成（Markdown形式で投稿）
            success = client.create_article(
                title=title,
                content=content,
                publish=False,  # 下書きとして保存
                use_markdown=True,  # Markdownを有効化
                screenshot_path="test_article_preview.png"
            )

            if success:
                article_url = client.get_article_url()

                print("\n" + "=" * 60)
                print("✓ テストページの作成に成功しました！")
                print("=" * 60)
                print(f"記事URL: {article_url}")
                print(f"スクリーンショット: test_article_preview.png")
                print("\nnoteにログインして下書きを確認してください。")
                print("=" * 60)
            else:
                print("\n" + "=" * 60)
                print("✗ テストページの作成に失敗しました")
                print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("✗ ログインに失敗しました")
            print("=" * 60)


if __name__ == "__main__":
    create_test_page()
