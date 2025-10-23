"""
note投稿用Playwrightクライアント
"""
from playwright.sync_api import sync_playwright, Page, Browser
from typing import Optional
import time
import os
import re
from dotenv import load_dotenv
import markdown


class NotePlaywrightClient:
    """PlaywrightでnoteへPython経由で記事を投稿するクライアント"""

    def __init__(
        self,
        email: str,
        password: str,
        headless: bool = True,
        slow_mo: int = 0
    ):
        """
        初期化

        Args:
            email: noteのログインメールアドレス
            password: noteのログインパスワード
            headless: Trueでヘッドレスモード（ブラウザ非表示）
            slow_mo: 動作の遅延時間（ms）、デバッグ時は100-500推奨
        """
        self.email = email
        self.password = password
        self.headless = headless
        self.slow_mo = slow_mo
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None

    def __enter__(self):
        """コンテキストマネージャー対応"""
        self.setup()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """コンテキストマネージャー対応"""
        self.close()

    def setup(self):
        """ブラウザをセットアップ"""
        print("ブラウザを起動中...")
        self.playwright = sync_playwright().start()

        # Chromiumを使用
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            slow_mo=self.slow_mo
        )

        # コンテキスト作成
        context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )

        self.page = context.new_page()
        print("ブラウザの起動が完了しました")

    def login(self) -> bool:
        """
        noteにログイン

        Returns:
            ログインに成功したかどうか
        """
        try:
            print("ログインページにアクセス中...")
            self.page.goto("https://note.com/login", wait_until="networkidle")

            # メールアドレス入力
            print("メールアドレスを入力中...")
            email_input = self.page.locator('#email')
            email_input.fill(self.email)

            # パスワード入力
            print("パスワードを入力中...")
            password_input = self.page.locator('#password')
            password_input.fill(self.password)

            # ログインボタンをクリック
            print("ログインボタンをクリック...")
            login_button = self.page.locator('button:has-text("ログイン")')
            login_button.click()

            # ログイン完了待機（URLの変化を確認）
            print("ログイン処理を待機中...")
            self.page.wait_for_url(
                lambda url: "login" not in url,
                timeout=15000
            )

            print("✓ ログインに成功しました")
            return True

        except Exception as e:
            print(f"✗ ログインエラー: {e}")
            # デバッグ用スクリーンショット
            self.page.screenshot(path="login_error.png")
            print("エラースクリーンショットを login_error.png に保存しました")
            return False

    def _markdown_to_note_html(self, md_text: str) -> str:
        """
        MarkdownをnoteエディタのHTML形式に変換

        Args:
            md_text: Markdownテキスト

        Returns:
            note用HTML
        """
        # Markdownライブラリで基本変換
        html = markdown.markdown(md_text, extensions=['extra', 'nl2br'])

        # noteエディタ用に調整（h1 -> h2に変換など）
        html = html.replace('<h1>', '<h2>').replace('</h1>', '</h2>')

        # pタグにclassを追加（noteの形式に合わせる）
        html = re.sub(r'<p>', '<p class="paragraph">', html)

        return html

    def create_article(
        self,
        title: str,
        content: str,
        publish: bool = False,
        use_markdown: bool = False,
        header_image_path: Optional[str] = None,
        screenshot_path: Optional[str] = None
    ) -> bool:
        """
        記事を作成

        Args:
            title: 記事タイトル
            content: 記事本文（use_markdown=TrueならMarkdown形式）
            publish: Trueで公開、Falseで下書き
            use_markdown: TrueならMarkdownをHTMLに変換
            header_image_path: 見出し画像のパス（オプション）
            screenshot_path: スクリーンショット保存パス

        Returns:
            作成に成功したかどうか
        """
        try:
            print("\n記事作成ページに移動中...")
            self.page.goto("https://note.com/new", wait_until="networkidle")

            time.sleep(2)

            # タイトル入力
            print("タイトルを入力中...")
            title_input = self.page.locator(
                'textarea[placeholder*="タイトル"], input[placeholder*="タイトル"]'
            ).first
            title_input.fill(title)

            # 見出し画像をアップロード（オプション）
            if header_image_path:
                print(f"見出し画像をアップロード中: {header_image_path}")
                try:
                    # 画像追加ボタンを探してクリック
                    image_button = self.page.locator('button[aria-label="画像を追加"]')
                    if image_button.count() > 0:
                        image_button.click()
                        time.sleep(1)

                        # 「画像をアップロード」オプションをクリック
                        upload_option = self.page.locator('text=画像をアップロード')
                        if upload_option.count() > 0:
                            # ファイルチューザーのイベントを待機
                            with self.page.expect_file_chooser() as fc_info:
                                upload_option.click()
                            file_chooser = fc_info.value
                            file_chooser.set_files(header_image_path)

                            # アップロード完了を待機
                            print("画像アップロード処理を待機中...")
                            time.sleep(3)

                            # クロップモーダルの「保存」ボタンをクリック
                            # role="button"とname="保存"で特定
                            save_button = self.page.get_by_role("button", name="保存")
                            if save_button.count() > 0:
                                save_button.first.click()
                                time.sleep(2)
                                print("✓ 見出し画像をアップロードしました")
                            else:
                                print("警告: 保存ボタンが見つかりませんでした")
                        else:
                            print("警告: 画像アップロードオプションが見つかりませんでした")
                    else:
                        print("警告: 画像追加ボタンが見つかりませんでした")
                except Exception as e:
                    print(f"警告: 見出し画像のアップロードに失敗: {e}")

            # 本文入力エリアを探す
            print("本文を入力中...")

            # エディタをクリックしてフォーカス
            content_editor = self.page.locator(
                'div[contenteditable="true"]'
            ).first

            content_editor.click()
            time.sleep(0.5)

            # 本文を入力
            if use_markdown:
                # MarkdownをHTMLに変換してinnerHTMLとして設定
                print("Markdownを変換中...")
                html_content = self._markdown_to_note_html(content)

                # JavaScriptでHTMLを設定
                self.page.evaluate(f"""
                    const editor = document.querySelector('div[contenteditable="true"]');
                    editor.innerHTML = {repr(html_content)};
                """)
            else:
                # プレーンテキストとして入力
                content_editor.fill(content)

            # スクリーンショット取得（オプション）
            if screenshot_path:
                print(f"スクリーンショットを保存中: {screenshot_path}")
                self.page.screenshot(path=screenshot_path)

            time.sleep(2)

            if publish:
                # 公開ボタンをクリック
                print("記事を公開中...")

                publish_button = self.page.locator(
                    'button:has-text("公開に進む")'
                ).first

                publish_button.click()

                # 確認ダイアログがある場合
                time.sleep(2)
                try:
                    confirm_button = self.page.locator(
                        'button:has-text("公開する")'
                    )
                    if confirm_button.count() > 0:
                        confirm_button.first.click()
                        time.sleep(2)
                except:
                    pass

                print("✓ 記事を公開しました")
            else:
                # 下書き保存ボタンを明示的にクリック
                print("下書き保存ボタンをクリック中...")
                save_draft_button = self.page.locator('button:has-text("下書き保存")')
                save_draft_button.click()

                # 保存完了を待機
                time.sleep(3)
                print("✓ 記事を下書きとして保存しました")

            # 記事URLを取得
            article_url = self.page.url
            print(f"記事URL: {article_url}")

            return True

        except Exception as e:
            print(f"✗ 記事作成エラー: {e}")
            # エラー時のスクリーンショット
            self.page.screenshot(path="create_article_error.png")
            print("エラースクリーンショットを create_article_error.png に保存しました")
            return False

    def get_article_url(self) -> Optional[str]:
        """
        現在のページのURLを取得（記事URL）

        Returns:
            記事URL
        """
        return self.page.url

    def close(self):
        """ブラウザを閉じる"""
        print("\nブラウザを終了中...")
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        print("ブラウザを終了しました")


def main():
    """メイン処理"""
    # 環境変数から認証情報を読み込み
    load_dotenv()

    email = os.getenv("NOTE_EMAIL")
    password = os.getenv("NOTE_PASSWORD")

    if not email or not password:
        print("エラー: .envファイルにNOTE_EMAILとNOTE_PASSWORDを設定してください")
        return

    # noteクライアントを使用
    with NotePlaywrightClient(
        email=email,
        password=password,
        headless=False,  # デバッグ時はFalse（ブラウザを表示）
        slow_mo=100  # デバッグ時は100-500
    ) as client:
        # ログイン
        if client.login():
            # 記事作成
            client.create_article(
                title="Playwright テスト投稿",
                content="""# Playwrightテスト

これはPythonのPlaywrightを使用したテスト投稿です。

## テスト内容
- ログイン機能
- 記事作成機能
- 下書き保存機能

**動作確認が完了しました。**
""",
                publish=False,  # 下書きとして保存
                screenshot_path="article_preview.png"
            )


if __name__ == "__main__":
    main()
