from dataclasses import dataclass


@dataclass
class EbookInfo:
    """1 冊分のメタデータ（`calibredb list -f` の列と対応）。"""

    ebook_id: str
    title: str = ""
    authors: str = ""
    tags: str = ""
    timestamp: str = ""
    formats: str = ""
    identifiers: str = ""
    isbn: str = ""
    pubdate: str = ""
    publisher: str = ""
    uuid: str = ""
