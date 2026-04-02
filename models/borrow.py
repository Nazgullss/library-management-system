import sys 
import os 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.connection import get_connection
from utils.fine import calculate_fine
from datetime import date, timedelta 


# ─────────────────────────────────────────
# 1. BORROW A BOOK
# ─────────────────────────────────────────

def borrow_book(book_id, member_id):   # FIX: swapped order to (book_id, member_id) — matches how main.py calls it
    conn = get_connection()
    if not conn:
        return 
    
    cursor = conn.cursor()

    # Check book exists and has available copies 
    cursor.execute("SELECT title, avail_copies FROM books WHERE book_id = %s;", (book_id,))
    book = cursor.fetchone()

    if not book:
        print(f"No book found with ID {book_id}")
        cursor.close()
        conn.close()
        return 
    
    if book[1] <= 0:
        print(f"Sorry! Book {book_id} is not available.")
        cursor.close()
        conn.close()
        return 
    
    # Check member exists and is active
    cursor.execute("SELECT name, is_active FROM members WHERE member_id = %s;", (member_id,))
    member = cursor.fetchone()

    if not member:
        print(f"No member found with id {member_id}")
        cursor.close()
        conn.close()
        return 
    
    if not member[1]:
        print(f"Member with id {member_id} is deactivated. Cannot borrow.")
        cursor.close()
        conn.close()
        return 
    
    # Check if member already has this book and hasn't returned it
    cursor.execute("""
        SELECT record_id FROM borrow_records 
        WHERE member_id = %s AND book_id = %s AND return_date IS NULL;
    """, (member_id, book_id))
    existing = cursor.fetchone()

    if existing:
        print(f"Member {member[0]} already has borrowed the book '{book[0]}'!")
        cursor.close()
        conn.close()
        return 
    
    # All checks passed — borrow the book
    borrow_date = date.today()
    due_date = borrow_date + timedelta(days=14)

    cursor.execute("""
        INSERT INTO borrow_records (book_id, member_id, borrow_date, due_date)
        VALUES (%s, %s, %s, %s);
    """, (book_id, member_id, borrow_date, due_date))

    cursor.execute("""
        UPDATE books SET avail_copies = avail_copies - 1 
        WHERE book_id = %s;
    """, (book_id,))

    conn.commit()
    print(f"Book '{book[0]}' is borrowed by '{member[0]}' successfully!")
    print(f"  Borrow date : {borrow_date}")
    print(f"  Due date    : {due_date}")

    cursor.close()
    conn.close()


# ─────────────────────────────────────────
# 2. RETURN A BOOK
# ─────────────────────────────────────────
def return_book(record_id):
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()

    cursor.execute("""
        SELECT br.book_id, br.member_id, br.due_date, br.return_date, b.title, m.name 
        FROM borrow_records br 
        JOIN books b   ON br.book_id   = b.book_id  
        JOIN members m ON br.member_id = m.member_id 
        WHERE br.record_id = %s;
    """, (record_id,))
    record = cursor.fetchone()
    
    if not record:
        print(f"No borrow record found with record id {record_id}")
        cursor.close()
        conn.close()
        return 
    
    if record[3] is not None:
        print(f"The book has already been returned!")
        cursor.close()
        conn.close()
        return 
    
    book_id     = record[0]
    due_date    = record[2]
    title       = record[4]
    name        = record[5]
    return_date = date.today()

    fine = calculate_fine(due_date, return_date)

    cursor.execute("""
        UPDATE borrow_records 
        SET return_date = %s, fine_amount = %s
        WHERE record_id = %s; 
    """, (return_date, fine, record_id))

    cursor.execute("""
        UPDATE books 
        SET avail_copies = avail_copies + 1 
        WHERE book_id = %s;
    """, (book_id,))

    conn.commit()

    print(f"'{title}' returned by member '{name}' successfully!")
    print(f"  Return Date : {return_date}")
    print(f"  Due date    : {due_date}")
    print(f"  Fine amount : ₹{fine}")

    cursor.close()
    conn.close()


# ─────────────────────────────────────────
# 3. GET MEMBER BORROW HISTORY
# ─────────────────────────────────────────

def get_member_history(member_id):     # FIX: was get_memeber_history (typo) — caused ImportError in main.py
    conn = get_connection()
    if not conn:
        return []
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT br.record_id, b.title, br.borrow_date, br.due_date, br.return_date, br.fine_amount 
        FROM borrow_records br 
        JOIN books b ON br.book_id = b.book_id 
        WHERE br.member_id = %s
        ORDER BY br.borrow_date DESC;
    """, (member_id,))
    records = cursor.fetchall()

    if not records:
        print(f"No history found for member ID {member_id}")
    else:
        print(f"Borrow history for member ID {member_id}")
        print(f"{'RecID':<7} {'Title':<30} {'Borrowed':<12} {'Due':<12} {'Returned':<12} {'Fine'}")
        print("-" * 85)
        for r in records:
            returned = str(r[4]) if r[4] else "Not returned" 
            print(f"{r[0]:<7} {r[1]:<30} {str(r[2]):<12} {str(r[3]):<12} {returned:<12} ₹{r[5]}")
    
    cursor.close()
    conn.close()
    return records


# ─────────────────────────────────────────
# 4. GET ALL OVERDUE BOOKS
# ─────────────────────────────────────────

def get_overdue_books():
    conn = get_connection()
    if not conn:
        return []
    
    cursor = conn.cursor()
    today = date.today()

    cursor.execute("""
        SELECT br.record_id, b.title, m.name, br.due_date, DATEDIFF(%s, br.due_date) AS days_late 
        FROM borrow_records br 
        JOIN books b   ON br.book_id   = b.book_id
        JOIN members m ON br.member_id = m.member_id 
        WHERE br.return_date IS NULL AND br.due_date < %s 
        ORDER BY days_late DESC;
    """, (today, today))
    overdue = cursor.fetchall()

    if not overdue:
        print("No overdue books!")
    else:
        print("Overdue books:")
        print(f"{'RecID':<7} {'Title':<30} {'Member':<25} {'Due Date':<12} {'Days Late'}")
        print("-" * 85)
        for r in overdue:
            print(f"{r[0]:<7} {r[1]:<30} {r[2]:<25} {str(r[3]):<12} {r[4]} days")

    cursor.close()
    conn.close()
    return overdue


# This is for testing purpose 
if __name__ == "__main__":
    borrow_book(1, 1)          # Book 1 borrowed by member 1
    borrow_book(2, 1)          # Book 2 borrowed by member 1
    borrow_book(1, 1)          # Should say already borrowed

    get_member_history(1)

    return_book(1)

    get_member_history(1)

    get_overdue_books()
