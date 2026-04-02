/**
 * borrows.js — Borrows page logic
 */

// ── Load all borrow records ──
async function loadBorrows() {
  const tbody = document.getElementById("borrowsBody");
  tbody.innerHTML = `<tr><td colspan="8" class="loading-row">Loading…</td></tr>`;
  try {
    const rows = await API.getBorrows();
    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="8" class="loading-row">No borrow records yet.</td></tr>`;
      return;
    }
    tbody.innerHTML = rows.map(r => {
      const isReturned = r.return_date !== null;
      const isOverdue  = !isReturned && new Date(r.due_date) < new Date();
      const status = isReturned ? "badge-green" : isOverdue ? "badge-red" : "badge-gold";
      const label  = isReturned ? "Returned"  : isOverdue ? "Overdue"   : "Active";

      return `<tr>
        <td><span class="badge badge-muted">#${r.record_id}</span></td>
        <td>${r.book_title}</td>
        <td>${r.member_name}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px">${r.borrow_date}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px">${r.due_date}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px">
          ${r.return_date || '<span style="color:var(--text-muted)">—</span>'}
        </td>
        <td>
          ${parseFloat(r.fine_amount) > 0
            ? `<span class="badge badge-red">₹${r.fine_amount}</span>`
            : `<span style="color:var(--text-muted)">₹0</span>`}
        </td>
        <td><span class="badge ${status}">${label}</span></td>
      </tr>`;
    }).join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" class="loading-row" style="color:var(--red)">Error: ${e.message}</td></tr>`;
  }
}

// ── Issue (Borrow) Book ──
document.getElementById("submitBorrow").addEventListener("click", async () => {
  const book_id   = document.getElementById("borrow_book_id").value.trim();
  const member_id = document.getElementById("borrow_member_id").value.trim();
  const msg       = document.getElementById("borrowMsg");

  if (!book_id || !member_id) {
    msg.textContent = "Both Book ID and Member ID are required.";
    msg.className = "form-msg error";
    return;
  }

  try {
    await API.borrowBook({ book_id: parseInt(book_id), member_id: parseInt(member_id) });
    msg.textContent = "✓ Book issued successfully! (Due in 14 days)";
    msg.className = "form-msg success";
    document.getElementById("borrow_book_id").value   = "";
    document.getElementById("borrow_member_id").value = "";
    loadBorrows();
  } catch (e) {
    msg.textContent = "✗ " + e.message;
    msg.className = "form-msg error";
  }
});

// ── Return Book ──
document.getElementById("submitReturn").addEventListener("click", async () => {
  const record_id = document.getElementById("return_record_id").value.trim();
  const msg       = document.getElementById("returnMsg");

  if (!record_id) {
    msg.textContent = "Record ID is required.";
    msg.className = "form-msg error";
    return;
  }

  try {
    await API.returnBook(parseInt(record_id));
    msg.textContent = "✓ Book returned successfully!";
    msg.className = "form-msg success";
    document.getElementById("return_record_id").value = "";
    loadBorrows();
  } catch (e) {
    msg.textContent = "✗ " + e.message;
    msg.className = "form-msg error";
  }
});

// ── Init ──
document.addEventListener("DOMContentLoaded", loadBorrows);