/**
 * members.js — Members page logic
 */

let allMembers = [];

// ── Render table ──
function renderMembers(members) {
  const tbody = document.getElementById("membersBody");
  if (members.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="loading-row">No members found.</td></tr>`;
    return;
  }
  tbody.innerHTML = members.map(m => `
    <tr>
      <td><span class="badge badge-muted">${m.member_id}</span></td>
      <td><strong>${m.name}</strong></td>
      <td style="font-size:12.5px">${m.email}</td>
      <td>${m.phone || "—"}</td>
      <td style="font-family:'DM Mono',monospace;font-size:12px">${m.membership_date}</td>
      <td>
        <span class="badge ${m.is_active ? "badge-green" : "badge-red"}">
          ${m.is_active ? "Active" : "Inactive"}
        </span>
      </td>
      <td style="display:flex;gap:6px">
        <button class="tbl-btn view"   onclick="viewHistory(${m.member_id}, '${escape(m.name)}')">History</button>
        ${m.is_active
          ? `<button class="tbl-btn danger" onclick="deactivate(${m.member_id})">Deactivate</button>`
          : `<span style="color:var(--text-dim);font-size:11px">—</span>`}
      </td>
    </tr>
  `).join("");
}

// ── Load all members ──
async function loadMembers() {
  const tbody = document.getElementById("membersBody");
  tbody.innerHTML = `<tr><td colspan="7" class="loading-row">Loading…</td></tr>`;
  try {
    allMembers = await API.getMembers();
    renderMembers(allMembers);
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="7" class="loading-row" style="color:var(--red)">Error: ${e.message}</td></tr>`;
  }
}

// ── Search ──
document.getElementById("memberSearch").addEventListener("input", function () {
  const q = this.value.toLowerCase();
  renderMembers(allMembers.filter(m =>
    m.name.toLowerCase().includes(q) ||
    m.email.toLowerCase().includes(q) ||
    (m.phone || "").includes(q)
  ));
});

// ── Toggle Add Form ──
document.getElementById("openAddMember").addEventListener("click", () => {
  const form = document.getElementById("addMemberForm");
  form.style.display = form.style.display === "none" ? "block" : "none";
});
document.getElementById("cancelMember").addEventListener("click", () => {
  document.getElementById("addMemberForm").style.display = "none";
});

// ── Submit new member ──
document.getElementById("submitMember").addEventListener("click", async () => {
  const name  = document.getElementById("m_name").value.trim();
  const email = document.getElementById("m_email").value.trim();
  const phone = document.getElementById("m_phone").value.trim();
  const msg   = document.getElementById("memberMsg");

  if (!name || !email) {
    msg.textContent = "Name and Email are required.";
    msg.className = "form-msg error";
    return;
  }

  try {
    await API.addMember({ name, email, phone });
    msg.textContent = "✓ Member registered!";
    msg.className = "form-msg success";
    document.getElementById("m_name").value  = "";
    document.getElementById("m_email").value = "";
    document.getElementById("m_phone").value = "";
    loadMembers();
  } catch (e) {
    msg.textContent = "✗ " + e.message;
    msg.className = "form-msg error";
  }
});

// ── Deactivate ──
async function deactivate(id) {
  if (!confirm(`Deactivate member #${id}?`)) return;
  try {
    await API.deactivateMember(id);
    loadMembers();
  } catch (e) {
    alert("Error: " + e.message);
  }
}

// ── View Borrow History ──
async function viewHistory(memberId, name) {
  document.getElementById("historyMemberName").textContent = unescape(name);
  document.getElementById("historyModal").style.display = "flex";
  const tbody = document.getElementById("historyBody");
  tbody.innerHTML = `<tr><td colspan="6" class="loading-row">Loading…</td></tr>`;

  try {
    const rows = await API.getMemberHistory(memberId);
    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" class="loading-row">No borrow history.</td></tr>`;
      return;
    }
    tbody.innerHTML = rows.map(r => `
      <tr>
        <td><span class="badge badge-muted">#${r.record_id}</span></td>
        <td>${r.title}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px">${r.borrow_date}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px">${r.due_date}</td>
        <td style="font-family:'DM Mono',monospace;font-size:12px">
          ${r.return_date || '<span style="color:var(--text-muted)">Not yet</span>'}
        </td>
        <td>
          ${parseFloat(r.fine_amount) > 0
            ? `<span class="badge badge-red">₹${r.fine_amount}</span>`
            : `<span class="badge badge-green">₹0</span>`}
        </td>
      </tr>
    `).join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="6" class="loading-row" style="color:var(--red)">Error: ${e.message}</td></tr>`;
  }
}

document.getElementById("closeHistory").addEventListener("click", () => {
  document.getElementById("historyModal").style.display = "none";
});

document.getElementById("historyModal").addEventListener("click", function (e) {
  if (e.target === this) this.style.display = "none";
});

// ── Init ──
document.addEventListener("DOMContentLoaded", () => {
  loadMembers();
  if (window.location.hash === "#add") {
    document.getElementById("addMemberForm").style.display = "block";
  }
});