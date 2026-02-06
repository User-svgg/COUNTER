import unittest

from store_app import Client, Employee, EmployeeStatus, Product, Store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.store.add_product(Product("P1", "Produit 1", 100, 5))
        self.store.add_product(Product("P2", "Produit 2", 50, 5))
        self.store.add_client(Client("C1", "Client", max_distinct_items=1, max_cart_value=120))
        self.store.add_employee(Employee("E1", "Actif", EmployeeStatus.ACTIVE))
        self.store.add_employee(Employee("E2", "Suspendu", EmployeeStatus.SUSPENDED))

    def test_cart_restriction_distinct_items(self):
        self.store.add_to_cart("C1", "P1", 1)
        with self.assertRaises(ValueError):
            self.store.add_to_cart("C1", "P2", 1)

    def test_cart_restriction_max_value(self):
        with self.assertRaises(ValueError):
            self.store.add_to_cart("C1", "P1", 2)

    def test_restock_requires_active_employee(self):
        with self.assertRaises(PermissionError):
            self.store.restock_product("E2", "P1", 1)

        self.store.restock_product("E1", "P1", 3)
        self.assertEqual(self.store.products["P1"].stock, 8)


if __name__ == "__main__":
    unittest.main()
