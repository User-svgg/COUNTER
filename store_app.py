from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class EmployeeStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    ON_LEAVE = "on_leave"


@dataclass
class Product:
    sku: str
    name: str
    price: float
    stock: int

    def remove_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("La quantité doit être positive.")
        if quantity > self.stock:
            raise ValueError(f"Stock insuffisant pour {self.name}.")
        self.stock -= quantity

    def add_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("La quantité doit être positive.")
        self.stock += quantity


@dataclass
class Employee:
    employee_id: str
    name: str
    status: EmployeeStatus = EmployeeStatus.ACTIVE

    def can_restock(self) -> bool:
        return self.status == EmployeeStatus.ACTIVE


@dataclass
class CartItem:
    product_sku: str
    quantity: int


@dataclass
class Client:
    client_id: str
    name: str
    max_distinct_items: int = 5
    max_cart_value: float = 500.0
    cart: Dict[str, CartItem] = field(default_factory=dict)

    def reset_cart(self) -> None:
        self.cart.clear()


class Store:
    def __init__(self) -> None:
        self.products: Dict[str, Product] = {}
        self.clients: Dict[str, Client] = {}
        self.employees: Dict[str, Employee] = {}

    def add_product(self, product: Product) -> None:
        if product.sku in self.products:
            raise ValueError(f"Produit déjà existant: {product.sku}")
        self.products[product.sku] = product

    def add_client(self, client: Client) -> None:
        if client.client_id in self.clients:
            raise ValueError(f"Client déjà existant: {client.client_id}")
        self.clients[client.client_id] = client

    def add_employee(self, employee: Employee) -> None:
        if employee.employee_id in self.employees:
            raise ValueError(f"Employé déjà existant: {employee.employee_id}")
        self.employees[employee.employee_id] = employee

    def set_employee_status(self, employee_id: str, status: EmployeeStatus) -> None:
        employee = self._get_employee(employee_id)
        employee.status = status

    def restock_product(self, employee_id: str, sku: str, quantity: int) -> None:
        employee = self._get_employee(employee_id)
        product = self._get_product(sku)
        if not employee.can_restock():
            raise PermissionError(
                f"L'employé {employee.name} n'est pas autorisé à faire le restock (status={employee.status})."
            )
        product.add_stock(quantity)

    def add_to_cart(self, client_id: str, sku: str, quantity: int) -> None:
        client = self._get_client(client_id)
        product = self._get_product(sku)

        if quantity <= 0:
            raise ValueError("La quantité doit être positive.")
        if quantity > product.stock:
            raise ValueError(f"Stock insuffisant pour {product.name}.")

        existing = client.cart.get(sku)
        current_qty = existing.quantity if existing else 0

        projected_distinct = len(client.cart) + (1 if sku not in client.cart else 0)
        if projected_distinct > client.max_distinct_items:
            raise ValueError(
                f"Panier limité à {client.max_distinct_items} produits distincts pour {client.name}."
            )

        projected_total = self.cart_total(client_id) + (quantity * product.price)

        if projected_total > client.max_cart_value:
            raise ValueError(
                f"Panier de {client.name} limité à {client.max_cart_value:.2f}€, total simulé={projected_total:.2f}€."
            )

        client.cart[sku] = CartItem(product_sku=sku, quantity=current_qty + quantity)

    def remove_from_cart(self, client_id: str, sku: str, quantity: int) -> None:
        client = self._get_client(client_id)
        if sku not in client.cart:
            raise KeyError("Ce produit n'est pas dans le panier.")
        if quantity <= 0:
            raise ValueError("La quantité doit être positive.")

        item = client.cart[sku]
        if quantity >= item.quantity:
            del client.cart[sku]
        else:
            item.quantity -= quantity

    def checkout(self, client_id: str) -> float:
        client = self._get_client(client_id)
        if not client.cart:
            raise ValueError("Le panier est vide.")

        total = 0.0
        for sku, item in client.cart.items():
            product = self._get_product(sku)
            product.remove_stock(item.quantity)
            total += item.quantity * product.price

        client.reset_cart()
        return total

    def cart_total(self, client_id: str) -> float:
        client = self._get_client(client_id)
        total = 0.0
        for sku, item in client.cart.items():
            total += self.products[sku].price * item.quantity
        return total

    def inventory_report(self) -> List[str]:
        return [
            f"{p.sku} | {p.name:<16} | {p.price:>6.2f}€ | stock={p.stock}"
            for p in sorted(self.products.values(), key=lambda x: x.sku)
        ]

    def employee_report(self) -> List[str]:
        return [
            f"{e.employee_id} | {e.name:<16} | status={e.status.value}"
            for e in sorted(self.employees.values(), key=lambda x: x.employee_id)
        ]

    def _get_product(self, sku: str) -> Product:
        if sku not in self.products:
            raise KeyError(f"Produit introuvable: {sku}")
        return self.products[sku]

    def _get_client(self, client_id: str) -> Client:
        if client_id not in self.clients:
            raise KeyError(f"Client introuvable: {client_id}")
        return self.clients[client_id]

    def _get_employee(self, employee_id: str) -> Employee:
        if employee_id not in self.employees:
            raise KeyError(f"Employé introuvable: {employee_id}")
        return self.employees[employee_id]


def demo() -> None:
    store = Store()

    store.add_product(Product("P-001", "Ordinateur", 899.99, 4))
    store.add_product(Product("P-002", "Souris", 24.50, 20))
    store.add_product(Product("P-003", "Clavier", 79.00, 10))

    store.add_client(Client("C-001", "Nora", max_distinct_items=3, max_cart_value=1200))
    store.add_employee(Employee("E-001", "Yanis", EmployeeStatus.ACTIVE))
    store.add_employee(Employee("E-002", "Ines", EmployeeStatus.SUSPENDED))

    print("\n=== Stock initial ===")
    print("\n".join(store.inventory_report()))

    store.add_to_cart("C-001", "P-001", 1)
    store.add_to_cart("C-001", "P-002", 2)
    print(f"\nTotal panier Nora: {store.cart_total('C-001'):.2f}€")

    try:
        store.restock_product("E-002", "P-001", 2)
    except Exception as exc:
        print(f"\nRestock refusé: {exc}")

    store.restock_product("E-001", "P-001", 2)
    print("\n=== Stock après restock autorisé ===")
    print("\n".join(store.inventory_report()))

    total = store.checkout("C-001")
    print(f"\nPaiement validé pour Nora: {total:.2f}€")

    print("\n=== Statut des employés ===")
    print("\n".join(store.employee_report()))

    print("\n=== Stock final ===")
    print("\n".join(store.inventory_report()))


if __name__ == "__main__":
    demo()
