from dataclasses import dataclass


@dataclass(frozen=True)
class FindBy:
    by: str
    value: str

    @property
    def locator(self):
        return self.by, self.value


class FindAll(FindBy):
    """Коллекция по одному локатору (List<WebElement> в Java)."""


class ElementProxy:
    def __init__(self, context, locator):
        self.context = context
        self.locator = locator

    def resolve(self):
        return self.context.find_element(*self.locator)

    def __getattr__(self, name):
        return getattr(self.resolve(), name)


class ElementsProxy:
    def __init__(self, context, locator):
        self.context = context
        self.locator = locator

    def _items(self):
        return self.context.find_elements(*self.locator)

    def __iter__(self):
        return iter(self._items())

    def __len__(self):
        return len(self._items())

    def __getitem__(self, index):
        return self._items()[index]


class PageFactory:
    @staticmethod
    def init_elements(context, target):
        # Объявления подкласса имеют приоритет над унаследованными.
        for cls in reversed(type(target).__mro__):
            for name, field in vars(cls).items():
                if isinstance(field, FindBy):
                    proxy = ElementsProxy if isinstance(field, FindAll) else ElementProxy
                    setattr(target, name, proxy(context, field.locator))
