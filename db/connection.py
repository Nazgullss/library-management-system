import pymysql 
from pymysql import Error

def get_connection():
    try:
        connection = pymysql.connect(
            host="localhost",
            port = 3306 ,
            user="root",
            password="Your password here",  # putting my root password
            database="library_db",
        )
        print("connection is successful")
        return connection
        
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None
