"""Sharp vector emojis everywhere.

The system 'Noto Color Emoji' font is a bitmap font (136 px) and looks blurry/pixelated when emojis are drawn big.
assets/emoji holds the vector (COLRv1/SVG) build of Noto Color Emoji; inject() links it into every page under the
family 'EVEmoji' (replacing every 'Noto Color Emoji' reference) and appends it to every font stack, so emojis
inside normal text are vector too. Pages must wait for document.fonts.ready before the screenshot (see wait()).
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = "file://" + os.path.join(ROOT, "assets", "emoji", "emoji.css")
LINK = f'<link rel="stylesheet" href="{CSS}">'


def inject(html):
    html = (html.replace("'Noto Color Emoji'", "'EVEmoji'").replace("sans-serif", "sans-serif,'EVEmoji'")
            .replace("Georgia,serif", "Georgia,serif,'EVEmoji'"))
    if "<head>" in html:
        return html.replace("<head>", "<head>" + LINK, 1)
    return LINK + html


def wait(pg):
    pg.evaluate("document.fonts.ready.then(() => true)")
    pg.wait_for_timeout(150)
