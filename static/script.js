document.addEventListener('DOMContentLoaded', () => {
    const userForm = document.getElementById('user-form');
    const expenseForm = document.getElementById('expense-form');
    const userList = document.getElementById('user-list');
    const payerSelect = document.getElementById('exp-payer');
    const splitUsers = document.getElementById('split-users');
    const settlementList = document.getElementById('settlement-list');
    const balanceGrid = document.getElementById('balance-grid');
    const totalExpensesEl = document.getElementById('total-expenses');

    let allUsers = [];

    async function loadData() {
        const usersRes = await fetch('/api/users');
        allUsers = await usersRes.json();
        
        const expensesRes = await fetch('/api/expenses');
        const expenses = await expensesRes.json();

        const settleRes = await fetch('/api/settle');
        const settleData = await settleRes.json();

        updateUI(allUsers, expenses, settleData);
    }

    function updateUI(users, expenses, settleData) {
        // Update User List and Selects
        userList.innerHTML = '';
        payerSelect.innerHTML = '<option value="">Select User</option>';
        splitUsers.innerHTML = '';

        users.forEach(user => {
            // Sidebar List
            const div = document.createElement('div');
            div.className = 'item';
            div.innerHTML = `<span>${user.name}</span>`;
            userList.appendChild(div);

            // Payer Select
            const opt = document.createElement('option');
            opt.value = user.id;
            opt.textContent = user.name;
            payerSelect.appendChild(opt);

            // Split Selection
            const label = document.createElement('label');
            label.className = 'checkbox-item';
            label.innerHTML = `<input type="checkbox" name="split" value="${user.id}" checked> ${user.name}`;
            splitUsers.appendChild(label);
        });

        // Update Total
        const total = expenses.reduce((sum, e) => sum + e.amount, 0);
        totalExpensesEl.textContent = `$${total.toFixed(2)}`;

        // Update Settlements
        settlementList.innerHTML = '';
        if (settleData.settlements.length === 0) {
            settlementList.innerHTML = '<li class="item">All settled up!</li>';
        }
        settleData.settlements.forEach(s => {
            const li = document.createElement('li');
            li.className = 'item';
            li.innerHTML = `
                <span><strong>${s.from}</strong> owes <strong>${s.to}</strong></span>
                <span class="badge badge-negative">$${s.amount.toFixed(2)}</span>
            `;
            settlementList.appendChild(li);
        });

        // Update Balances
        balanceGrid.innerHTML = '';
        settleData.balances.forEach(b => {
            const div = document.createElement('div');
            div.className = 'item';
            const statusClass = b.balance >= 0 ? 'badge-positive' : 'badge-negative';
            const sign = b.balance > 0 ? '+' : '';
            div.innerHTML = `
                <span>${b.user}</span>
                <span class="badge ${statusClass}">${sign}$${b.balance.toFixed(2)}</span>
            `;
            balanceGrid.appendChild(div);
        });
    }

    userForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const name = document.getElementById('user-name').value;
        const res = await fetch('/api/users', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name })
        });
        if (res.ok) {
            document.getElementById('user-name').value = '';
            loadData();
        } else {
            alert('Error adding user. Maybe they already exist?');
        }
    });

    expenseForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const description = document.getElementById('exp-desc').value;
        const amount = document.getElementById('exp-amount').value;
        const payer_id = document.getElementById('exp-payer').value;
        const split_with = Array.from(document.querySelectorAll('input[name="split"]:checked')).map(cb => parseInt(cb.value));

        if (split_with.length === 0) {
            alert('Select at least one person to split with!');
            return;
        }

        const res = await fetch('/api/expenses', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ description, amount, payer_id, split_with })
        });

        if (res.ok) {
            expenseForm.reset();
            loadData();
        }
    });

    loadData();
});
