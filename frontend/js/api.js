/**
 * api.js — Central API communication layer
 * All fetch calls to the Python REST API go through here.
 */
 
const API_BASE = "http://localhost:8000/api";
 
// ── Generic request helper ──
async function request(method, endpoint, body = null) {
  const options = {
    method,
    headers: { "Content-Type": "application/json" },
  };
  if (body) options.body = JSON.stringify(body);
 
  const res = await fetch(API_BASE + endpoint, options);
  const data = await res.json();
 
  if (!res.ok) {
    throw new Error(data.error || `HTTP ${res.status}`);
  }
  return data;
}
 
// ── API methods ──
const API = {
  // Dashboard
  getDashboard:      () => request("GET",  "/dashboard"),
 
  // Books
  getBooks:          () => request("GET",  "/books"),
  getBook:        (id) => request("GET",  `/books/${id}`),
  addBook:       (data) => request("POST", "/books", data),
  updateBook: (id,data) => request("PUT",  `/books/${id}`, data),
  deleteBook:     (id) => request("DELETE",`/books/${id}`),
 
  // Members
  getMembers:        () => request("GET",  "/members"),
  getMember:      (id) => request("GET",  `/members/${id}`),
  addMember:     (data) => request("POST", "/members", data),
  deactivateMember:(id) => request("PUT",  `/members/${id}/deactivate`),
  getMemberHistory:(id) => request("GET",  `/members/${id}/history`),
 
  // Borrows
  getBorrows:        () => request("GET",  "/borrows"),
  borrowBook:    (data) => request("POST", "/borrows", data),
  returnBook:     (id) => request("POST", `/borrows/${id}/return`),
 
  // Overdue
  getOverdue:        () => request("GET",  "/borrows/overdue"),
};
 
// ── API Health Check (updates sidebar status dot) ──
async function checkApiStatus() {
  const el = document.getElementById("apiStatus");
  if (!el) return;
  try {
    await fetch(API_BASE + "/dashboard");
    el.textContent = "● API online";
    el.className = "api-status online";
  } catch {
    el.textContent = "● API offline";
    el.className = "api-status offline";
  }
}
 
// Run on page load
document.addEventListener("DOMContentLoaded", checkApiStatus);