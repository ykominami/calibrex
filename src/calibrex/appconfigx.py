from copy import deepcopy

from yklibpy.config.appconfig import AppConfig


class AppConfigx(AppConfig):
    """`calibrex` 用の設定キーと既定フィールドを定義する。"""

    file_type_dict = {**AppConfig.file_type_dict, AppConfig.FILE_TYPE_YAML: ".yaml"}
    file_type_reverse_dict = {ext_name: file_type for file_type, ext_name in file_type_dict.items()}
    file_synonym_dict = {
        **AppConfig.file_synonym_dict,
        ".yml": ".yaml",
    }
    file_assoc = deepcopy(AppConfig.file_assoc)
    directory_assoc = deepcopy(AppConfig.directory_assoc)

    KEY_PROGRAM_CALIBREDB = "program_calibredb"
    KEY_FIELDS = "fields"

    FIELDS: list[str] = [
        "title",
        "authors",
        "tags",
        "timestamp",
        "formats",
        "identifiers",
        "isbn",
        "pubdate",
        "publisher",
        "uuid",
    ]
