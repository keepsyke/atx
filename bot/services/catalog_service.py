from __future__ import annotations

from config import PRODUCTS, Product, Tariff, get_product_by_code, get_tariff


class CatalogService:
    def list_products(self) -> list[Product]:
        return PRODUCTS

    def get_product(self, code: str) -> Product | None:
        return get_product_by_code(code)

    def get_tariff(self, product_code: str, days: int) -> Tariff | None:
        return get_tariff(product_code, days)
