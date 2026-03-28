"""命令列介面"""

import sys
import getpass

import click

from phantom_ink.image_stego import ImageStego
from phantom_ink.text_stego import TextStego
from phantom_ink.analyzer import StegoAnalyzer
from phantom_ink.crypto import encrypt_message, decrypt_message


def _print_dict(data: dict, indent: int = 0):
    """美化輸出字典"""
    prefix = "  " * indent
    for key, value in data.items():
        if isinstance(value, dict):
            click.echo(f"{prefix}{click.style(str(key), fg='cyan', bold=True)}:")
            _print_dict(value, indent + 1)
        else:
            click.echo(f"{prefix}{click.style(str(key), fg='yellow')}: {value}")


@click.group()
@click.version_option(package_name="phantom-ink")
def main():
    """🖋️ Phantom Ink — 隱寫術工具組

    將秘密訊息隱藏在圖片或文字中。
    """
    pass


# ── 圖片隱寫 ──────────────────────────────────────────


@main.group()
def image():
    """🖼️ 圖片隱寫術（LSB 編碼）"""
    pass


@image.command()
@click.option("-i", "--input", "input_path", required=True, help="輸入圖片路徑")
@click.option("-m", "--message", required=True, help="要隱藏的訊息")
@click.option("-o", "--output", "output_path", required=True, help="輸出圖片路徑")
@click.option("--encrypt", is_flag=True, help="使用 AES-256 加密訊息")
def encode(input_path, message, output_path, encrypt):
    """將訊息隱藏在圖片中"""
    try:
        if encrypt:
            password = getpass.getpass("請輸入加密密碼: ")
            password2 = getpass.getpass("請再次輸入密碼: ")
            if password != password2:
                click.echo(click.style("錯誤：兩次密碼不一致", fg="red"))
                sys.exit(1)
            message = encrypt_message(message, password)

        stego = ImageStego()
        result = stego.encode(input_path, message, output_path)

        click.echo(click.style("\n✅ 訊息已成功隱藏！\n", fg="green", bold=True))
        _print_dict(result)

    except Exception as e:
        click.echo(click.style(f"\n❌ 錯誤: {e}", fg="red"))
        sys.exit(1)


@image.command()
@click.option("-i", "--input", "input_path", required=True, help="含有隱藏訊息的圖片路徑")
@click.option("--decrypt", is_flag=True, help="解密訊息（需要密碼）")
def decode(input_path, decrypt):
    """從圖片中提取隱藏訊息"""
    try:
        stego = ImageStego()
        message = stego.decode(input_path)

        if decrypt:
            password = getpass.getpass("請輸入解密密碼: ")
            message = decrypt_message(message, password)

        click.echo(click.style("\n🔓 提取的訊息:\n", fg="green", bold=True))
        click.echo(message)

    except Exception as e:
        click.echo(click.style(f"\n❌ 錯誤: {e}", fg="red"))
        sys.exit(1)


# ── 文字隱寫 ──────────────────────────────────────────


@main.group()
def text():
    """📝 文字隱寫術（零寬字元）"""
    pass


@text.command()
@click.option("-c", "--cover", required=True, help="掩護文字")
@click.option("-m", "--message", required=True, help="要隱藏的秘密訊息")
@click.option("--encrypt", is_flag=True, help="使用 AES-256 加密訊息")
def encode(cover, message, encrypt):
    """將訊息隱藏在文字中"""
    try:
        if encrypt:
            password = getpass.getpass("請輸入加密密碼: ")
            message = encrypt_message(message, password)

        stego = TextStego()
        result = stego.encode(cover, message)

        click.echo(click.style("\n✅ 訊息已成功隱藏！\n", fg="green", bold=True))
        click.echo(f"輸出文字: {result}")
        click.echo(f"\n💡 提示：上面的文字看起來跟原文一樣，但已經包含了秘密訊息！")

    except Exception as e:
        click.echo(click.style(f"\n❌ 錯誤: {e}", fg="red"))
        sys.exit(1)


@text.command()
@click.option("-t", "--text", "stego_text", required=True, help="包含隱藏訊息的文字")
@click.option("--decrypt", is_flag=True, help="解密訊息（需要密碼）")
def decode(stego_text, decrypt):
    """從文字中提取隱藏訊息"""
    try:
        stego = TextStego()
        message = stego.decode(stego_text)

        if decrypt:
            password = getpass.getpass("請輸入解密密碼: ")
            message = decrypt_message(message, password)

        click.echo(click.style("\n🔓 提取的訊息:\n", fg="green", bold=True))
        click.echo(message)

    except Exception as e:
        click.echo(click.style(f"\n❌ 錯誤: {e}", fg="red"))
        sys.exit(1)


# ── 分析 ──────────────────────────────────────────────


@main.group()
def analyze():
    """📊 隱寫分析工具"""
    pass


@analyze.command(name="image")
@click.option("-i", "--input", "input_path", required=True, help="要分析的圖片路徑")
def analyze_image(input_path):
    """分析圖片是否含有隱藏訊息"""
    try:
        analyzer = StegoAnalyzer()
        result = analyzer.analyze_image(input_path)

        click.echo(click.style("\n📊 圖片隱寫分析報告\n", fg="cyan", bold=True))
        _print_dict(result)

    except Exception as e:
        click.echo(click.style(f"\n❌ 錯誤: {e}", fg="red"))
        sys.exit(1)


@analyze.command(name="text")
@click.option("-t", "--text", "input_text", required=True, help="要分析的文字")
def analyze_text(input_text):
    """分析文字是否含有隱藏訊息"""
    try:
        analyzer = StegoAnalyzer()
        result = analyzer.analyze_text(input_text)

        click.echo(click.style("\n📊 文字隱寫分析報告\n", fg="cyan", bold=True))
        _print_dict(result)

    except Exception as e:
        click.echo(click.style(f"\n❌ 錯誤: {e}", fg="red"))
        sys.exit(1)


if __name__ == "__main__":
    main()
