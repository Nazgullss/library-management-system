import sys 
import os 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.connection import get_connection

# ─────────────────────────────────────────
# 1. REGISTER A MEMBER
# ─────────────────────────────────────────

def register_member(name, email, phone):
    conn = get_connection()
    if not conn :
        return 
    cursor = conn.cursor()
    query = """
        INSERT INTO members(name , email , phone)
        VALUES(%s, %s, %s)
    """

    cursor.execute(query, (name, email, phone))
    conn.commit()

    print(f"Member {name} is registered successfully")

    cursor.close()
    conn.close()

# ─────────────────────────────────────────
# 2. GET ALL MEMBERS
# ─────────────────────────────────────────
def get_all_members():
    conn = get_connection()
    if not conn :
        return 
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM members")
    members= cursor.fetchall()

    if not members:
        print("No members found")
    else:
        print(f"\n{'ID':<5} {'Name':<25} {'Email':<30} {'Phone':<15} {'Joined':<12} {'Active'}")
        print("-" * 95)
        for m in members :
            active = "yes" if m[5] else "no"
            print(f"{m[0]:<5} {m[1]:<25} {m[2]:<30} {str(m[3]):<15} {str(m[4]):<12} {active}")
            
        cursor.close()
        conn.close()


# ─────────────────────────────────────────
# 3. GET MEMBER BY ID
# ─────────────────────────────────────────

def get_member_by_id(member_id):
    conn = get_connection()
    if not conn :
        return 
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM members WHERE member_id = %s;", (member_id,))
    m = cursor.fetchone()

    if not m :
        print(f"No member found with id {member_id}")
    else:
        print(f"Member details are:")
        print(f"   ID         : {m[0]}")
        print(f"   Name       : {m[1]}")
        print(f"   Email      : {m[2]}")
        print(f"   Phone      : {m[3]}")
        print(f"   Joined     : {m[4]}")
        print(f"   Active     : {'✅ Yes' if m[5] else '❌ No'}")

    cursor.close()
    conn.close()


# ─────────────────────────────────────────
# 4. DEACTIVATE MEMBER
# ─────────────────────────────────────────
def deactivate_member(member_id):
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    cursor.execute ("UPDATE members SET is_active = FALSE WHERE member_id = %s; ", (member_id,))
    conn.commit()

    if cursor.rowcount == 0 :
        print(f"No member found with id{member_id}")

    else:
        print(f"Member with id : {member_id} deactivated successfully !")

    cursor.close()
    conn.close()


# ─────────────────────────────────────────
# 4. REACTIVATE MEMBERSHIP OF A MEMBER
# ─────────────────────────────────────────

def reactivate(member_id):
    # making a connection 
    conn = get_connection()
    if not conn:
        return 
    
    cursor = conn.cursor()

    # writing the query 
    query = """
        UPDATE members 
        SET is_active = TRUE 
        WHERE member_id = %s ;
    """
    cursor.execute(query, (member_id,))
    conn.commit()

    if cursor.rowcount == 0 :
        print(f"No member found with id {member_id}")
    else:
        print(f"Member with ID {member_id} activated successfully !")

    cursor.close()
    conn.close()



# this is just for testing purpose 
if __name__ == "__main__":
    # register_member("Pranav Sharma", "pranav@gmail.com", "9876543210")
    # register_member("Rohit Verma",   "rohit@gmail.com",  "9123456780")
    # get_all_members()
    # get_member_by_id(1)
    # deactivate_member(2)
    # register_member("Samriddhi Sharma" , "samriddhi@gmail.com" , "9050432211")
    # register_member("Rohit Verma",   "rohit@gmail.com",  "9123456780")
    # get_all_members()   # Rohit should show ❌ No now
    deactivate_member(3)
    print("\n")
    get_all_members()
    print("\n")
    reactivate(3)
    print("\n")
    get_all_members()




