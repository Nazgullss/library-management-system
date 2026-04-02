/**
 * books.js — Books page logic
 */

let allBooks = [];

// ── Render table ──
function renderBooks(books) {
  const tbody = document.getElementById("booksBody");
  if (books.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" class="loading-row">No books found.</td></tr>`;
    return;
  }
  tbody.innerHTML = books.map(b => `
    <tr>
      <td><span class="badge badge-muted">${b.book_id}</span></td>
      <td><strong>${b.title}</strong></td>
      <td>${b.author}</td>
      <td>${b.genre || "—"}</td>
      <td style="font-family:'DM Mono',monospace;font-size:12px">${b.isbn || "—"}</td>
      <td>${b.total_copies}</td>
      <td>
        <span class="badge ${b.avail_copies > 0 ? "badge-green" : "badge-red"}">
          ${b.avail_copies}
        </span>
      </td>
      <td style="display:flex;gap:6px">
        <button class="tbl-btn edit"   onclick="openEdit(${b.book_id},'${escape(b.title)}','${escape(b.author)}','${escape(b.genre||'')}')">Edit</button>
        <button class="tbl-btn danger" onclick="deleteBook(${b.book_id})">Delete</button>
      </td>
    </tr>
  `).join("");
}

// ── Load all books ──
async function loadBooks() {
  const tbody = document.getElementById("booksBody");
  tbody.innerHTML = `<tr><td colspan="8" class="loading-row">Loading…</td></tr>`;
  try {
    allBooks = await API.getBooks();
    renderBooks(allBooks);
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" class="loading-row" style="color:var(--red)">Error: ${e.message}</td></tr>`;
  }
}

// ── Search ──
document.getElementById("bookSearch").addEventListener("input", function () {
  const q = this.value.toLowerCase();
  renderBooks(allBooks.filter(b =>
    b.title.toLowerCase().includes(q) ||
    b.author.toLowerCase().includes(q) ||
    (b.genre || "").toLowerCase().includes(q) ||
    (b.isbn  || "").toLowerCase().includes(q)
  ));
});

// ── Toggle Add Form ──
document.getElementById("openAddBook").addEventListener("click", () => {
  const form = document.getElementById("addBookForm");
  form.style.display = form.style.display === "none" ? "block" : "none";
});
document.getElementById("cancelBook").addEventListener("click", () => {
  document.getElementById("addBookForm").style.display = "none";
  clearBookMsg();
});

// ── Submit new book ──
document.getElementById("submitBook").addEventListener("click", async () => {
  const title  = document.getElementById("b_title").value.trim();
  const author = document.getElementById("b_author").value.trim();
  const genre  = document.getElementById("b_genre").value.trim();
  const isbn   = document.getElementById("b_isbn").value.trim();
  const copies = parseInt(document.getElementById("b_copies").value) || 1;

  if (!title || !author) return showBookMsg("Title and Author are required.", "error");

  try {
    await API.addBook({ title, author, genre, isbn, total_copies: copies });
    showBookMsg("✓ Book added successfully!", "success");
    document.getElementById("b_title").value  = "";
    document.getElementById("b_author").value = "";
    document.getElementById("b_genre").value  = "";
    document.getElementById("b_isbn").value   = "";
    document.getElementById("b_copies").value = "1";
    loadBooks();
  } catch (e) {
    showBookMsg("✗ " + e.message, "error");
  }
});

// ── Delete ──
async function deleteBook(id) {
  if (!confirm(`Delete book #${id}? This cannot be undone.`)) return;
  try {
    await API.deleteBook(id);
    loadBooks();
  } catch (e) {
    alert("Error: " + e.message);
  }
}

// ── Edit Modal ──
function openEdit(id, title, author, genre) {
  document.getElementById("edit_id").value    = id;
  document.getElementById("edit_title").value = unescape(title);
  document.getElementById("edit_author").value= unescape(author);
  document.getElementById("edit_genre").value = unescape(genre);
  document.getElementById("editModal").style.display = "flex";
}

document.getElementById("closeEdit").addEventListener("click", () => {
  document.getElementById("editModal").style.display = "none";
});

document.getElementById("saveEdit").addEventListener("click", async () => {
  const id     = document.getElementById("edit_id").value;
  const title  = document.getElementById("edit_title").value.trim();
  const author = document.getElementById("edit_author").value.trim();
  const genre  = document.getElementById("edit_genre").value.trim();
  const msg    = document.getElementById("editMsg");

  try {
    await API.updateBook(id, { title, author, genre });
    msg.textContent = "✓ Updated!";
    msg.className = "form-msg success";
    setTimeout(() => {
      document.getElementById("editModal").style.display = "none";
      msg.textContent = "";
      loadBooks();
    }, 800);
  } catch (e) {
    msg.textContent = "✗ " + e.message;
    msg.className = "form-msg error";
  }
});

// Close modal on overlay click
document.getElementById("editModal").addEventListener("click", function(e) {
  if (e.target === this) this.style.display = "none";
});

// ── Helpers ──
function showBookMsg(text, type) {
  const msg = document.getElementById("bookMsg");
  msg.textContent = text;
  msg.className = `form-msg ${type}`;
}
function clearBookMsg() {
  const msg = document.getElementById("bookMsg");
  msg.textContent = "";
  msg.className = "form-msg";
}

// ── Init ──
document.addEventListener("DOMContentLoaded", () => {
  loadBooks();
  // Auto-open form if URL has #add
  if (window.location.hash === "#add") {
    document.getElementById("addBookForm").style.display = "block";
  }
});