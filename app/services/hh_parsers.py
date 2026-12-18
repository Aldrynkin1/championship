from html.parser import HTMLParser


class _JsonLdParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: list[str] = []
        self._active = False
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "script":
            attributes = dict(attrs)
            if (attributes.get("type") or "").lower() == "application/ld+json":
                self._active = True
                self._parts = []

    def handle_data(self, data: str) -> None:
        if self._active:
            self._parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._active:
            self.blocks.append("".join(self._parts))
            self._active = False


class _VacancyFactsParser(HTMLParser):
    _FIELD_KEYS = {
        "vacancy-salary",
        "work-schedule-by-days-text",
        "working-hours-text",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.fields: dict[str, str] = {}
        self._active_field: str | None = None
        self._depth = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._active_field is None:
            field = dict(attrs).get("data-qa")
            if field in self._FIELD_KEYS:
                self._active_field = field
                self._depth = 1
                self._parts = []
        else:
            self._depth += 1

    def handle_data(self, data: str) -> None:
        if self._active_field is not None:
            self._parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self._active_field is None:
            return
        self._depth -= 1
        if self._depth == 0:
            value = " ".join("".join(self._parts).split())
            if value:
                self.fields.setdefault(self._active_field, value)
            self._active_field = None
            self._parts = []


class _TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip_tags: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._skip_tags:
            self._skip_tags.append(tag)
        elif tag in {"script", "style", "svg"} or dict(attrs).get("aria-hidden") == "true":
            self._skip_tags.append(tag)
        elif tag in {"br", "p", "li", "div", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self._skip_tags:
            if tag in self._skip_tags:
                index = len(self._skip_tags) - 1 - self._skip_tags[::-1].index(tag)
                del self._skip_tags[index:]
        elif tag in {"p", "li", "div", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip_tags:
            self.parts.append(data)


class _SearchResultsParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items: list[dict[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            attributes = dict(attrs)
            if attributes.get("data-qa") == "serp-item__title":
                self._href = attributes.get("href")
                self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._href is not None:
            title = " ".join("".join(self._text).split())
            self.items.append({"href": self._href, "title": title})
            self._href = None
            self._text = []
