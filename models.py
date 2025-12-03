# models.py
from __future__ import annotations
import csv
from dataclasses import dataclass
from datetime import date
from typing import Dict, Optional, Iterable

CSV_FILE = "library_data.csv"
CSV_FIELDNAMES = [
    "type",
    "isbn", "title", "author", "category", "total_copies", "available_copies",
    "member_id", "name", "max_borrow",
    "record_id", "borrow_isbn", "borrow_member", "borrow_date", "due_date", "return_date",
]


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int
    category: str
    def is_available(self) -> bool:
        return self.available_copies > 0

@dataclass
class Member:
    member_id: int
    name: str
    max_borrow: int = 3

@dataclass
class BorrowRecord:
    record_id: int
    isbn: str
    member_id: int
    borrow_date: str
    due_date: str
    return_date: Optional[str] = None

class CSVDatabase:
    def __init__(self, path: str = CSV_FILE) -> None:
        self.path = path
        self.books: Dict[str, Book] = {}
        self.members: Dict[int, Member] = {}
        self.records: Dict[int, BorrowRecord] = {}

    def load(self) -> None:
        self.books.clear()
        self.members.clear()
        self.records.clear()
        try:
            with open(self.path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f, fieldnames=CSV_FIELDNAMES)
                rows = list(reader)
                if not rows:
                    return
                first = rows[0]
                header_detected = all(first[k] == k for k in CSV_FIELDNAMES)
                start_idx = 1 if header_detected else 0
                for row in rows[start_idx:]:
                    rtype = (row.get("type") or "").strip().upper()
                    if rtype == "BOOK":
                        isbn = (row.get("isbn") or "").strip()
                        if not isbn:
                            continue
                        book = Book(
                            isbn=isbn,
                            title=(row.get("title") or "").strip(),
                            author=(row.get("author") or "").strip(),
                            category=(row.get("category") or "General").strip(),
                            total_copies=int(row.get("total_copies") or 0),
                            available_copies=int(row.get("available_copies") or 0),
                        )
                        self.books[isbn] = book
                    elif rtype == "MEMBER":
                        mid_text = (row.get("member_id") or "").strip()
                        if not mid_text:
                            continue
                        mid = int(mid_text)
                        member = Member(
                            member_id=mid,
                            name=(row.get("name") or "").strip(),
                            max_borrow=int(row.get("max_borrow") or 3),
                        )
                        self.members[mid] = member
                    elif rtype == "RECORD":
                        rid_text = (row.get("record_id") or "").strip()
                        if not rid_text:
                            continue
                        rid = int(rid_text)
                        record = BorrowRecord(
                            record_id=rid,
                            isbn=(row.get("borrow_isbn") or "").strip(),
                            member_id=int(row.get("borrow_member") or 0),
                            borrow_date=(row.get("borrow_date") or "").strip(),
                            due_date=(row.get("due_date") or "").strip(),
                            return_date=(row.get("return_date") or "").strip() or None,
                        )
                        self.records[rid] = record
        except FileNotFoundError:
            return

    def save(self) -> None:
        with open(self.path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()
            for b in self.books.values():
                writer.writerow({
                    "type": "BOOK",
                    "isbn": b.isbn,
                    "title": b.title,
                    "author": b.author,
                    "total_copies": str(b.total_copies),
                    "available_copies": str(b.available_copies),
                })
            for m in self.members.values():
                writer.writerow({
                    "type": "MEMBER",
                    "member_id": str(m.member_id),
                    "name": m.name,
                    "max_borrow": str(m.max_borrow),
                })
            for r in self.records.values():
                writer.writerow({
                    "type": "RECORD",
                    "record_id": str(r.record_id),
                    "borrow_isbn": r.isbn,
                    "borrow_member": str(r.member_id),
                    "borrow_date": r.borrow_date,
                    "due_date": r.due_date,
                    "return_date": r.return_date or "",
                })

    # ID helpers
    def next_member_id(self) -> int:
        return max(self.members.keys(), default=0) + 1

    def next_record_id(self) -> int:
        return max(self.records.keys(), default=0) + 1

    # CRUD helpers
    def add_book(self, book: Book) -> None:
        if book.isbn in self.books:
            existing = self.books[book.isbn]
            existing.total_copies += book.total_copies
            existing.available_copies += book.available_copies
        else:
            self.books[book.isbn] = book

    def update_book(self, isbn: str, **fields) -> bool:
        book = self.books.get(isbn)
        if not book:
            return False
        if "title" in fields:
            book.title = fields["title"]
        if "author" in fields:
            book.author = fields["author"]
        if "total_copies" in fields:
            book.total_copies = int(fields["total_copies"])
        if "available_copies" in fields:
            book.available_copies = int(fields["available_copies"])
        return True

    def add_member(self, name: str, max_borrow: int = 3) -> Member:
        mid = self.next_member_id()
        member = Member(member_id=mid, name=name, max_borrow=max_borrow)
        self.members[mid] = member
        return member

    def update_member(self, member_id: int, **fields) -> bool:
        member = self.members.get(member_id)
        if not member:
            return False
        if "name" in fields:
            member.name = fields["name"]
        if "max_borrow" in fields:
            member.max_borrow = int(fields["max_borrow"])
        return True

    def add_record(self, record: BorrowRecord) -> None:
        self.records[record.record_id] = record

    def update_record(self, record_id: int, **fields) -> bool:
        rec = self.records.get(record_id)
        if not rec:
            return False
        if "return_date" in fields:
            rec.return_date = fields["return_date"]
        if "due_date" in fields:
            rec.due_date = fields["due_date"]
        return True

    # Iterators
    def all_books(self) -> Iterable[Book]:
        return self.books.values()
    def all_members(self) -> Iterable[Member]:
        return self.members.values()
    def all_records(self) -> Iterable[BorrowRecord]:
        return self.records.values()
