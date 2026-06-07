// If opened via file protocol, redirect to the dev server
if (window.location.protocol === 'file:') {
  window.location.href = 'http://127.0.0.1:8000/';
}

document.addEventListener("DOMContentLoaded", function () {
  const tbody = document.querySelector("#data-table tbody");
  const rows = 20;
const columnDefs = [
  { key: "Open", label: "Open" },
  { key: "High", label: "High" },
  { key: "Low", label: "Low" },
  { key: "Close", label: "Close" },
  { key: "Adj Close", label: "Adj Close" },
  { key: "Volume", label: "Volume" }
];
// Use keys for data collection
const cols = columnDefs.map(c => c.key);

  // create 20 rows of inputs
  for (let i = 1; i <= rows; i++) {
    const tr = document.createElement("tr");
    // row number cell
    const th = document.createElement("th");
    th.textContent = i;
    tr.appendChild(th);
    // create 6 input cells
    cols.forEach(() => {
      const td = document.createElement("td");
      const input = document.createElement("input");
      input.type = "number";
      input.step = "any"; // allow decimals
      input.required = true;
      input.placeholder = "0";
      td.appendChild(input);
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  }

  const form = document.getElementById("predict-form");
  const loader = document.getElementById("loader");
  const resultCard = document.getElementById("result-card");
  const priceSpan = document.getElementById("price");

  form.addEventListener("submit", async function (e) {
    e.preventDefault();
    // gather data
    const data = [];
    let valid = true;
    const rowsEls = tbody.querySelectorAll("tr");
    rowsEls.forEach((tr) => {
      const inputs = tr.querySelectorAll("input");
      const rowVals = [];
      inputs.forEach((inp) => {
        const val = parseFloat(inp.value);
        if (isNaN(val)) {
          valid = false;
          inp.classList.add("error");
        } else {
          inp.classList.remove("error");
          rowVals.push(val);
        }
      });
      if (rowVals.length === 6) data.push(rowVals);
    });
    if (!valid || data.length !== 20) {
      alert("Please fill all fields with numeric values (20 rows required).");
      return;
    }
    // show loader
    loader.style.display = "block";
    try {
      const response = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ data: data })
      });
      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Prediction failed");
      }
      const result = await response.json();
      priceSpan.textContent = Number(result.predicted_close_price).toFixed(4);
      resultCard.style.display = "block";
    } catch (err) {
      alert(err.message);
    } finally {
      loader.style.display = "none";
    }
  });
// CSV modal handlers
const loadBtn = document.getElementById('load-csv');
const modal = document.getElementById('csv-modal');
const applyBtn = document.getElementById('apply-csv');
const closeBtn = document.getElementById('close-csv');

loadBtn.addEventListener('click', () => {
  console.log('Load CSV button clicked');
  alert('Load CSV clicked');
  modal.style.display = 'flex';
});

closeBtn.addEventListener('click', () => {
  console.log('Close CSV clicked');
  modal.style.display = 'none';
});

modal.addEventListener('click', (e) => {
  if (e.target === modal) {
    modal.style.display = 'none';
  }
});

applyBtn.addEventListener('click', () => {
  console.log('Apply CSV button clicked');
  const csvText = document.getElementById('csv-input').value.trim();
  if (!csvText) {
    alert('Paste CSV data first.');
    return;
  }
  const lines = csvText.split('\n');
  let rowIdx = 0;
  lines.forEach(line => {
    const parts = line.split(',');
    if (parts.length < 7) return;
    if (parts[0].toLowerCase() === 'date') return;
      // CSV order matches backend: Open, High, Low, Close, Adj Close, Volume
      const orderedValues = [parts[1], parts[2], parts[3], parts[4], parts[6], parts[5]];
    const tr = tbody.children[rowIdx];
    if (!tr) return;
    const inputs = tr.querySelectorAll('input');
    orderedValues.forEach((val, i) => {
      inputs[i].value = val;
    });
    rowIdx++;
  });
  modal.style.display = 'none';
});
});
