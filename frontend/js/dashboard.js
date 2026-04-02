/**
 * dashboard.js — Dashboard page logic
 */

// ── Set today's date ──
document.getElementById("todayDate").textContent =
  new Date().toLocaleDateString("en-IN", { weekday:"long", year:"numeric", month:"long", day:"numeric" });

// ── Count-up animation ──
function countUp(el, target) {
  let current = 0;
  const step = Math.ceil(target / 30);
  el.classList.add("counting");
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current;
    if (current >= target) {
      clearInterval(timer);
      el.classList.remove("counting");
    }
  }, 30);
}

// ── Load dashboard stats ──
async function loadDashboard() {
  try {
    const data = await API.getDashboard();
    countUp(document.getElementById("totalBooks"),    data.total_books);
    countUp(document.getElementById("activeMembers"), data.active_members);
    countUp(document.getElementById("activeBorrows"), data.active_borrows);
    countUp(document.getElementById("overdueBooks"),  data.overdue_books);
  } catch (e) {
    console.warn("Dashboard stats failed:", e.message);
    ["totalBooks","activeMembers","activeBorrows","overdueBooks"].forEach(id => {
      document.getElementById(id).textContent = "—";
    });
  }
}

// ── Load recent borrow records ──
async function loadRecentBorrows() {
  const tbody = document.getElementById("recentBody");
  try {
    const rows = await API.getBorrows();
    const recent = rows.slice(0, 10); // show last 10

    if (recent.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" class="loading-row">No borrow records yet.</td></tr>`;
      return;
    }

    tbody.innerHTML = recent.map(r => {
      const isReturned = r.return_date !== null;
      const isOverdue  = !isReturned && new Date(r.due_date) < new Date();
      const statusBadge = isReturned
        ? `<span class="badge badge-green">Returned</span>`
        : isOverdue
        ? `<span class="badge badge-red">Overdue</span>`
        : `<span class="badge badge-gold">Active</span>`;

      return `<tr>
        <td><span class="badge badge-muted">#${r.record_id}</span></td>
        <td>${r.book_title}</td>
        <td>${r.member_name}</td>
        <td>${r.borrow_date}</td>
        <td>${r.due_date}</td>
        <td>${statusBadge}</td>
      </tr>`;
    }).join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="6" class="loading-row" style="color:var(--red)">Could not load data — is the API running?</td></tr>`;
  }
}

// ── Init ──
document.addEventListener("DOMContentLoaded", () => {
  loadDashboard();
  loadRecentBorrows();
});