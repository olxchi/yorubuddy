"""Stage 1: split a story's text into pages and words. No files, no AI."""

import unicodedata


def split_pages(text):
    """Turn the story text into a list of pages.

    Pages are separated by a blank line in the input file.
    """
    # Make sure every accented letter is stored the same way (see notes).
    text = unicodedata.normalize("NFC", text)

    # A blank line between pages is two newlines in a row.
    blocks = text.split("\n\n")

    pages = []
    for block in blocks:
        page = block.strip()  # drop spaces and newlines at the edges
        if page:  # skip empty blocks, e.g. from extra blank lines at the end
            pages.append(page)
    return pages


def is_word_char(ch):
    """True for letters, accent marks and digits; False for punctuation."""
    # Unicode gives every character a category. The first letter says the kind:
    # L = letter, M = mark (Yoruba tone accents), N = number, P = punctuation.
    return unicodedata.category(ch)[0] in ("L", "M", "N")


def split_token(token):
    """Split one chunk like "‘Èyí" or "yìí,’" into (before, text, after)."""
    start = 0
    while start < len(token) and not is_word_char(token[start]):
        start += 1

    end = len(token)
    while end > start and not is_word_char(token[end - 1]):
        end -= 1

    return token[:start], token[start:end], token[end:]


def split_words(page):
    """Turn one page into a list of words with their punctuation."""
    words = []
    waiting_before = ""  # punctuation-only chunks at the very start of a page

    for token in page.split():
        before, text, after = split_token(token)

        if text == "":
            # No letters at all, e.g. "...". It isn't a word, so glue it onto
            # the word before it, keeping the space so the text reads the same.
            if words:
                words[-1]["after"] += " " + token
            else:
                waiting_before += token + " "
            continue

        words.append({
            "position": len(words),
            "text": text,
            "before": waiting_before + before,
            "after": after,
        })
        waiting_before = ""

    return words


def build_story(text, title, source):
    """Turn the whole story text into the story shape the website reads."""
    pages = []
    for number, page_text in enumerate(split_pages(text), start=1):
        pages.append({
            "pageNumber": number,
            "text": page_text,  # the full page, for the voice (step 6)
            "words": split_words(page_text),
        })
    return {"title": title, "source": source, "pages": pages}
