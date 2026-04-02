"""
main.py — Library Book Management System
CLI entry point. Ties all models together in an interactive menu.

Run: python main.py
"""

import sys, os 
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.book   import add_book, get_all_books, get_book_by_id, update_book, delete_book
from models.member import register_member, get_all_members, get_member_by_id, deactivate_member
from models.borrow import borrow_book, return_book, get_member_history, get_overdue_books
# FIX: was get_memeber_history (typo) — caused ImportError on startup


# ─────────────────────────────────────────────────────
#  Display helpers
# ─────────────────────────────────────────────────────

def print_books(books):
    if not books:
        print("  No books found.")
        return
    print(f"\n  {'ID':<5} {'Title':<35} {'Author':<25} {'Genre':<15} {'Avail':>5}")
    print("  " + "─" * 87)
    for b in books:
        print(f"  {b[0]:<5} {str(b[1]):<35} {str(b[2]):<25} {str(b[3] or '—'):<15} {b[6]:>5}")

def print_members(members):
    if not members:
        print("  No members found.")
        return
    print(f"\n  {'ID':<5} {'Name':<25} {'Email':<30} {'Phone':<15} {'Active':>6}")
    print("  " + "─" * 83)
    for m in members:
        active = "Yes" if m[5] else "No"
        print(f"  {m[0]:<5} {str(m[1]):<25} {str(m[2]):<30} {str(m[3] or '—'):<15} {active:>6}")
 
def print_borrow_history(records):
    if not records:
        print("  No borrow records found.")
        return
    print(f"\n  {'#':<5} {'Title':<30} {'Borrowed':<12} {'Due':<12} {'Returned':<12} {'Fine':>8}")
    print("  " + "─" * 81)
    for r in records:
        returned = str(r[4]) if r[4] else "—"
        print(f"  {r[0]:<5} {str(r[1]):<30} {str(r[2]):<12} {str(r[3]):<12} {returned:<12} Rs.{r[5]:>5}")
 
def divider():
    print("\n" + "═" * 52)


# ─────────────────────────────────────────────────────
#  Books sub-menu
# ─────────────────────────────────────────────────────
 
def books_menu():
    while True:
        divider()
        print("  📚  BOOKS")
        print("  1. View all books")
        print("  2. Search book by ID")
        print("  3. Add new book")
        print("  4. Update book")
        print("  5. Delete book")
        print("  0. ← Back")
        choice = input("\n  Choice: ").strip()
 
        if choice == "1":
            books = get_all_books()
            print_books(books)
 
        elif choice == "2":
            bid = input("  Book ID: ").strip()
            if bid.isdigit():
                b = get_book_by_id(int(bid))
                print_books([b]) if b else print("  Book not found.")
 
        elif choice == "3":
            title  = input("  Title         : ").strip()
            author = input("  Author        : ").strip()
            genre  = input("  Genre         : ").strip()
            isbn   = input("  ISBN          : ").strip()
            copies = input("  Copies [1]    : ").strip()
            copies = int(copies) if copies.isdigit() else 1
            if title and author:
                add_book(title, author, genre, isbn, copies)
            else:
                print("  Title and Author are required.")
 
        elif choice == "4":
            bid = input("  Book ID to update: ").strip()
            if bid.isdigit():
                print("  (Press Enter to skip a field)")
                title  = input("  New Title  : ").strip() or None
                author = input("  New Author : ").strip() or None
                genre  = input("  New Genre  : ").strip() or None
                update_book(int(bid), title, author, genre)
 
        elif choice == "5":
            bid = input("  Book ID to delete: ").strip()
            if bid.isdigit():
                confirm = input(f"  Delete book #{bid}? (y/n): ").strip().lower()
                if confirm == "y":
                    delete_book(int(bid))
 
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")

# ─────────────────────────────────────────────────────
#  Members sub-menu
# ─────────────────────────────────────────────────────
 
def members_menu():
    while True:
        divider()
        print("  👤  MEMBERS")
        print("  1. View all members")
        print("  2. Search member by ID")
        print("  3. Register new member")
        print("  4. Deactivate member")
        print("  0. ← Back")
        choice = input("\n  Choice: ").strip()
 
        if choice == "1":
            members = get_all_members()
            print_members(members)
 
        elif choice == "2":
            mid = input("  Member ID: ").strip()
            if mid.isdigit():
                m = get_member_by_id(int(mid))
                print_members([m]) if m else print("  Member not found.")
 
        elif choice == "3":
            name  = input("  Full Name : ").strip()
            email = input("  Email     : ").strip()
            phone = input("  Phone     : ").strip()
            if name and email:
                register_member(name, email, phone)
            else:
                print("  Name and Email are required.")
 
        elif choice == "4":
            mid = input("  Member ID to deactivate: ").strip()
            if mid.isdigit():
                confirm = input(f"  Deactivate member #{mid}? (y/n): ").strip().lower()
                if confirm == "y":
                    deactivate_member(int(mid))
 
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")
 
 
# ─────────────────────────────────────────────────────
#  Borrows sub-menu
# ─────────────────────────────────────────────────────
 
def borrows_menu():
    while True:
        divider()
        print("  🔄  BORROWS")
        print("  1. Issue a book to a member")
        print("  2. Return a book")
        print("  3. View member borrow history")
        print("  4. View all overdue books")
        print("  0. ← Back")
        choice = input("\n  Choice: ").strip()
 
        if choice == "1":
            bid = input("  Book ID   : ").strip()
            mid = input("  Member ID : ").strip()
            if bid.isdigit() and mid.isdigit():
                try:
                    borrow_book(int(bid), int(mid))   # FIX: (book_id, member_id) — matches function signature
                except Exception as e:
                    print(f"  ✗ {e}")
            else:
                print("  Please enter valid numeric IDs.")
 
        elif choice == "2":
            rid = input("  Borrow Record ID: ").strip()
            if rid.isdigit():
                try:
                    return_book(int(rid))
                except Exception as e:
                    print(f"  ✗ {e}")
            else:
                print("  Please enter a valid numeric ID.")
 
        elif choice == "3":
            mid = input("  Member ID: ").strip()
            if mid.isdigit():
                records = get_member_history(int(mid))
                print_borrow_history(records)
 
        elif choice == "4":
            overdue = get_overdue_books()
            if not overdue:
                print("\n  ✓ No overdue books — everything is on time!")
            else:
                print(f"\n  ⚠  {len(overdue)} overdue book(s):\n")
                print(f"  {'#':<5} {'Title':<30} {'Member':<20} {'Due Date'}")
                print("  " + "─" * 68)
                for r in overdue:
                    print(f"  {r[0]:<5} {str(r[1]):<30} {str(r[2]):<20} {r[3]}")
 
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")


# ─────────────────────────────────────────────────────
#  Main menu
# ─────────────────────────────────────────────────────
 
def main():
    print("""
╔═════════════════════════════════════════════════════╗
║         Library Book Management System             ║
║           Pure Python + MySQL  —  CLI              ║
╚═════════════════════════════════════════════════════╝
    """)
 
    while True:
        divider()
        print("  MAIN MENU")
        print("  1. 📚  Books")
        print("  2. 👤  Members")
        print("  3. 🔄  Borrows")
        print("  0.     Exit")
        choice = input("\n  Choice: ").strip()
 
        if   choice == "1": books_menu()
        elif choice == "2": members_menu()
        elif choice == "3": borrows_menu()
        elif choice == "0":
            print("\n  Goodbye! 👋\n")
            sys.exit(0)
        else:
            print("  Invalid choice. Enter 0, 1, 2, or 3.")
 
 
if __name__ == "__main__":
    main()
