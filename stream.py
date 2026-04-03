import streamlit as st
import json
import random
import string
from pathlib import Path
from datetime import datetime
import pandas as pd


st.set_page_config(
    page_title="Library Management System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: 700;
    }
    .book-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        margin-bottom: 10px;
    }
    .member-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        margin-bottom: 10px;
    }
    h1 {
        color: #1e3a8a;
        font-weight: 800;
    }
    h2, h3 {
        color: #374151;
    }
    </style>
""", unsafe_allow_html=True)

class Library:
    database = "library.json"
    data = {"books": [], "members": []}
    
    if Path(database).exists():
        with open(database, "r") as f:
            content = f.read().strip()
            if content:
                data = json.loads(content)
    else:
        with open(database, "w") as f:
            json.dump(data, f, indent=4)
    
    @staticmethod
    def gen_id(prefix="B"):
        random_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
        return f"{prefix}-{random_id}"
    
    @classmethod
    def save_data(cls):
        with open(cls.database, "w") as f:
            json.dump(cls.data, f, indent=4, default=str)
    
    @classmethod
    def add_book(cls, title, author, copies):
        book = {
            "id": cls.gen_id(),
            "title": title,
            "author": author,
            "Total_copies": copies,
            "available_copies": copies,
            "added_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        cls.data['books'].append(book)
        cls.save_data()
        return book
    
    @classmethod
    def add_member(cls, name, email):
        member = {
            "id": cls.gen_id("M"),
            "name": name,
            "email": email,
            "borrow": []
        }
        cls.data['members'].append(member)
        cls.save_data()
        return member
    
    @classmethod
    def borrow_book(cls, member_id, book_id):
        member = next((m for m in cls.data['members'] if m['id'] == member_id), None)
        if not member:
            return False, "Member not found"
        
        book = next((b for b in cls.data['books'] if b['id'] == book_id), None)
        if not book:
            return False, "Book not found"
        
        if book['available_copies'] <= 0:
            return False, "No copies available"
        
        borrow_entry = {
            "book_id": book['id'],
            "title": book['title'],
            "borrow_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        member['borrow'].append(borrow_entry)
        book['available_copies'] -= 1
        cls.save_data()
        return True, "Book borrowed successfully"
    
    @classmethod
    def return_book(cls, member_id, book_id):
        member = next((m for m in cls.data['members'] if m['id'] == member_id), None)
        if not member:
            return False, "Member not found"
        
        borrow_entry = next((b for b in member['borrow'] if b['book_id'] == book_id), None)
        if not borrow_entry:
            return False, "This book was not borrowed by this member"
        
        member['borrow'].remove(borrow_entry)
        
        book = next((b for b in cls.data['books'] if b['id'] == book_id), None)
        if book:
            book['available_copies'] += 1
        
        cls.save_data()
        return True, "Book returned successfully"

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'Dashboard'

# Sidebar navigation
with st.sidebar:
    st.markdown("# 📚 Navigation")
    st.markdown("---")
    
    if st.button("🏠 Dashboard", use_container_width=True):
        st.session_state.page = 'Dashboard'
    if st.button("📖 Books", use_container_width=True):
        st.session_state.page = 'Books'
    if st.button("👥 Members", use_container_width=True):
        st.session_state.page = 'Members'
    if st.button("🔄 Transactions", use_container_width=True):
        st.session_state.page = 'Transactions'
    
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    st.metric("Total Books", len(Library.data['books']))
    st.metric("Total Members", len(Library.data['members']))
    total_borrowed = sum(len(m['borrow']) for m in Library.data['members'])
    st.metric("Books Borrowed", total_borrowed)

# Main content area
if st.session_state.page == 'Dashboard':
    st.title("📚 Library Management System")
    st.markdown("### Welcome to your professional library dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📚 Total Books",
            value=len(Library.data['books']),
            delta=f"{sum(b['Total_copies'] for b in Library.data['books'])} copies"
        )
    
    with col2:
        st.metric(
            label="👥 Total Members",
            value=len(Library.data['members']),
            delta="Active users"
        )
    
    with col3:
        available = sum(b['available_copies'] for b in Library.data['books'])
        st.metric(
            label="✅ Available Books",
            value=available,
            delta="Ready to borrow"
        )
    
    with col4:
        borrowed = sum(len(m['borrow']) for m in Library.data['members'])
        st.metric(
            label="📤 Borrowed Books",
            value=borrowed,
            delta="Currently out"
        )
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📖 Recent Books")
        if Library.data['books']:
            recent_books = sorted(Library.data['books'], key=lambda x: x['added_on'], reverse=True)[:5]
            for book in recent_books:
                st.markdown(f"""
                <div class="book-card">
                    <h4>{book['title']}</h4>
                    <p>by {book['author']}</p>
                    <p><strong>ID:</strong> {book['id']} | <strong>Available:</strong> {book['available_copies']}/{book['Total_copies']}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No books in the library yet")
    
    with col2:
        st.markdown("### 👥 Recent Members")
        if Library.data['members']:
            for member in Library.data['members'][-5:]:
                borrowed_count = len(member['borrow'])
                st.markdown(f"""
                <div class="member-card">
                    <h4>{member['name']}</h4>
                    <p>{member['email']}</p>
                    <p><strong>ID:</strong> {member['id']} | <strong>Borrowed:</strong> {borrowed_count} book(s)</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No members registered yet")

elif st.session_state.page == 'Books':
    st.title("📖 Book Management")
    
    tab1, tab2 = st.tabs(["📚 View Books", "➕ Add Book"])
    
    with tab1:
        st.markdown("### All Books in Library")
        if Library.data['books']:
            df = pd.DataFrame(Library.data['books'])
            df = df[['id', 'title', 'author', 'Total_copies', 'available_copies', 'added_on']]
            df.columns = ['ID', 'Title', 'Author', 'Total Copies', 'Available', 'Added On']
            
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Available": st.column_config.ProgressColumn(
                        "Available",
                        format="%d",
                        min_value=0,
                        max_value=int(df['Total Copies'].max()) if len(df) > 0 else 1,
                    ),
                }
            )
        else:
            st.info("📭 No books available. Add your first book!")
    
    with tab2:
        st.markdown("### Add New Book")
        with st.form("add_book_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                title = st.text_input("📖 Book Title", placeholder="Enter book title")
                author = st.text_input("✍️ Author Name", placeholder="Enter author name")
            
            with col2:
                copies = st.number_input("📚 Number of Copies", min_value=1, max_value=100, value=1)
            
            submitted = st.form_submit_button("➕ Add Book", use_container_width=True)
            
            if submitted:
                if title and author:
                    book = Library.add_book(title, author, copies)
                    st.success(f"✅ Book added successfully! ID: {book['id']}")
                    st.balloons()
                else:
                    st.error("⚠️ Please fill in all fields")

elif st.session_state.page == 'Members':
    st.title("👥 Member Management")
    
    tab1, tab2 = st.tabs(["📋 View Members", "➕ Add Member"])
    
    with tab1:
        st.markdown("### All Registered Members")
        if Library.data['members']:
            for member in Library.data['members']:
                with st.expander(f"👤 {member['name']} ({member['id']})"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Email:** {member['email']}")
                    with col2:
                        st.write(f"**Books Borrowed:** {len(member['borrow'])}")
                    
                    if member['borrow']:
                        st.markdown("**Currently Borrowed:**")
                        for book in member['borrow']:
                            st.write(f"- {book['title']} (ID: {book['book_id']}) - Borrowed on: {book['borrow_on']}")
                    else:
                        st.info("No books currently borrowed")
        else:
            st.info("📭 No members registered. Add your first member!")
    
    with tab2:
        st.markdown("### Register New Member")
        with st.form("add_member_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("👤 Member Name", placeholder="Enter full name")
            
            with col2:
                email = st.text_input("📧 Email Address", placeholder="member@example.com")
            
            submitted = st.form_submit_button("➕ Add Member", use_container_width=True)
            
            if submitted:
                if name and email:
                    member = Library.add_member(name, email)
                    st.success(f"✅ Member registered successfully! ID: {member['id']}")
                    st.balloons()
                else:
                    st.error("⚠️ Please fill in all fields")

elif st.session_state.page == 'Transactions':
    st.title("🔄 Book Transactions")
    
    tab1, tab2 = st.tabs(["📤 Borrow Book", "📥 Return Book"])
    
    with tab1:
        st.markdown("### Borrow a Book")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if Library.data['members']:
                member_options = {f"{m['name']} ({m['id']})": m['id'] for m in Library.data['members']}
                selected_member = st.selectbox("👤 Select Member", options=list(member_options.keys()))
                member_id = member_options[selected_member]
            else:
                st.warning("⚠️ No members available. Please add members first.")
                member_id = None
        
        with col2:
            if Library.data['books']:
                available_books = [b for b in Library.data['books'] if b['available_copies'] > 0]
                if available_books:
                    book_options = {f"{b['title']} by {b['author']} ({b['id']})": b['id'] for b in available_books}
                    selected_book = st.selectbox("📖 Select Book", options=list(book_options.keys()))
                    book_id = book_options[selected_book]
                else:
                    st.warning("⚠️ No books available for borrowing.")
                    book_id = None
            else:
                st.warning("⚠️ No books in library. Please add books first.")
                book_id = None
        
        if st.button("📤 Borrow Book", use_container_width=True):
            if member_id and book_id:
                success, message = Library.borrow_book(member_id, book_id)
                if success:
                    st.success(f"✅ {message}")
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
            else:
                st.error("⚠️ Please select both member and book")
    
    with tab2:
        st.markdown("### Return a Book")
        
        if Library.data['members']:
            member_options = {f"{m['name']} ({m['id']})": m['id'] for m in Library.data['members'] if m['borrow']}
            
            if member_options:
                selected_member = st.selectbox("👤 Select Member", options=list(member_options.keys()), key="return_member")
                member_id = member_options[selected_member]
                
                member = next((m for m in Library.data['members'] if m['id'] == member_id), None)
                
                if member and member['borrow']:
                    book_options = {f"{b['title']} ({b['book_id']})": b['book_id'] for b in member['borrow']}
                    selected_book = st.selectbox("📖 Select Book to Return", options=list(book_options.keys()))
                    book_id = book_options[selected_book]
                    
                    if st.button("📥 Return Book", use_container_width=True):
                        success, message = Library.return_book(member_id, book_id)
                        if success:
                            st.success(f"✅ {message}")
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
            else:
                st.info("📭 No members have borrowed books currently.")
        else:
            st.warning("⚠️ No members registered yet.")