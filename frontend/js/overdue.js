/**
 * overdue.js — Overdue books page logic
 */

async function loadOverdue() {
  const tbody  = document.getElementById("overdueBody");
  const banner = document.getElementById("alertBanner");
  const alert  = document.getElementById("alertText");
  tbody.innerHTML = `<tr><td colspan="7" class="loading-row">Loading…</td></tr>`;

  try {
    const rows = await API.getOverdue();

    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" class="loading-row" style="color:var(--teal)">✓ No overdue books! Everything is on time.</td></tr>`;
      banner.style.display = "none";
      return;
    }

    // Show alert banner
    banner.style.display = "flex";
    alert.textContent = `${rows.length} book${rows.length > 1 ? "s are" : " is"} overdue. Fine accruing at ₹5/day.`;

    const today = new Date();

    tbody.innerHTML = rows.map(r => {
      const due      = new Date(r.due_date);
      const daysLate = Math.floor((today - due) / (1000 * 60 * 60 * 24));
      const estFine  = daysLate * 5;

      return `<tr>
        <td><span class="badge badge-muted">#${r.record_id}</span></td>
        <td><strong>${r.book_title}</strong></td>
        <td>${r.member_name}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px">${r.borrow_date}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px;color:var(--red)">${r.due_date}</td>
        <td class="days-overdue">${daysLate} day${daysLate !== 1 ? "s" : ""}</td>
        <td><span class="badge badge-red">₹${estFine}</span></td>
      </tr>`;
    }).join("");

  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="7" class="loading-row" style="color:var(--red)">Error: ${e.message}</td></tr>`;
  }
}

document.addEventListener("DOMContentLoaded", loadOverdue);
