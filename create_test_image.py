"""
テスト用の見出し画像を作成
"""
from PIL import Image, ImageDraw, ImageFont
import os


def create_header_image(output_path: str = "test_header_image.jpg"):
    """見出し画像を作成"""
    # 画像サイズ (noteの推奨: 1280x670)
    width = 1280
    height = 670

    # 背景グラデーション
    image = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(image)

    # グラデーション背景を作成
    for y in range(height):
        # 青から紫へのグラデーション
        r = int(100 + (y / height) * 100)
        g = int(150 - (y / height) * 50)
        b = int(200 + (y / height) * 55)
        draw.rectangle([(0, y), (width, y + 1)], fill=(r, g, b))

    # テキストを追加
    try:
        # システムフォントを使用（サイズ大きめ）
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 80)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
    except:
        # フォントが見つからない場合はデフォルト
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # タイトルテキスト
    title_text = "Playwright Test"
    subtitle_text = "Note Header Image Sample"

    # テキストの位置を計算（中央揃え）
    title_bbox = draw.textbbox((0, 0), title_text, font=font_large)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (width - title_width) // 2
    title_y = height // 2 - 80

    subtitle_bbox = draw.textbbox((0, 0), subtitle_text, font=font_small)
    subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
    subtitle_x = (width - subtitle_width) // 2
    subtitle_y = title_y + 100

    # テキストを描画（白色、影付き）
    # 影
    draw.text((title_x + 3, title_y + 3), title_text, fill=(50, 50, 50), font=font_large)
    draw.text((subtitle_x + 2, subtitle_y + 2), subtitle_text, fill=(50, 50, 50), font=font_small)

    # メインテキスト
    draw.text((title_x, title_y), title_text, fill=(255, 255, 255), font=font_large)
    draw.text((subtitle_x, subtitle_y), subtitle_text, fill=(255, 255, 255), font=font_small)

    # 装飾的な要素を追加
    # 角に円を描画
    circle_radius = 30
    draw.ellipse([20, 20, 20 + circle_radius * 2, 20 + circle_radius * 2],
                 fill=(255, 255, 255, 128))
    draw.ellipse([width - 20 - circle_radius * 2, 20, width - 20, 20 + circle_radius * 2],
                 fill=(255, 255, 255, 128))

    # 画像を保存
    image.save(output_path, 'JPEG', quality=95)
    print(f"見出し画像を作成しました: {output_path}")
    print(f"サイズ: {width}x{height}")

    return output_path


if __name__ == "__main__":
    create_header_image()
