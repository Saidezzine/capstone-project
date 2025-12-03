# views.py
from controllers import LibraryController

def pretty_book(b):
    return f"{b.title} | {b.author} | ISBN:{b.isbn} | available: {b.available_copies}/{b.total_copies}"

def main():
    lib = LibraryController()

    # preload sample data if empty
    if not lib.list_books():
        lib.add_book("978-0135166307", "Clean Code", "Robert C. Martin", 3)
        lib.add_book("978-1492056305", "Designing Data-Intensive Applications", "Martin Kleppmann", 1)
    if not lib.list_members():
        lib.register_member("Alice")
        lib.register_member("Bob")

    menu = """
Library Management System
1) List books
2) Search books
3) Borrow book
4) Return book
5) Register member
6) List members
7) Member records
8) Update book
9) Update member
10) Add new book
11) Most borrowed categories
0) Exit
"""
    while True:
        print(menu)
        choice = input("Choose: ").strip()
        if choice == "1":
            for b in lib.list_books():
                print(pretty_book(b))
        elif choice == "2":
            q = input("Search query: ").strip()
            for b in lib.search_books(q):
                print(pretty_book(b))
        elif choice == "3":
            try:
                member_id = int(input("Member ID: ").strip())
            except ValueError:
                print("Invalid member id"); continue
            isbn = input("ISBN: ").strip()
            rec = lib.borrow_book(isbn, member_id)
            print(f"Borrowed. Record id: {rec.record_id} | Due: {rec.due_date}" if rec else "Could not borrow.")
        elif choice == "4":
            try:
                rid = int(input("Record ID: ").strip())
            except ValueError:
                print("Invalid record id"); continue
            print("Returned." if lib.return_book(rid) else "Failed to return.")
        elif choice == "5":
            name = input("Member name: ").strip()
            m = lib.register_member(name)
            print(f"Registered member id: {m.member_id}")
        elif choice == "6":
            for m in lib.list_members():
                print(f"ID:{m.member_id} | {m.name} | max borrow: {m.max_borrow}")
        elif choice == "7":
            try:
                mid = int(input("Member ID: ").strip())
            except ValueError:
                print("Invalid id"); continue
            recs = lib.get_member_records(mid)
            for r in recs:
                print(f"Record {r.record_id} | ISBN {r.isbn} | Borrowed {r.borrow_date} | Due {r.due_date} | Returned {r.return_date or '-'}")
        elif choice == "8":
            isbn = input("ISBN of book to update: ").strip()
            title = input("New title (leave blank to keep): ").strip()
            author = input("New author (leave blank to keep): ").strip()
            total = input("New total copies (leave blank to keep): ").strip()
            avail = input("New available copies (leave blank to keep): ").strip()
            fields = {}
            if title: fields["title"]=title
            if author: fields["author"]=author
            if total: fields["total_copies"]=int(total)
            if avail: fields["available_copies"]=int(avail)
            print("Updated." if lib.update_book(isbn, **fields) else "Failed to update.")
        elif choice == "9":
            mid = int(input("Member ID to update: ").strip())
            name = input("New name (leave blank to keep): ").strip()
            maxb = input("New max borrow (leave blank to keep): ").strip()
            fields = {}
            if name: fields["name"]=name
            if maxb: fields["max_borrow"]=int(maxb)
            print("Updated." if lib.update_member(mid, **fields) else "Failed to update.")
        elif choice == "10":
            isbn = input("ISBN: ").strip()
            title = input("Title: ").strip()
            author = input("Author: ").strip()
            copies = int(input("Number of copies: ").strip())
            lib.add_book(isbn, title, author, copies)
            print(f"Book '{title}' added with {copies} copies.")
        elif choice == "11":
            top = lib.most_borrowed_categories()
            print("Most borrowed categories:")
            for cat, cnt in top:
                print(f"{cat}: {cnt} borrows")
        elif choice == "0":
            print("Exiting...")
            break
        else:
            print("Unknown option.")

if __name__ == "__main__":
    main()
