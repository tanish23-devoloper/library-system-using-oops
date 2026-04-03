import json
import random
import string
from pathlib import Path
from datetime import datetime

class Library:

  database = "library.json"

  data = {"books": [],"members":[]}

  if Path(database).exists():
    with open(database,"r") as f:
      content = f.read().strip()
      if content:
        data = json.loads(content)
  else:
    with open(database,"w") as f:
      json.dump(data,f,indent=4)


  def gen_id(prefix = "B"):
    random_id = ""
    for i in range(5):
      random_id += random.choice(string.ascii_uppercase + string.digits)

    return prefix + "-" + random_id
  
  @classmethod
  def save_data(cls):
    with open(cls.database,"w") as f:
      json.dump(cls.data,f,indent = 4,default=str)


  def add_book(self):
    title = input("Enter Book Title: ")
    author = input("Enter the book author: ")
    copies = int(input("How many copies: "))


    book = {
      "id" : Library.gen_id(),
      "title": title,
      "author": author,
      "Total_copies": copies,
      "available_copies":copies,
      "added_on" : datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    }
    Library.data['books'].append(book)
    Library.save_data()


  def list_books(self):
    if not Library.data['books']:
      print("sorry no books found")
      return
    for b in Library.data['books']:
      print(f"{b['id']:12} {b['title'][:24]:25} {b['author'][:19]:20} {b['author'][:19]:20} {b['Total_copies']}/{b['available_copies']:>3}")

    print()

  def add_members(self):
    name = input("Enter your name: ")
    email = input("Plzz enter your email: ")

    member = {
      "id" : Library.gen_id("M"),
      "name" : name,
      "email": email,
      "borrow": []

    }

    Library.data['members'].append(member)
    Library.save_data()

    print("Member added successfully")


  def list_members(self):
    if not Library.data('members'):
      print("Sorry No member found")
      return
    else:
      for m in Library.data['members']:
        print(f"{m['id']:12}{m['name'][:24]}{m['email'][:29]:30}")
        print('This guy has currently')
        print(f"{m['borrow']}")

    print()


  def borrow_book(self):
    member_id = input("Enter the member id ").strip()
    member = [m for m in Library.data ['members'] if m['id'] == member_id]
    if not member:
      print("No such id exists")
      return 
    member = member[0]

    book_id = input('enter the book id: ')
    books = [b for b in Library.data['books'] if b['id'] == book_id]

    if not books:
      print("Sorry no such id for book exists")
      return 
    books = books[0]

    if books['available_copies'] <= 0:
      print("Sorry no books exists")
      return 
    
    borrow_entry = {
      "book_id" : books['id'],
      "title": books['title'],
      "borrow_on" : datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


    member['borrow'].append(borrow_entry)
    books['available_copies'] -= 1
    Library.save_data()


  def return_book(self):
    member_id = input("Enter the member id ").strip()
    member = [m for m in Library.data ['members'] if m['id'] == member_id]
    if not member:
      print("No such id exists")
      return 
    else:
      member = member[0]

      if not member["borrow"]:
        print("no borrowed books")
        return
      
      print("Borrowd books")
      for i,b in enumerate(member['borrow'],start=1):
        print(f"{i}.{b['title']} ({b['book_id']})")


      try:
        choice = int(input("Enter number to return: "))
        selected = member['borrow'].pop(choice-1)

      except Exception as err:
        print("Invalid Value")

      books = [bk for bk in Library.data['books'] if bk['id'] == selected['book_id']]
      if books:
        books[0]['available_copies'] += 1

      Library.save_data()


hello = Library()

while True:

  print("="*50)
  print("Library managment System")
  print("="*50)
  print("1. Add Book")
  print("2. List Books")
  print("3. Add Members")
  print("4. List Members")
  print("5. Borrow Book")
  print("6. Return Book")
  print("0. Exit The Portal")
  print("-"*50)

  choice = input("What task you want to do ")

  if choice == "1":
    hello.add_book()

  if choice == "2":
    hello.list_books()

  if choice == "3":
    hello.add_members()

  if choice == "4":
    hello.list_members()

  if choice == "5":
    hello.borrow_book()

  if choice == "6":
    hello.return_book()

  if choice == "0":
    exit(0)
