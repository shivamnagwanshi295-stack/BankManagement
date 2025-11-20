# bank_app.py
import streamlit as st
import json
from pathlib import Path
import random
import string

# ====================== CONFIG ======================
# Fix typo in filename
DATABASE = "database.json"

# ====================== DATA FUNCTIONS ======================
def load_data():
    if Path(DATABASE).exists():
        try:
            with open(DATABASE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_data(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)

def generate_account_no():
    letters = random.choices(string.ascii_uppercase, k=5)
    digits = random.choices(string.digits, k=4)
    chars = letters + digits
    random.shuffle(chars)
    return "".join(chars)

# Load data into session state
if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

# ====================== SIDEBAR MENU ======================
st.sidebar.title("🏦 MyBank")
st.sidebar.markdown("### Navigation")
option = st.sidebar.radio("Go to", [
    "Home",
    "Create Account",
    "Deposit Money",
    "Withdraw Money",
    "View Details",
    "Update Details",
    "Delete Account"
])

# ====================== MAIN APP ======================
if option == "Home":
    st.title("🏦 Welcome to MyBank")
    st.markdown("""
    A simple, secure, and fast banking system built just for you.
    
    **Features:**
    - Create Account Instantly
    - Deposit & Withdraw (up to ₹10,000 per transaction)
    - Update Profile
    - Secure PIN Protection
    """)
    st.info(f"Total Accounts: **{len(data)}**")

# ====================== CREATE ACCOUNT ======================
elif option == "Create Account":
    st.header("🆕 Create New Account")
    
    with st.form("create_account_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name *")
            phone = st.text_input("Phone Number *", max_chars=10, placeholder="10 digits only")
        with col2:
            email = st.text_input("Email *")
            pin = st.text_input("Set 4-digit PIN *", type="password", max_chars=4)
        
        submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")
        
        if submitted:
            if not all([name, email, phone, pin]):
                st.error("⚠️ All fields are required!")
            elif not phone.isdigit() or len(phone) != 10:
                st.error("⚠️ Phone must be exactly 10 digits")
            elif not pin.isdigit() or len(pin) != 4:
                st.error("⚠️ PIN must be exactly 4 digits")
            else:
                acc_no = generate_account_no()
                new_acc = {
                    "name": name.strip(),
                    "email": email.strip().lower(),
                    "phone no.": int(phone),
                    "pin": int(pin),
                    "Account no.": acc_no,
                    "Balance": 0
                }
                data.append(new_acc)
                save_data(data)
                st.session_state.data = data
                
                st.success("Account Created Successfully! 🎉")
                st.balloons()
                st.code(f"Account Number: {acc_no}\nPIN: {pin}", language=None)
                st.warning("Save your Account Number & PIN securely! You will need them to log in.")

# ====================== DEPOSIT ======================
elif option == "Deposit Money":
    st.header("💰 Deposit Money")
    
    with st.form("deposit_form"):
        acc_no = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        amount = st.number_input("Amount (₹)", min_value=1, max_value=10000, step=100)
        
        submit = st.form_submit_button("Deposit Now", use_container_width=True, type="primary")
        
        if submit:
            user = next((u for u in data if u["Account no."] == acc_no and u["pin"] == int(pin or 0)), None)
            if not user:
                st.error("Invalid Account Number or PIN")
            elif amount > 10000:
                st.error("Maximum deposit limit is ₹10,000")
            else:
                user["Balance"] += amount
                save_data(data)
                st.success(f"₹{amount:,} Deposited Successfully!")
                st.metric("New Balance", f"₹{user['Balance']:,}")

# ====================== WITHDRAW ======================
elif option == "Withdraw Money":
    st.header("💸 Withdraw Money")
    
    with st.form("withdraw_form"):
        acc_no = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        amount = st.number_input("Amount (₹)", min_value=1, max_value=10000, step=100)
        
        submit = st.form_submit_button("Withdraw Now", use_container_width=True, type="primary")
        
        if submit:
            user = next((u for u in data if u["Account no."] == acc_no and u["pin"] == int(pin or 0)), None)
            if not user:
                st.error("Invalid Account Number or PIN")
            elif amount > user["Balance"]:
                st.error(f"Insufficient Balance! Available: ₹{user['Balance']:,}")
            elif amount > 10000:
                st.error("Maximum withdrawal limit is ₹10,000")
            else:
                user["Balance"] -= amount
                save_data(data)
                st.success(f"₹{amount:,} Withdrawn Successfully!")
                st.metric("Remaining Balance", f"₹{user['Balance']:,}")

# ====================== VIEW DETAILS ======================
elif option == "View Details":
    st.header("📄 Account Details")
    
    acc_no = st.text_input("Enter Account Number")
    pin = st.text_input("Enter PIN", type="password", max_chars=4)
    
    if st.button("Show Details", use_container_width=True, type="primary"):
        user = next((u for u in data if u["Account no."] == acc_no and u["pin"] == int(pin or 0)), None)
        if not user:
            st.error("Account not found or wrong PIN")
        else:
            st.success("Account Found!")
            st.write("### Your Information")
            info = {
                "Name": user["name"],
                "Email": user["email"],
                "Phone": user["phone no."],
                "Account No.": user["Account no."],
                "Balance": f"₹{user['Balance']:,}",
                "PIN": "**** (hidden)"
            }
            for key, val in info.items():
                st.write(f"**{key}:** {val}")

# ====================== UPDATE DETAILS ======================
elif option == "Update Details":
    st.header("✏️ Update Account Details")
    
    acc_no = st.text_input("Account Number (for verification)")
    pin = st.text_input("Current PIN", type="password")
    
    if st.button("Verify & Proceed"):
        user = next((u for u in data if u["Account no."] == acc_no and u["pin"] == int(pin or 0)), None)
        if not user:
            st.error("Invalid credentials")
        else:
            st.success("Verified! Update fields below (leave blank to keep current)")
            
            with st.form("update_form"):
                new_name = st.text_input("Name", value=user["name"])
                new_email = st.text_input("Email", value=user["email"])
                new_phone = st.text_input("Phone Number", value=str(user["phone no."]))
                new_pin = st.text_input("New PIN (4 digits)", type="password", placeholder="Leave blank to keep old")
                
                update_btn = st.form_submit_button("Update Details", type="primary")
                
                if update_btn:
                    if new_phone and (len(new_phone) != 10 or not new_phone.isdigit()):
                        st.error("Phone must be 10 digits")
                    elif new_pin and (len(new_pin) != 4 or not new_pin.isdigit()):
                        st.error("New PIN must be 4 digits")
                    else:
                        user["name"] = new_name or user["name"]
                        user["email"] = new_email or user["email"]
                        if new_phone:
                            user["phone no."] = int(new_phone)
                        if new_pin:
                            user["pin"] = int(new_pin)
                        
                        save_data(data)
                        st.success("Details Updated Successfully! 🎉")
                        st.balloons()

# ====================== DELETE ACCOUNT ======================
elif option == "Delete Account":
    st.header("🗑️ Delete Account")
    st.warning("This action is permanent and cannot be undone!")
    
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    confirm = st.checkbox("I understand this cannot be undone")
    
    if st.button("Delete Permanently", type="secondary", disabled=not confirm):
        user = next((u for u in data if u["Account no."] == acc_no and u["pin"] == int(pin or 0)), None)
        if not user:
            st.error("Invalid Account Number or PIN")
        else:
            data.remove(user)
            save_data(data)
            st.error("Account Deleted Permanently")
            st.info("Thank you for banking with us.")

# ====================== FOOTER ======================
st.markdown("---")
st.caption("Made with ❤️ using Streamlit | Data saved locally in `database.json`")


