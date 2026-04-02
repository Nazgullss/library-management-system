"""
api/server.py
Pure Python HTTP REST API Server — no frameworks.
Uses only http.server from Python stdlib.

Run: python api/server.py
API runs at: http://localhost:8000
"""


import sys , os , json 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from http.server import HTTPServer , BaseHTTPRequestHandler
from urllib.parse import urlparse 
from datetime import date, timedelta

from db.connection import get_connection 
from utils.fine import calculate_fine


# ─────────────────────────────────────────────────────
#  Helper: send JSON response
# ─────────────────────────────────────────────────────

def json_response(handler, status , data):
    body = json.dumps(data , default= str).encode("utf-8")
    handler.send_response(status)   
    handler.send_header("Content-Type" , "application/json")
    handler.send_header("Content-Length" , str(len(body)))
    
    # CORS headers — allows the HTML page to call this API 
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Methods" , "GET, POST, PUT, DELETE, OPTIONS") 
    handler.send_header("Access-Control-Allow-Headers" , "Content-Type")
    handler.end_headers()          # FIX: was end_header() — caused every response to crash
    handler.wfile.write(body)


# ─────────────────────────────────────────────────────
#  Helper: read JSON request body
# ─────────────────────────────────────────────────────

def read_body(handler):            # FIX: renamed from read_handler → read_body (do_POST called read_body)
    length = int(handler.headers.get("Content-Length" , 0))
    raw = handler.rfile.read(length)
    return json.loads(raw) if raw else {}




# ─────────────────────────────────────────────────────
#  Main Request Handler
# ─────────────────────────────────────────────────────

