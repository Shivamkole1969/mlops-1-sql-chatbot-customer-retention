async function predictChurn() {
    const age = document.getElementById('age').value;
    const tenure = document.getElementById('tenure').value;
    const balance = document.getElementById('balance').value;
    const calls = document.getElementById('calls').value;
    const resultBox = document.getElementById('churnResult');

    resultBox.classList.remove('hidden', 'high-risk', 'low-risk');
    resultBox.textContent = 'Predicting...';

    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                age: parseInt(age),
                tenure_months: parseInt(tenure),
                balance: parseFloat(balance),
                support_calls: parseInt(calls)
            })
        });

        if (!response.ok) throw new Error('Model configuration error');

        const data = await response.json();
        const perc = (data.churn_probability * 100).toFixed(1);

        if (data.is_high_risk) {
            resultBox.classList.add('high-risk');
            resultBox.innerHTML = `⚠️ High Churn Risk (${perc}%)`;
        } else {
            resultBox.classList.add('low-risk');
            resultBox.innerHTML = `✅ Low Churn Risk (${perc}%)`;
        }
    } catch (err) {
        resultBox.classList.add('high-risk');
        resultBox.innerHTML = 'Error: Run data_setup.py first.';
    }
}

async function runQuery() {
    const q = document.getElementById('queryInput').value.trim();
    if (!q) return;

    const resultBox = document.getElementById('queryResultBox');
    const sqlCode = document.getElementById('sqlCodeContainer');
    const agentExp = document.getElementById('agentExplanation');
    const tableHead = document.getElementById('tableHead');
    const tableBody = document.getElementById('tableBody');

    resultBox.classList.remove('hidden');
    sqlCode.textContent = "Writing SQL...";
    agentExp.textContent = "Analyzing database schema...";
    tableHead.innerHTML = '';
    tableBody.innerHTML = '';

    try {
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: q })
        });

        const data = await response.json();

        if (data.error) {
            sqlCode.textContent = "Error: " + data.error;
            return;
        }

        sqlCode.textContent = data.generated_sql;
        agentExp.textContent = data.explanation;

        // Populate Table
        if (data.data && data.data.length > 0) {
            // Setup headers
            const keys = Object.keys(data.data[0]);
            keys.forEach(k => {
                const th = document.createElement('th');
                th.textContent = k;
                tableHead.appendChild(th);
            });

            // Setup rows
            data.data.forEach(row => {
                const tr = document.createElement('tr');
                keys.forEach(k => {
                    const td = document.createElement('td');
                    td.textContent = row[k];
                    tr.appendChild(td);
                });
                tableBody.appendChild(tr);
            });
        } else {
            const tr = document.createElement('tr');
            const td = document.createElement('td');
            td.textContent = "No data returned";
            td.colSpan = 100;
            tr.appendChild(td);
            tableBody.appendChild(tr);
        }

    } catch (err) {
        sqlCode.textContent = 'Server Error: Ensure backend is running.';
    }
}
