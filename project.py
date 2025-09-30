import tkinter as tk
from tkinter import messagebox
import mysql.connector
from mysql.connector import Error

class LibraryManagement:
    def __init__(self, master):
        self.master = master
        self.master.title("Library Management System")
        self.master.geometry("400x400")
        self.master.config(bg='#708090')

        self.books = []
        self.lend_list = []

        # Connect to the MySQL database
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                database='saikumar',
                user='root',  # Update with your MySQL username
                password=''  # Update with your MySQL password
            )
            self.cursor = self.connection.cursor()
        except Error as e:
            messagebox.showerror("Database Error", f"Error connecting to database: {e}")
            return

        # Labels
        self.login_label = tk.Label(self.master, text="Library Management System", font=("Helvetica", 16), bg='#708090', fg='white')
        self.login_label.pack()
        self.username_label = tk.Label(self.master, text="Username", font=("Helvetica", 12), bg='#708090', fg='white')
        self.username_label.pack()
        self.username_entry = tk.Entry(self.master, font=("Helvetica", 12))
        self.username_entry.pack()
        self.password_label = tk.Label(self.master, text="Password", font=("Helvetica", 12), bg='#708090', fg='white')
        self.password_label.pack()
        self.password_entry = tk.Entry(self.master, font=("Helvetica", 12), show="*")
        self.password_entry.pack()

        # Login
        self.login_button = tk.Button(self.master, text="Login", command=self.login, font=("Helvetica", 12))
        self.login_button.pack()

        # Register
        self.register_button = tk.Button(self.master, text="Register", command=self.register, font=("Helvetica", 12))
        self.register_button.pack()

        self.username = ""
        self.password = ""

    def login(self):
        self.username = self.username_entry.get()
        self.password = self.password_entry.get()

        query = "SELECT * FROM librarians WHERE username = %s AND password = %s"
        self.cursor.execute(query, (self.username, self.password))
        result = self.cursor.fetchone()

        if result:
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            self.login_label.destroy()
            self.username_label.destroy()
            self.username_entry.destroy()
            self.password_label.destroy()
            self.password_entry.destroy()
            self.login_button.destroy()
            self.register_button.destroy()
            self.library_management_screen()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def register(self):
        self.username = self.username_entry.get()
        self.password = self.password_entry.get()

        query = "INSERT INTO librarians (username, password) VALUES (%s, %s)"
        try:
            self.cursor.execute(query, (self.username, self.password))
            self.connection.commit()
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            messagebox.showinfo("Success", "Registration successful")
        except Error as e:
            messagebox.showerror("Error", f"Registration failed: {e}")

    def library_management_screen(self):
        self.add_book_label = tk.Label(self.master, text="Add Book", font=("Helvetica", 16), bg='#708090', fg='white')
        self.add_book_label.pack()
        self.add_book_entry = tk.Entry(self.master, font=("Helvetica", 12))
        self.add_book_entry.pack()
        self.add_book_button = tk.Button(self.master, text="Add Book", command=self.add_book, font=("Helvetica", 12))
        self.add_book_button.pack()
        self.remove_book_label = tk.Label(self.master, text="Remove Book", font=("Helvetica", 16), bg='#708090', fg='white')
        self.remove_book_label.pack()
        self.remove_book_entry = tk.Entry(self.master, font=("Helvetica", 12))
        self.remove_book_entry.pack()
        self.remove_book_button = tk.Button(self.master, text="Remove Book", command=self.remove_book, font=("Helvetica", 12))
        self.remove_book_button.pack()
        self.issue_book_label = tk.Label(self.master, text="Issue Book", font=("Helvetica", 16), bg='#708090', fg='white')
        self.issue_book_label.pack()
        self.issue_book_entry = tk.Entry(self.master, font=("Helvetica", 12))
        self.issue_book_entry.pack()
        self.issue_book_button = tk.Button(self.master, text="Issue Book", command=self.issue_book, font=("Helvetica", 12))
        self.issue_book_button.pack()
        self.view_books_button = tk.Button(self.master, text="View Books", command=self.view_books, font=("Helvetica", 12))
        self.view_books_button.pack()

    def add_book(self):
        book_title = self.add_book_entry.get()
        query = "INSERT INTO books (title) VALUES (%s)"
        try:
            self.cursor.execute(query, (book_title,))
            self.connection.commit()
            messagebox.showinfo("Success", "Book added successfully")
        except Error as e:
            messagebox.showerror("Error", f"Error adding book: {e}")
        self.add_book_entry.delete(0, tk.END)

    def remove_book(self):
        book_title = self.remove_book_entry.get()
        query = "SELECT id FROM books WHERE title = %s"
        self.cursor.execute(query, (book_title,))
        result = self.cursor.fetchone()

        if result:
            book_id = result[0]
            delete_query = "DELETE FROM books WHERE id = %s"
            self.cursor.execute(delete_query, (book_id,))
            self.connection.commit()
            messagebox.showinfo("Success", "Book removed successfully")
        else:
            messagebox.showerror("Error", "Book not found")
        self.remove_book_entry.delete(0, tk.END)

    def issue_book(self):
        book_title = self.issue_book_entry.get()
        query = "SELECT id FROM books WHERE title = %s AND available = TRUE"
        self.cursor.execute(query, (book_title,))
        result = self.cursor.fetchone()

        if result:
            book_id = result[0]
            # Mark the book as lent out (update availability)
            update_query = "UPDATE books SET available = FALSE WHERE id = %s"
            self.cursor.execute(update_query, (book_id,))

            # Add to lent_books table
            issue_query = "INSERT INTO lent_books (book_id, borrower_name, date_issued) VALUES (%s, %s, NOW())"
            self.cursor.execute(issue_query, (book_id, self.username))

            self.connection.commit()
            messagebox.showinfo("Success", "Book issued successfully")
        else:
            messagebox.showerror("Error", "Book not found or already lent")
        self.issue_book_entry.delete(0, tk.END)

    def view_books(self):
        query = "SELECT title FROM books WHERE available = TRUE"
        self.cursor.execute(query)
        books = self.cursor.fetchall()
        message = "\n".join([book[0] for book in books])
        messagebox.showinfo("Books", message)

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryManagement(root)
    root.mainloop()
