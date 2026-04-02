import sys
import os 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.connection import get_connection

def add_book(title, author, genre, isbn, total_copies):
    conn = get_connection()
    if not conn:
        return 
    
    cursor = conn.cursor()
    query = """
        INSERT INTO books (title, author, genre, isbn, total_copies, avail_copies) 
        VALUES(%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (title, author, genre, isbn, total_copies, total_copies))
    conn.commit()
    print(f"Book {title} added successfully !")
    cursor.close()
    conn.close()


# ─────────────────────────────────────────
# 2. GET ALL BOOKS
# ─────────────────────────────────────────

def get_all_books():
    conn = get_connection()
    if not conn :
        return
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books ;")
    books = cursor.fetchall()

    if not books:
        print("No books found")
    else:
        print(f"\n {'ID': <5} {'Title':<30} {'Author':<25} {'Genre':<15} {'ISBN':<15} {'Total':<7} {'Avail':<7} {'Added On'}")
        print("-" *110)
        for book in books:
            print(f"{book[0]:<5} {book[1]:<30} {book[2]:<25} {str(book[3]):<15} {str(book[4]):<15} {book[5]:<7} {book[6]:<7} {book[7]}")
    
    cursor.close()
    conn.close()


# ─────────────────────────────────────────
# 3. GET BOOK BY ID
# ─────────────────────────────────────────

def get_book_by_id(book_id):
    conn = get_connection()
    if not conn :
        return 
    
    cursor = conn.cursor()
    cursor.execute ("SELECT * FROM books WHERE book_id = %s;" ,(book_id,))
    book = cursor.fetchone()
    
    if not book :
        print(f"No book found with ID {book_id}")
    else:
        print(f"\n📖 Book Details:")
        print(f"   ID       : {book[0]}")
        print(f"   Title    : {book[1]}")
        print(f"   Author   : {book[2]}")
        print(f"   Genre    : {book[3]}")
        print(f"   ISBN     : {book[4]}")
        print(f"   Total    : {book[5]}")
        print(f"   Available: {book[6]}")
        print(f"   Added On : {book[7]}")

    cursor.close()
    conn.close()

# ─────────────────────────────────────────
# 4. UPDATE BOOK
# ─────────────────────────────────────────

def update_book(book_id, title, author, genre):
    conn = get_connection()
    if not conn:
        return 
    
    cursor = conn.cursor()
    query = """
        UPDATE books 
        SET title = %s , author = %s , genre = %s 
        WHERE book_id = %s 
    """

    cursor.execute (query , (title, author, genre, book_id))
    conn.commit()

    if cursor.rowcount == 0 :
        print(f"No book found with ID {book_id}")
    else:
        print(f"Book ID {book_id} updated successfully!")

    cursor.close()
    conn.close()


# ─────────────────────────────────────────
# 5. DELETE BOOK
# ─────────────────────────────────────────

def delete_book(book_id):
    conn = get_connection()

    if not conn:
        return 
    
    cursor = conn.cursor()
    cursor.execute("DELETE FROM books WHERE book_id = %s;", (book_id,))
    conn.commit()

    if cursor.rowcount == 0 :
        print(f"No book found with ID {book_id}")
    else:
        print(f"Book ID {book_id} deleted successfully!")

    cursor.close()
    conn.close()


if __name__ == "__main__":
    # add_book("The Alchemist", "Paulo Coelho", "Fiction", "978-0062315007", 3)
    # add_book("Clean Code", "Robert Martin", "Technology", "978-0132350884", 2)
    # add_book("Game of Thrones", "Pranav Sharma", "History_fiction", "978-0062315005", 20)
    # get_all_books()
    get_book_by_id(4)


