# Bank Account

### Python OOP Project

A simple bank account simulation built with Python using Object-Oriented Programming principles.

## Features

- Create and manage bank accounts
- Deposit and withdraw funds
- Check account balance
- View transaction history
- Account holder management

## Requirements

- Python 3.8+

## Getting Started

Clone the repository:

```bash
git clone <repository-url>
cd Project_OPP
```

Run the application:

```bash
python main.py
```

## Project Structure

```
Project_OPP/
├── main.py          # Entry point
├── bank_account.py  # BankAccount class
└── README.md
```

## OOP Concepts Used

- **Classes and Objects** — each account is an instance of the `BankAccount` class
- **Encapsulation** — account data is protected through private attributes and public methods
- **Inheritance** — different account types (e.g. savings, checking) extend the base class
- **Methods** — deposit, withdraw, get_balance, and more

## Example Usage

```python
from bank_account import BankAccount

account = BankAccount(owner="John Doe", balance=1000)
account.deposit(500)
account.withdraw(200)
print(account.get_balance())  # 1300
```

## Author

benArt
