import sqlite3

# Kết nối tới file database
conn = sqlite3.connect("library.db")
cursor = conn.cursor()

# Lấy danh sách bảng
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("=== DANH SÁCH BẢNG ===")
for table in tables:
    print(table[0])

# Xem dữ liệu bảng books
print("\n=== DỮ LIỆU BẢNG books ===")
try:
    cursor.execute("SELECT * FROM books;")
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(row)
    else:
        print("Bảng books chưa có dữ liệu.")
except Exception as e:
    print("Lỗi khi đọc bảng books:", e)

# Xem dữ liệu bảng users
print("\n=== DỮ LIỆU BẢNG users ===")
try:
    cursor.execute("SELECT * FROM users;")
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(row)
    else:
        print("Bảng users chưa có dữ liệu.")
except Exception as e:
    print("Lỗi khi đọc bảng users:", e)

# Xem dữ liệu bảng borrow_records
print("\n=== DỮ LIỆU BẢNG borrow_records ===")
try:
    cursor.execute("SELECT * FROM borrow_records;")
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(row)
    else:
        print("Bảng borrow_records chưa có dữ liệu.")
except Exception as e:
    print("Lỗi khi đọc bảng borrow_records:", e)

conn.close()