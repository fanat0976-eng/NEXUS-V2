"""i18n — 3-language support (RU/EN/ZH)."""

LANGUAGES = {
    "ru": {
        "app_name": "NEXUS",
        "thinking": "Думаю...",
        "ready": "Готов",
        "error": "Ошибка",
        "settings": "Настройки",
        "history": "История",
        "exit": "Выход",
        "send": "Отправить",
        "input_placeholder": "Спросите что-нибудь...",
        "no_model": "Модель не найдена",
        "loading": "Загрузка модели...",
        "save": "Сохранить",
        "cancel": "Отмена",
        "language": "Язык",
        "terminal": "Терминал",
    },
    "en": {
        "app_name": "NEXUS",
        "thinking": "Thinking...",
        "ready": "Ready",
        "error": "Error",
        "settings": "Settings",
        "history": "History",
        "exit": "Exit",
        "send": "Send",
        "input_placeholder": "Ask something...",
        "no_model": "Model not found",
        "loading": "Loading model...",
        "save": "Save",
        "cancel": "Cancel",
        "language": "Language",
        "terminal": "Terminal",
    },
    "zh": {
        "app_name": "NEXUS",
        "thinking": "思考中...",
        "ready": "就绪",
        "error": "错误",
        "settings": "设置",
        "history": "历史",
        "exit": "退出",
        "send": "发送",
        "input_placeholder": "问点什么...",
        "no_model": "未找到模型",
        "loading": "加载模型中...",
        "save": "保存",
        "cancel": "取消",
        "language": "语言",
        "terminal": "终端",
    },
}

_current = "ru"


def t(key: str) -> str:
    return LANGUAGES.get(_current, LANGUAGES["ru"]).get(key, key)


def set_lang(lang: str):
    global _current
    if lang in LANGUAGES:
        _current = lang


def get_lang() -> str:
    return _current


def get_langs() -> dict:
    return {"ru": "Русский", "en": "English", "zh": "中文"}