class LibraryHandler(BaseHTTPRequestHandler):

    # Suppress default request log — print our own 
    def log_message(self, format, *args):
        log = {
            "time" : self.log_date_time_string(),
            "ip" : self.client_address[0] ,
            "method" : self.command ,
            "path" : self.path ,
            "status" : args[0] 
        }
        print(log)

    # CORS preflight (Browser sends this before POST/PUT/DELETE)
    def do_OPTIONS(self):          # FIX: was do_options (lowercase) — Python never called it
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin" , "*")
        self.send_header("Access-Control-Allow-Methods" , "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers" , "Content-Type")
        self.end_headers()


    # ────────────────────────────────
    #  GET
    # ────────────────────────────────

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.strip("/")
        parts = [p for p in path.split("/") if p]

        try:

            # GET /api/dashboard
            if parts == ["api" , "dashboard"]:
                conn = get_connection()
                cur = conn.cursor() 

                cur.execute("SELECT COUNT(*) FROM books")
                total_books = cur.fetchone()[0] 

                cur.execute("SELECT COUNT(*) FROM members WHERE is_active = TRUE")
                active_members = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM borrow_records WHERE return_date IS NULL")
                active_borrows = cur.fetchone()[0]

                cur.execute("""
                    SELECT COUNT(*) FROM borrow_records 
                    WHERE return_date IS NULL AND due_date < CURRENT_DATE
                """)
                overdue = cur.fetchone()[0]
                
                cur.execute("SELECT COALESCE(SUM(fine_amount), 0) FROM borrow_records")
                total_fines = cur.fetchone()[0]

                cur.close(); conn.close()
                json_response(self, 200, {
                    "total_books" : total_books ,
                    "active_members" : active_members ,
                    "active_borrows" : active_borrows ,
                    "overdue_books" : overdue ,
                    "total_fines_collected" : float(total_fines)
                })
            
            # GET /api/books
            elif parts == ["api" , "books"]:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT * FROM books ORDER BY book_id")
                rows = cur.fetchall()
                cur.close(); conn.close()
                keys = ["book_id", "title", "author", "genre", "isbn", "total_copies", "avail_copies", "added_on"]
                json_response(self, 200, [dict(zip(keys, r)) for r in rows])

            # GET /api/books/<id>
            elif len(parts) == 3 and parts[:2] == ["api", "books"]:
                book_id = int(parts[2])
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT * FROM books WHERE book_id = %s", (book_id,))
                row = cur.fetchone()
                cur.close(); conn.close()
                if row:
                    keys = ["book_id", "title", "author", "genre", "isbn", "total_copies", "avail_copies", "added_on"]
                    json_response(self, 200, dict(zip(keys, row)))
                else:
                    json_response(self, 404, {"error": f"Book {book_id} not found"})
            
            # GET /api/members
            elif parts == ["api", "members"]:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT * FROM members ORDER BY member_id")
                rows = cur.fetchall()
                cur.close(); conn.close()
                keys = ["member_id", "name", "email", "phone", "membership_date", "is_active"]
                data = [dict(zip(keys, r)) for r in rows]
                for d in data:
                    d["is_active"] = bool(d["is_active"])
                json_response(self, 200, data)

            # GET /api/members/<id>
            elif len(parts) == 3 and parts[:2] == ["api", "members"]:
                member_id = int(parts[2])
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT * FROM members WHERE member_id = %s", (member_id,))
                row = cur.fetchone()
                cur.close(); conn.close()
                if row:
                    keys = ["member_id", "name", "email", "phone", "membership_date", "is_active"]
                    d = dict(zip(keys, row))
                    d["is_active"] = bool(d["is_active"])
                    json_response(self, 200, d)
                else:
                    json_response(self, 404, {"error": f"Member {member_id} not found"})

            # GET /api/members/<id>/history
            elif (len(parts) == 4 and parts[:2] == ["api", "members"] and parts[3] == "history"):
                member_id = int(parts[2])
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("""
                    SELECT br.record_id, b.title, br.borrow_date,
                           br.due_date, br.return_date, br.fine_amount
                    FROM borrow_records br
                    JOIN books b ON br.book_id = b.book_id
                    WHERE br.member_id = %s
                    ORDER BY br.borrow_date DESC
                """, (member_id,))
                rows = cur.fetchall()
                cur.close(); conn.close()
                keys = ["record_id", "title", "borrow_date", "due_date", "return_date", "fine_amount"]
                json_response(self, 200, [dict(zip(keys, r)) for r in rows])

            # GET /api/borrows/overdue  ← must come BEFORE /api/borrows
            elif parts == ["api", "borrows", "overdue"]:
                conn = get_connection()
                cur  = conn.cursor()
                cur.execute("""
                    SELECT br.record_id, b.title, m.name,
                           br.borrow_date, br.due_date
                    FROM borrow_records br
                    JOIN books   b ON br.book_id   = b.book_id
                    JOIN members m ON br.member_id = m.member_id
                    WHERE br.return_date IS NULL
                      AND br.due_date < CURRENT_DATE
                    ORDER BY br.due_date ASC
                """)
                rows = cur.fetchall()
                cur.close(); conn.close()
                keys = ["record_id", "book_title", "member_name", "borrow_date", "due_date"]
                json_response(self, 200, [dict(zip(keys, r)) for r in rows])

            # GET /api/borrows
            elif parts == ["api", "borrows"]:
                conn = get_connection()
                cur  = conn.cursor()
                cur.execute("""
                    SELECT br.record_id, b.title, m.name,
                           br.borrow_date, br.due_date,
                           br.return_date, br.fine_amount
                    FROM borrow_records br
                    JOIN books   b ON br.book_id   = b.book_id
                    JOIN members m ON br.member_id = m.member_id
                    ORDER BY br.record_id DESC
                """)
                rows = cur.fetchall()
                cur.close(); conn.close()
                keys = ["record_id", "book_title", "member_name",
                        "borrow_date", "due_date", "return_date", "fine_amount"]
                json_response(self, 200, [dict(zip(keys, r)) for r in rows])
 
            else:
                json_response(self, 404, {"error": "Route not found."})

        except Exception as e:
            json_response(self, 500, {"error": str(e)})


    # ────────────────────────────────────────────────────
    #  POST
    # ────────────────────────────────────────────────────
    def do_POST(self):
        parsed = urlparse(self.path)
        path   = parsed.path.rstrip("/")
        parts  = [p for p in path.split("/") if p]
        body   = read_body(self)   # FIX: was read_handler (function didn't exist by that name)

        try:

            # POST /api/books
            if parts == ["api", "books"]:
                title  = body.get("title",  "").strip()
                author = body.get("author", "").strip()
                genre  = body.get("genre",  "")
                isbn   = body.get("isbn",   "")
                copies = int(body.get("total_copies", 1))

                if not title or not author:
                    json_response(self, 400, {"error": "title and author are required."})
                    return

                conn = get_connection()
                cur  = conn.cursor()
                cur.execute("""
                    INSERT INTO books (title, author, genre, isbn, total_copies, avail_copies)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (title, author, genre, isbn, copies, copies))
                conn.commit()
                cur.close(); conn.close()
                json_response(self, 201, {"message": f"Book '{title}' added successfully."})

            # POST /api/members
            elif parts == ["api", "members"]:
                name  = body.get("name",  "").strip()
                email = body.get("email", "").strip()
                phone = body.get("phone", "")

                if not name or not email:
                    json_response(self, 400, {"error": "name and email are required."})
                    return

                conn = get_connection()
                cur  = conn.cursor()
                cur.execute("""
                    INSERT INTO members (name, email, phone)
                    VALUES (%s, %s, %s)
                """, (name, email, phone))
                conn.commit()
                cur.close(); conn.close()
                json_response(self, 201, {"message": f"Member '{name}' registered successfully."})

            # POST /api/borrows — issue a book
            elif parts == ["api", "borrows"]:
                book_id   = body.get("book_id")
                member_id = body.get("member_id")

                if not book_id or not member_id:
                    json_response(self, 400, {"error": "book_id and member_id are required."})
                    return

                book_id   = int(book_id)
                member_id = int(member_id)

                conn = get_connection()
                cur  = conn.cursor()

                # Check 1 — book exists and has copies
                cur.execute("SELECT title, avail_copies FROM books WHERE book_id = %s", (book_id,))
                book = cur.fetchone()
                if not book:
                    cur.close(); conn.close()
                    json_response(self, 404, {"error": f"Book #{book_id} does not exist."})
                    return
                if book[1] <= 0:
                    cur.close(); conn.close()
                    json_response(self, 400, {"error": f"No available copies of '{book[0]}'."})
                    return

                # Check 2 — member exists and is active
                cur.execute("SELECT name, is_active FROM members WHERE member_id = %s", (member_id,))
                member = cur.fetchone()
                if not member:
                    cur.close(); conn.close()
                    json_response(self, 404, {"error": f"Member #{member_id} does not exist."})
                    return
                if not member[1]:
                    cur.close(); conn.close()
                    json_response(self, 400, {"error": f"Member '{member[0]}' is deactivated."})
                    return

                # Check 3 — not already borrowed
                cur.execute("""
                    SELECT record_id FROM borrow_records
                    WHERE book_id = %s AND member_id = %s AND return_date IS NULL
                """, (book_id, member_id))
                if cur.fetchone():
                    cur.close(); conn.close()
                    json_response(self, 400, {"error": f"'{member[0]}' already has this book borrowed."})
                    return

                # All checks passed — insert record
                borrow_date = date.today()
                due_date    = borrow_date + timedelta(days=14)

                cur.execute("""
                    INSERT INTO borrow_records (book_id, member_id, borrow_date, due_date)
                    VALUES (%s, %s, %s, %s)
                """, (book_id, member_id, borrow_date, due_date))

                cur.execute(
                    "UPDATE books SET avail_copies = avail_copies - 1 WHERE book_id = %s",
                    (book_id,)
                )

                conn.commit()
                cur.close(); conn.close()

                json_response(self, 201, {
                    "message":  f"'{book[0]}' issued to '{member[0]}' successfully.",
                    "due_date": str(due_date)
                })

            # POST /api/borrows/<id>/return
            elif (len(parts) == 4 and parts[:2] == ["api", "borrows"]
                  and parts[3] == "return"):
                record_id = int(parts[2])

                conn = get_connection()
                cur  = conn.cursor()

                cur.execute("""
                    SELECT record_id, book_id, due_date, return_date
                    FROM borrow_records WHERE record_id = %s
                """, (record_id,))
                record = cur.fetchone()

                if not record:
                    cur.close(); conn.close()
                    json_response(self, 404, {"error": f"Borrow record #{record_id} not found."})
                    return

                _, book_id, due_date, return_date = record

                if return_date is not None:
                    cur.close(); conn.close()
                    json_response(self, 400, {"error": f"Record #{record_id} already returned on {return_date}."})
                    return

                today = date.today()
                fine  = calculate_fine(due_date, today)

                cur.execute("""
                    UPDATE borrow_records
                    SET return_date = %s, fine_amount = %s
                    WHERE record_id = %s
                """, (today, fine, record_id))

                cur.execute(
                    "UPDATE books SET avail_copies = avail_copies + 1 WHERE book_id = %s",
                    (book_id,)
                )

                conn.commit()
                cur.close(); conn.close()

                msg = "Book returned on time. No fine." if fine == 0 else f"Book returned late. Fine: Rs.{fine:.2f}"
                json_response(self, 200, {
                    "message":     msg,
                    "fine_amount": float(fine)
                })

            else:
                json_response(self, 404, {"error": "Route not found."})

        except Exception as e:
            json_response(self, 500, {"error": str(e)})


    # ────────────────────────────────────────────────────
    #  PUT
    # ────────────────────────────────────────────────────

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path.strip("/")
        parts = [p for p in path.split("/") if p]
        body = read_body(self)

        try:

            # PUT /api/books/<id>
            if len(parts) == 3 and parts[:2] == ["api", "books"]:
                book_id = int(parts[2])
                fields, values = [], []
                if body.get("title")  is not None: fields.append("title = %s");  values.append(body["title"])
                if body.get("author") is not None: fields.append("author = %s"); values.append(body["author"])
                if body.get("genre")  is not None: fields.append("genre = %s");  values.append(body["genre"])

                if not fields:
                    json_response(self, 400, {"error": "No fields provided to update."})
                    return

                values.append(book_id)
                conn = get_connection()
                cur  = conn.cursor()
                cur.execute(f"UPDATE books SET {', '.join(fields)} WHERE book_id = %s", tuple(values))
                conn.commit()
                affected = cur.rowcount
                cur.close(); conn.close()
                if affected == 0:
                    json_response(self, 404, {"error": f"Book #{book_id} not found."})
                else:
                    json_response(self, 200, {"message": f"Book #{book_id} updated successfully."})

            # PUT /api/members/<id>/deactivate
            elif (len(parts) == 4 and parts[:2] == ["api", "members"] and parts[3] == "deactivate"):
                member_id = int(parts[2])
                conn = get_connection()
                cur  = conn.cursor()
                cur.execute(
                    "UPDATE members SET is_active = FALSE WHERE member_id = %s",
                    (member_id,)
                )
                conn.commit()
                affected = cur.rowcount
                cur.close(); conn.close()
                if affected == 0:
                    json_response(self, 404, {"error": f"Member #{member_id} not found."})
                else:
                    json_response(self, 200, {"message": f"Member #{member_id} deactivated."})

            else:
                json_response(self, 404, {"error": "Route not found."})

        except Exception as e:
            json_response(self, 500, {"error": str(e)})


    # ────────────────────────────────────────────────────
    #  DELETE
    # ────────────────────────────────────────────────────

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path   = parsed.path.rstrip("/")
        parts  = [p for p in path.split("/") if p]

        try:
            
            # DELETE /api/books/<id>
            if len(parts) == 3 and parts[:2] == ["api", "books"]:
                book_id = int(parts[2])
                conn = get_connection()
                cur  = conn.cursor()
                cur.execute("DELETE FROM books WHERE book_id = %s", (book_id,))
                conn.commit()
                affected = cur.rowcount
                cur.close(); conn.close()
                if affected == 0:
                    json_response(self, 404, {"error": f"Book #{book_id} not found."})
                else:
                    json_response(self, 200, {"message": f"Book #{book_id} deleted successfully."})

            else:
                json_response(self, 404, {"error": "Route not found."})

        except Exception as e:
            json_response(self, 500, {"error": str(e)})


# ─────────────────────────────────────────────────────
#  Start Server
# ─────────────────────────────────────────────────────

if __name__ == "__main__":
    HOST = "localhost"
    PORT = 8000
    server = HTTPServer((HOST, PORT), LibraryHandler)
    print(f"""
╔══════════════════════════════════════════════╗
║     Library Book Management — API Server     ║
╠══════════════════════════════════════════════╣
║  URL  →  http://{HOST}:{PORT}               ║
║  Ctrl+C to stop                              ║
╚══════════════════════════════════════════════╝
    """)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server stopped.")
