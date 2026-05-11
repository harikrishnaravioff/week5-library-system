"""
Library Management System
A comprehensive OOP-based library management system.
"""

import json
import os
from datetime import datetime, timedelta


# ══════════════════════════════════════════════════════
#  BOOK CLASS
# ══════════════════════════════════════════════════════

class Book:
    """Represents a book in the library."""

    def __init__(self, title, author, isbn, year=None):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.year = year
        self.available = True
        self.borrowed_by = None
        self.due_date = None
        self.date_added = datetime.now().strftime('%Y-%m-%d')

    def check_out(self, member_id, loan_period=14):
        """Check out the book to a member."""
        if not self.available:
            return False, "Book is already checked out."
        self.available = False
        self.borrowed_by = member_id
        self.due_date = (datetime.now() + timedelta(days=loan_period)).strftime('%Y-%m-%d')
        return True, f"Book checked out successfully. Due date: {self.due_date}"

    def return_book(self):
        """Return the book to the library."""
        if self.available:
            return False, "Book is already in the library."
        overdue = self.is_overdue()
        days = self.days_overdue()
        self.available = True
        self.borrowed_by = None
        self.due_date = None
        if overdue:
            fine = days * 1.00
            return True, f"Book returned (was {days} day(s) overdue). Fine: ${fine:.2f}"
        return True, "Book returned successfully."

    def is_overdue(self):
        """Check if the book is overdue."""
        if self.due_date and not self.available:
            return datetime.now() > datetime.strptime(self.due_date, '%Y-%m-%d')
        return False

    def days_overdue(self):
        """Calculate number of days overdue."""
        if self.is_overdue():
            return (datetime.now() - datetime.strptime(self.due_date, '%Y-%m-%d')).days
        return 0

    def to_dict(self):
        """Convert book to dictionary for JSON saving."""
        return {
            'title': self.title,
            'author': self.author,
            'isbn': self.isbn,
            'year': self.year,
            'available': self.available,
            'borrowed_by': self.borrowed_by,
            'due_date': self.due_date,
            'date_added': self.date_added,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Book instance from a dictionary."""
        book = cls(data['title'], data['author'], data['isbn'], data.get('year'))
        book.available = data['available']
        book.borrowed_by = data.get('borrowed_by')
        book.due_date = data.get('due_date')
        book.date_added = data.get('date_added', datetime.now().strftime('%Y-%m-%d'))
        return book

    def __str__(self):
        status = "Available" if self.available else f"Borrowed by {self.borrowed_by} (Due: {self.due_date})"
        year_str = f" [{self.year}]" if self.year else ""
        return f"'{self.title}' by {self.author}{year_str} | ISBN: {self.isbn} | {status}"


# ══════════════════════════════════════════════════════
#  MEMBER CLASS
# ══════════════════════════════════════════════════════

class Member:
    """Represents a library member."""

    MAX_BORROW_LIMIT = 5

    def __init__(self, name, member_id, email=None, phone=None):
        self.name = name
        self.member_id = member_id
        self.email = email
        self.phone = phone
        self.borrowed_books = []    # list of ISBNs currently borrowed
        self.borrow_history = []    # full history list of dicts
        self.join_date = datetime.now().strftime('%Y-%m-%d')

    def can_borrow(self):
        return len(self.borrowed_books) < self.MAX_BORROW_LIMIT

    def borrow_book(self, isbn):
        """Record a borrow on the member's account."""
        if not self.can_borrow():
            return False, f"Borrow limit reached ({self.MAX_BORROW_LIMIT} books max)."
        if isbn in self.borrowed_books:
            return False, "Member already has this book."
        self.borrowed_books.append(isbn)
        self.borrow_history.append({
            'isbn': isbn,
            'borrowed_on': datetime.now().strftime('%Y-%m-%d'),
            'returned_on': None,
        })
        return True, f"Book recorded on {self.name}'s account."

    def return_book(self, isbn):
        """Record a return on the member's account."""
        if isbn not in self.borrowed_books:
            return False, "This book is not on the member's account."
        self.borrowed_books.remove(isbn)
        for record in reversed(self.borrow_history):
            if record['isbn'] == isbn and record['returned_on'] is None:
                record['returned_on'] = datetime.now().strftime('%Y-%m-%d')
                break
        return True, f"Book removed from {self.name}'s account."

    def to_dict(self):
        return {
            'name': self.name,
            'member_id': self.member_id,
            'email': self.email,
            'phone': self.phone,
            'borrowed_books': self.borrowed_books,
            'borrow_history': self.borrow_history,
            'join_date': self.join_date,
        }

    @classmethod
    def from_dict(cls, data):
        member = cls(data['name'], data['member_id'], data.get('email'), data.get('phone'))
        member.borrowed_books = data.get('borrowed_books', [])
        member.borrow_history = data.get('borrow_history', [])
        member.join_date = data.get('join_date', datetime.now().strftime('%Y-%m-%d'))
        return member

    def __str__(self):
        return (f"[{self.member_id}] {self.name} | "
                f"Books: {len(self.borrowed_books)}/{self.MAX_BORROW_LIMIT} | "
                f"Joined: {self.join_date}")


# ══════════════════════════════════════════════════════
#  LIBRARY CLASS
# ══════════════════════════════════════════════════════

class Library:
    """Manages the collection of books and members."""

    def __init__(self, name="City Library", data_dir="library_data"):
        self.name = name
        self.data_dir = data_dir
        self.books = {}     # isbn  -> Book
        self.members = {}   # member_id -> Member
        os.makedirs(data_dir, exist_ok=True)

    # ── Book management ───────────────────────────────

    def add_book(self, book):
        if book.isbn in self.books:
            return False, f"A book with ISBN {book.isbn} already exists."
        self.books[book.isbn] = book
        return True, f"'{book.title}' added to the library."

    def remove_book(self, isbn):
        book = self.books.get(isbn)
        if not book:
            return False, "Book not found."
        if not book.available:
            return False, "Cannot remove a book that is currently borrowed."
        del self.books[isbn]
        return True, f"'{book.title}' removed from the library."

    def find_book(self, isbn):
        return self.books.get(isbn)

    def search_books(self, query, field="title"):
        """Search books by title, author, or isbn."""
        query = query.lower().strip()
        results = []
        for book in self.books.values():
            value = getattr(book, field, "")
            if value and query in str(value).lower():
                results.append(book)
        return results

    def available_books(self):
        return [b for b in self.books.values() if b.available]

    def overdue_books(self):
        return [b for b in self.books.values() if b.is_overdue()]

    # ── Member management ─────────────────────────────

    def register_member(self, member):
        if member.member_id in self.members:
            return False, f"Member ID {member.member_id} is already registered."
        self.members[member.member_id] = member
        return True, f"Member '{member.name}' registered with ID {member.member_id}."

    def remove_member(self, member_id):
        member = self.members.get(member_id)
        if not member:
            return False, "Member not found."
        if member.borrowed_books:
            return False, "Member still has borrowed books. Return them first."
        del self.members[member_id]
        return True, f"Member '{member.name}' removed."

    def find_member(self, member_id):
        return self.members.get(member_id)

    def generate_member_id(self):
        """Auto-generate the next member ID like MEM001, MEM002 ..."""
        nums = [int(mid[3:]) for mid in self.members
                if mid.startswith("MEM") and mid[3:].isdigit()]
        return f"MEM{(max(nums) + 1 if nums else 1):03d}"

    # ── Core operations ───────────────────────────────

    def borrow_book(self, isbn, member_id, loan_period=14):
        book = self.find_book(isbn)
        if not book:
            return False, "Book not found."
        member = self.find_member(member_id)
        if not member:
            return False, "Member not found."

        ok, msg = member.borrow_book(isbn)
        if not ok:
            return False, msg

        ok2, msg2 = book.check_out(member_id, loan_period)
        if not ok2:
            member.borrowed_books.remove(isbn)  # rollback
            return False, msg2

        return True, msg2

    def return_book(self, isbn, member_id):
        book = self.find_book(isbn)
        if not book:
            return False, "Book not found."
        member = self.find_member(member_id)
        if not member:
            return False, "Member not found."

        ok, msg = member.return_book(isbn)
        if not ok:
            return False, msg

        ok2, msg2 = book.return_book()
        if not ok2:
            member.borrowed_books.append(isbn)  # rollback
            return False, msg2

        return True, msg2

    # ── Statistics ────────────────────────────────────

    def statistics(self):
        total = len(self.books)
        avail = len(self.available_books())
        return {
            'total_books':    total,
            'available_books': avail,
            'borrowed_books': total - avail,
            'overdue_books':  len(self.overdue_books()),
            'total_members':  len(self.members),
        }

    # ── File operations ───────────────────────────────

    def _books_path(self):
        return os.path.join(self.data_dir, "books.json")

    def _members_path(self):
        return os.path.join(self.data_dir, "members.json")

    def save(self):
        try:
            with open(self._books_path(), 'w') as f:
                json.dump({isbn: b.to_dict() for isbn, b in self.books.items()}, f, indent=2)
            with open(self._members_path(), 'w') as f:
                json.dump({mid: m.to_dict() for mid, m in self.members.items()}, f, indent=2)
            return True, f"Saved {len(self.books)} books and {len(self.members)} members."
        except IOError as e:
            return False, f"Save failed: {e}"

    def load(self):
        msgs = []
        if os.path.exists(self._books_path()):
            try:
                with open(self._books_path()) as f:
                    data = json.load(f)
                self.books = {isbn: Book.from_dict(d) for isbn, d in data.items()}
                msgs.append(f"Loaded {len(self.books)} books from file")
            except (IOError, json.JSONDecodeError) as e:
                msgs.append(f"Could not load books: {e}")
        if os.path.exists(self._members_path()):
            try:
                with open(self._members_path()) as f:
                    data = json.load(f)
                self.members = {mid: Member.from_dict(d) for mid, d in data.items()}
                msgs.append(f"Loaded {len(self.members)} members from file")
            except (IOError, json.JSONDecodeError) as e:
                msgs.append(f"Could not load members: {e}")
        return msgs


# ══════════════════════════════════════════════════════
#  DISPLAY HELPERS
# ══════════════════════════════════════════════════════

def divider(char="-", width=40):
    print(char * width)

def print_book(book, index=None):
    prefix = f"{index}. " if index is not None else "   "
    print(f"{prefix}{book.title}")
    print(f"   Author: {book.author}")
    print(f"   ISBN: {book.isbn}")
    if book.year:
        print(f"   Year: {book.year}")
    if book.available:
        status = "Available"
    else:
        overdue_str = f" [OVERDUE by {book.days_overdue()} day(s)]" if book.is_overdue() else ""
        status = f"Borrowed by {book.borrowed_by} (Due: {book.due_date}){overdue_str}"
    print(f"   Status: {status}")

def print_member(member, index=None):
    prefix = f"{index}. " if index is not None else "   "
    print(f"{prefix}[{member.member_id}] {member.name}")
    if member.email:
        print(f"   Email: {member.email}")
    if member.phone:
        print(f"   Phone: {member.phone}")
    print(f"   Books borrowed: {len(member.borrowed_books)}/{member.MAX_BORROW_LIMIT}")
    print(f"   Member since: {member.join_date}")

def pause():
    input("\nPress Enter to continue...")


# ══════════════════════════════════════════════════════
#  MENU ACTIONS
# ══════════════════════════════════════════════════════

def menu_add_book(lib):
    print("\n================================")
    print("         ADD NEW BOOK")
    print("================================")
    title  = input("Enter title: ").strip()
    author = input("Enter author: ").strip()
    isbn   = input("Enter ISBN: ").strip()
    year   = input("Enter year (or press Enter to skip): ").strip()
    year   = int(year) if year.isdigit() else None

    if not title or not author or not isbn:
        print("Error: Title, author, and ISBN are required.")
        pause()
        return

    book = Book(title, author, isbn, year)
    ok, msg = lib.add_book(book)
    print(f"\n{'SUCCESS' if ok else 'ERROR'}: {msg}")
    pause()


def menu_register_member(lib):
    print("\n================================")
    print("      REGISTER NEW MEMBER")
    print("================================")
    name  = input("Enter full name: ").strip()
    mid   = input("Enter member ID (or press Enter to auto-generate): ").strip()
    if not mid:
        mid = lib.generate_member_id()
        print(f"Assigned ID: {mid}")
    email = input("Enter email (optional): ").strip()
    phone = input("Enter phone (optional): ").strip()

    if not name:
        print("Error: Name is required.")
        pause()
        return

    member = Member(name, mid, email or None, phone or None)
    ok, msg = lib.register_member(member)
    print(f"\n{'SUCCESS' if ok else 'ERROR'}: {msg}")
    pause()


def menu_borrow_book(lib):
    print("\n================================")
    print("          BORROW BOOK")
    print("================================")
    isbn      = input("Enter book ISBN: ").strip()
    member_id = input("Enter member ID: ").strip()
    ok, msg   = lib.borrow_book(isbn, member_id)
    print(f"\n{'SUCCESS' if ok else 'ERROR'}: {msg}")
    pause()


def menu_return_book(lib):
    print("\n================================")
    print("          RETURN BOOK")
    print("================================")
    isbn      = input("Enter book ISBN: ").strip()
    member_id = input("Enter member ID: ").strip()
    ok, msg   = lib.return_book(isbn, member_id)
    print(f"\n{'SUCCESS' if ok else 'ERROR'}: {msg}")
    pause()


def menu_search(lib):
    print("\n================================")
    print("         SEARCH BOOKS")
    print("================================")
    print("Search books by:")
    print("1. Title")
    print("2. Author")
    print("3. ISBN")
    print("4. Show all available books")
    print()
    choice = input("Enter search option: ").strip()

    if choice == "4":
        books = lib.available_books()
        print(f"\nAll Available Books ({len(books)}):")
        divider()
        for i, b in enumerate(books, 1):
            print_book(b, i)
            print()
        pause()
        return

    field_map = {"1": ("title", "title"), "2": ("author", "author"), "3": ("isbn", "ISBN")}
    if choice not in field_map:
        print("Invalid option.")
        pause()
        return

    field, label = field_map[choice]
    query = input(f"Enter {label} to search: ").strip()
    results = lib.search_books(query, field)

    print(f"\nSearch Results for '{query}':")
    divider()
    if results:
        for i, b in enumerate(results, 1):
            print_book(b, i)
            print()
        print(f"Found {len(results)} book(s) matching '{query}'")
    else:
        print(f"No books found matching '{query}'.")
    pause()


def menu_view_all_books(lib):
    print("\n================================")
    print(f"   ALL BOOKS ({len(lib.books)} total)")
    print("================================")
    if not lib.books:
        print("No books in the library yet.")
    else:
        for i, book in enumerate(lib.books.values(), 1):
            print_book(book, i)
            print()
    pause()


def menu_view_all_members(lib):
    print("\n================================")
    print(f"  ALL MEMBERS ({len(lib.members)} total)")
    print("================================")
    if not lib.members:
        print("No members registered yet.")
    else:
        for i, member in enumerate(lib.members.values(), 1):
            print_member(member, i)
            print()
    pause()


def menu_overdue(lib):
    overdue = lib.overdue_books()
    print("\n================================")
    print(f"  OVERDUE BOOKS ({len(overdue)} total)")
    print("================================")
    if not overdue:
        print("No overdue books! Great job.")
    else:
        for i, b in enumerate(overdue, 1):
            print_book(b, i)
            fine = b.days_overdue() * 1.00
            print(f"   Fine: ${fine:.2f}")
            print()
    pause()


def menu_statistics(lib):
    s = lib.statistics()
    print("\n================================")
    print("     LIBRARY STATISTICS")
    print("================================")
    print(f"Total books:     {s['total_books']}")
    print(f"Available:       {s['available_books']}")
    print(f"Borrowed:        {s['borrowed_books']}")
    print(f"Overdue:         {s['overdue_books']}")
    print(f"Total members:   {s['total_members']}")
    pause()


# ══════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════

def main():
    lib = Library("City Library")

    print("================================")
    print("    LIBRARY MANAGEMENT SYSTEM")
    print("================================")

    msgs = lib.load()
    for m in msgs:
        print(m)

    while True:
        print("\n================================")
        print("           MAIN MENU")
        print("================================")
        print("1. Add New Book")
        print("2. Register New Member")
        print("3. Borrow Book")
        print("4. Return Book")
        print("5. Search Books")
        print("6. View All Books")
        print("7. View All Members")
        print("8. View Overdue Books")
        print("9. Statistics")
        print("10. Save & Exit")
        print("0. Exit Without Saving")
        print()

        choice = input("Enter your choice: ").strip()

        if   choice == "1":  menu_add_book(lib)
        elif choice == "2":  menu_register_member(lib)
        elif choice == "3":  menu_borrow_book(lib)
        elif choice == "4":  menu_return_book(lib)
        elif choice == "5":  menu_search(lib)
        elif choice == "6":  menu_view_all_books(lib)
        elif choice == "7":  menu_view_all_members(lib)
        elif choice == "8":  menu_overdue(lib)
        elif choice == "9":  menu_statistics(lib)
        elif choice == "10":
            ok, msg = lib.save()
            print(f"\n{'SUCCESS' if ok else 'ERROR'}: {msg}")
            print("Goodbye!")
            break
        elif choice == "0":
            print("Exiting without saving. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from the menu.")


if __name__ == "__main__":
    main()