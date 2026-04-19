# SplitFlow ⚖️

A premium, SQLite-powered expense splitter with a glassmorphism UI. Effortlessly track group expenses and calculate the most efficient way to settle debts.

## 🚀 Features
- **Efficient Settlements**: Uses a greedy algorithm to minimize the total number of transactions.
- **SQLite Backend**: Persistent storage for participants and expenses.
- **Modern UI**: Dark-themed, responsive design with glassmorphism effects.
- **Real-time Updates**: Dynamic balance calculations.

## 🧮 How the Calculation Works

SplitFlow ensures that the settling process is as simple as possible. It follows a two-step mathematical approach:

### 1. Net Balance Calculation
For every user $i$, we calculate their net balance ($B_i$):
$$B_i = \text{Total Paid by } i - \text{Total Owed by } i$$

- If $B_i > 0$, the user is a **Creditor** (they are owed money).
- If $B_i < 0$, the user is a **Debtor** (they owe money).
- If $B_i = 0$, the user is **Settled**.

### 2. Greedy Simplification Algorithm
To minimize transactions, SplitFlow employs a greedy strategy:
1.  Identify the person who owes the most (**Max Debtor**) and the person who is owed the most (**Max Creditor**).
2.  Calculate the settlement amount: $Amount = \min(|MaxDebtor|, MaxCreditor)$.
3.  Record a transaction from **Max Debtor** to **Max Creditor**.
4.  Update their balances.
5.  Repeat until all balances are within a cent of zero.

This ensures that a user doesn't have to pay multiple people if their debt can be cleared in fewer steps.

## 🛠️ Setup
1. Install Flask:
   ```bash
   pip install flask
   ```
2. Run the application:
   ```bash
   python app.py
   ```
3. Open `http://127.0.0.1:5000` in your browser.

## 📄 License
MIT
