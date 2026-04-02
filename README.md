# LibraryOS ??

A Library Book Management System built with pure Python and MySQL — no frameworks.

## Tech Stack
- **Backend:** Python (http.server stdlib) + pymysql
- **Frontend:** Vanilla HTML, CSS, JavaScript
- **Database:** MySQL

## Features
- Add, edit, delete books
- Register and manage members
- Issue and return books
- Fine calculation (Rs.5/day overdue)
- Overdue tracking dashboard

## How to Run
1. Install dependency: pip install pymysql
2. Set up MySQL and create the database tables
3. Add your DB password in db/connection.py
4. Start API: python api/server.py
5. Open frontend/index.html in browser
