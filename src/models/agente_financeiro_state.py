from typing import TypedDict


class AgenteFinanceiroState(TypedDict):
    messages: list
    noticias: list[str]
    ticker: str
    analises: list[str]
