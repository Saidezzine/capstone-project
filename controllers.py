# controllers.py
from datetime import date, timedelta
from typing import List, Optional
from models import CSVDatabase, Book, Member, BorrowRecord
import numpy as np
from collections import defaultdict

class LibraryController:
    def __init__(self, db: Optional[CSVDatabase] = None):
        self.db = db or CSVDatabase()
        self.db.load()

    # ----- Book & member management -----
    def add_book(self, isbn: str, title: str, author: str, category: str = "General", copies: int = 1):
        book = Book(isbn=isbn, title=title, author=author, category=category, total_copies=copies, available_copies=copies)
        self.db.add_book(book)
        self.db.save()

    def update_book(self, isbn: str, **fields) -> bool:
        ok = self.db.update_book(isbn, **fields)
        if ok:
            self.db.save()
        return ok

    def register_member(self, name: str, max_borrow: int = 3) -> Member:
        member = self.db.add_member(name=name, max_borrow=max_borrow)
        self.db.save()
        return member

    def update_member(self, member_id: int, **fields) -> bool:
        ok = self.db.update_member(member_id, **fields)
        if ok:
            self.db.save()
        return ok

    # ----- Search & list -----
    def search_books(self, query: str) -> List[Book]:
        q = query.lower()
        return [b for b in self.db.all_books() if q in b.title.lower() or q in b.author.lower() or q in b.isbn.lower()]

    def list_books(self) -> List[Book]:
        return list(self.db.all_books())

    def list_members(self) -> List[Member]:
        return list(self.db.all_members())

    def get_member_records(self, member_id: int) -> List[BorrowRecord]:
        return [r for r in self.db.all_records() if r.member_id == member_id]

    def get_record(self, record_id: int) -> Optional[BorrowRecord]:
        return self.db.records.get(record_id)

    # ----- Borrow & return -----
    def borrow_book(self, isbn: str, member_id: int, days: int = 14) -> Optional[BorrowRecord]:
        book = self.db.books.get(isbn)
        if not book or not book.is_available():
            return None
        member = self.db.members.get(member_id)
        if not member:
            return None
        current_borrows = sum(1 for r in self.db.all_records() if r.member_id == member_id and r.return_date is None)
        if current_borrows >= member.max_borrow:
            return None
        borrow_dt = date.today()
        due_dt = borrow_dt + timedelta(days=days)
        rid = self.db.next_record_id()
        record = BorrowRecord(record_id=rid, isbn=isbn, member_id=member_id,
                              borrow_date=borrow_dt.isoformat(), due_date=due_dt.isoformat())
        self.db.add_record(record)
        book.available_copies -= 1
        self.db.save()
        return record

    def return_book(self, record_id: int) -> bool:
        rec = self.db.records.get(record_id)
        if not rec or rec.return_date is not None:
            return False
        rec.return_date = date.today().isoformat()
        book = self.db.books.get(rec.isbn)
        if book:
            book.available_copies += 1
        self.db.update_record(record_id, return_date=rec.return_date)
        self.db.save()
        return True
    def most_borrowed_categories(self, top_n: int = 5):
            """Return the top N most borrowed categories."""
            counts = defaultdict(int)
            for record in self.db.all_records():
                if record.return_date is None:  # count active borrows
                    book = self.db.books.get(record.isbn)
                    if book:
                        counts[book.category] += 1

            # Use numpy to sort counts
            categories = np.array(list(counts.keys()))
            borrow_counts = np.array(list(counts.values()))

            sorted_indices = np.argsort(borrow_counts)[::-1]  
            top_categories = categories[sorted_indices][:top_n]
            top_counts = borrow_counts[sorted_indices][:top_n]

            return list(zip(top_categories, top_counts))