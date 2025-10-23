"""
見出し画像付き記事のテスト投稿
"""
import os
from datetime import datetime
from dotenv import load_dotenv
from note_client import NotePlaywrightClient


def test_header_image_post():
    """見出し画像付き記事を投稿"""
    load_dotenv()

    email = os.getenv("NOTE_EMAIL")
    password = os.getenv("NOTE_PASSWORD")

    if not email or not password:
        print("エラー: .envファイルにNOTE_EMAILとNOTE_PASSWORDを設定してください")
        return

    # 画像ファイルパスを確認
    image_path = "/home/keiba/test_header_image.jpg"
    if not os.path.exists(image_path):
        print(f"エラー: 画像ファイルが見つかりません: {image_path}")
        return

    # 現在時刻
    now = datetime.now()
    timestamp = now.strftime("%Y年%m月%d日 %H:%M")

    # 記事内容（Markdown形式）
    title = f"【見出し画像テスト】Playwright投稿 - {timestamp}"

    content = f"""# 見出し画像付き記事のテスト

この記事は、**見出し画像**を含むテスト投稿です。

## テスト内容

- **見出し画像**: 1280x670のカスタム画像
- **投稿日時**: {timestamp}
- **投稿方法**: Python + Playwright

## 見出し画像の仕様

noteの見出し画像推奨サイズ:
- 幅: 1280px
- 高さ: 670px
- フォーマット: JPEG/PNG

## 確認項目

1. 見出し画像が正しく表示されているか
2. 画像のアスペクト比が適切か
3. Markdown形式のテキストが正しくレンダリングされているか

---

*この記事はPlaywrightで自動生成されました*
"""

    print("=" * 60)
    print("見出し画像付き記事の投稿を開始します")
    print("=" * 60)
    print(f"画像: {image_path}")
    print(f"画像ファイルサイズ: {os.path.getsize(image_path)} bytes")

    with NotePlaywrightClient(
        email=email,
        password=password,
        headless=True,
        slow_mo=100
    ) as client:
        if client.login():
            print("\n" + "=" * 60)
            print("記事作成を開始します")
            print("=" * 60)

            success = client.create_article(
                title=title,
                content=content,
                publish=False,  # 下書きとして保存
                use_markdown=True,  # Markdown有効
                header_image_path=image_path,  # 見出し画像
                screenshot_path="header_image_test_preview.png"
            )

            if success:
                article_url = client.get_article_url()

                print("\n" + "=" * 60)
                print("✓ 見出し画像付き記事の作成に成功しました！")
                print("=" * 60)
                print(f"記事URL: {article_url}")
                print(f"スクリーンショット: header_image_test_preview.png")
                print("\nnoteにログインして下書きを確認してください。")
                print("見出し画像が正しく表示されているか確認してください。")
                print("=" * 60)
            else:
                print("\n" + "=" * 60)
                print("✗ 記事の作成に失敗しました")
                print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("✗ ログインに失敗しました")
            print("=" * 60)


if __name__ == "__main__":
    test_header_image_post()
