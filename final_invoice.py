from tkinter import *
from tkinter import messagebox, ttk
from fpdf import FPDF
import os
import subprocess
import platform
from datetime import datetime

root = Tk()
root.title("Invoice & Billing Generator")
root.geometry("1000x700")

# Variables
company_name_var = StringVar()
company_address_var = StringVar()
to_name_var = StringVar()
to_company_var = StringVar()
to_address_var = StringVar()
ship_name_var = StringVar()
ship_company_var = StringVar()
ship_address_var = StringVar()
desc_var = StringVar()
quantity_var = StringVar()
rate_var = StringVar()
amount_var = StringVar()
gst_var = StringVar()
total_var = StringVar()

# Invoice number
if not os.path.exists("invoices"):
    os.makedirs("invoices")

def get_invoice_number():
    return f"INV{len(os.listdir('invoices')) + 1:04d}"

invoice_number_var = StringVar(value=get_invoice_number())
date_var = StringVar(value=datetime.now().strftime('%d-%m-%Y'))

# Utility functions
def calculate_amount():
    try:
        qty = float(quantity_var.get())
        rate = float(rate_var.get())
        amount = qty * rate
        amount_var.set(f"{amount:.2f}")
    except ValueError:
        amount_var.set("")

def calculate_total_with_gst():
    try:
        amount = sum(float(item_tree.set(child, "Amount")) for child in item_tree.get_children())
        gst = float(gst_var.get())
        total = amount + (amount * gst / 100)
        total_var.set(f"{total:.2f}")
    except ValueError:
        total_var.set("")

def live_update(*args):
    calculate_amount()
    calculate_total_with_gst()

def add_item():
    desc = entry_desc.get()
    qty = entry_quantity.get()
    rate = entry_rate.get()
    if desc and qty and rate:
        try:
            amt = float(qty) * float(rate)
            item_tree.insert("", "end", values=(desc, qty, rate, f"{amt:.2f}"))
            entry_desc.delete(0, END)
            entry_quantity.delete(0, END)
            entry_rate.delete(0, END)
            calculate_total_with_gst()
        except ValueError:
            messagebox.showerror("Invalid", "Please enter valid numbers for qty and rate.")
    else:
        messagebox.showerror("Missing", "Please fill all item fields.")

def delete_item():
    selected = item_tree.selection()
    for item in selected:
        item_tree.delete(item)
    calculate_total_with_gst()

def generate_invoice():
    # Required fields
    required_fields = {
        "Company Name": company_name_var.get(),
        "Company Address": company_address_var.get(),
        "Recipient Name": to_name_var.get(),
        "Recipient Company": to_company_var.get(),
        "Recipient Address": to_address_var.get(),
        "Shipping Name": ship_name_var.get(),
        "Shipping Company": ship_company_var.get(),
        "Shipping Address": ship_address_var.get(),
        "GST": gst_var.get()
    }

    # Check if any field is empty
    for field, value in required_fields.items():
        if not value.strip():
            messagebox.showerror("Missing Field", f"Please enter {field}.")
            return

    # Also check if there are items in the Treeview
    if not item_tree.get_children():
        messagebox.showerror("No Items", "Please add at least one item to the invoice.")
        return

    # If everything is filled → generate invoice
    invoice_number = get_invoice_number()
    filename = f"invoices/{invoice_number}.pdf"
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Header
    pdf.cell(200, 10, txt="INVOICE", ln=True, align="R")
    pdf.cell(200, 10, txt=f"Invoice No: {invoice_number}", ln=True, align="R")
    pdf.cell(200, 10, txt=f"Date: {date_var.get()}", ln=True, align="R")

    pdf.ln(10)

    # From Address
    pdf.cell(100, 10, txt="FROM:", ln=True)
    pdf.multi_cell(100, 10, txt=f"{company_name_var.get()}\n{company_address_var.get()}")

    pdf.ln(5)

    # To Address
    pdf.cell(100, 10, txt="TO:", ln=True)
    pdf.multi_cell(100, 10, txt=f"{to_name_var.get()}\n{to_company_var.get()}\n{to_address_var.get()}")

    pdf.ln(5)

    # Shipping Address
    pdf.cell(100, 10, txt="SHIP TO:", ln=True)
    pdf.multi_cell(100, 10, txt=f"{ship_name_var.get()}\n{ship_company_var.get()}\n{ship_address_var.get()}")

    pdf.ln(10)

    # Table header
    pdf.cell(50, 10, txt="Description", border=1)
    pdf.cell(30, 10, txt="Qty", border=1)
    pdf.cell(30, 10, txt="Rate", border=1)
    pdf.cell(30, 10, txt="Amount", border=1, ln=True)

    # Table rows
    for child in item_tree.get_children():
        desc, qty, rate, amt = item_tree.item(child)['values']
        pdf.cell(50, 10, txt=str(desc), border=1)
        pdf.cell(30, 10, txt=str(qty), border=1)
        pdf.cell(30, 10, txt=str(rate), border=1)
        pdf.cell(30, 10, txt=str(amt), border=1, ln=True)

    pdf.ln(10)
    pdf.cell(200, 10, txt=f"GST: {gst_var.get()}%", ln=True)
    pdf.cell(200, 10, txt=f"Total Amount: Rs. {total_var.get()}", ln=True)

    pdf.output(filename)
    messagebox.showinfo("Success", f"Invoice saved as {filename}")


def clear_form():
    for var in [company_name_var, company_address_var, to_name_var, to_company_var, to_address_var,
                ship_name_var, ship_company_var, ship_address_var, desc_var, quantity_var, rate_var,
                amount_var, gst_var, total_var]:
        var.set("")
    for item in item_tree.get_children():
        item_tree.delete(item)

def open_invoice_folder():
    folder_path = os.path.abspath("invoices")
    if platform.system() == "Windows":
        os.startfile(folder_path)
    elif platform.system() == "Darwin":
        subprocess.Popen(["open", folder_path])
    else:
        subprocess.Popen(["xdg-open", folder_path])

def exit_app():
    root.destroy()

# Live calculation binding
quantity_var.trace_add('write', live_update)
rate_var.trace_add('write', live_update)
gst_var.trace_add('write', live_update)

# Layout frames
top_frame = Frame(root)
top_frame.pack(pady=5)
Label(top_frame, textvariable=invoice_number_var, font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10)
Label(top_frame, textvariable=date_var, font=("Arial", 10)).grid(row=0, column=1, padx=10)

main_frame = Frame(root)
main_frame.pack()

# From Address Frame
from_frame = LabelFrame(main_frame, text="From (Company) Info", padx=10, pady=10)
from_frame.grid(row=0, column=0, padx=10, sticky="nsew")
Label(from_frame, text="Company Name:").grid(row=0, column=0, sticky=W)
Entry(from_frame, textvariable=company_name_var, width=30).grid(row=0, column=1)
Label(from_frame, text="Company Address:").grid(row=1, column=0, sticky=W)
Entry(from_frame, textvariable=company_address_var, width=30).grid(row=1, column=1)

# To Address Frame
to_frame = LabelFrame(main_frame, text="To (Recipient) Info", padx=10, pady=10)
to_frame.grid(row=0, column=1, padx=10, sticky="nsew")
Label(to_frame, text="Recipient Name:").grid(row=0, column=0, sticky=W)
Entry(to_frame, textvariable=to_name_var, width=30).grid(row=0, column=1)
Label(to_frame, text="Recipient Company:").grid(row=1, column=0, sticky=W)
Entry(to_frame, textvariable=to_company_var, width=30).grid(row=1, column=1)
Label(to_frame, text="Recipient Address:").grid(row=2, column=0, sticky=W)
Entry(to_frame, textvariable=to_address_var, width=30).grid(row=2, column=1)

# Shipping Address Frame
ship_frame = LabelFrame(main_frame, text="Shipping Info", padx=10, pady=10)
ship_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
Label(ship_frame, text="Shipping Name:").grid(row=0, column=0, sticky=W)
Entry(ship_frame, textvariable=ship_name_var, width=30).grid(row=0, column=1)
Label(ship_frame, text="Shipping Company:").grid(row=1, column=0, sticky=W)
Entry(ship_frame, textvariable=ship_company_var, width=30).grid(row=1, column=1)
Label(ship_frame, text="Shipping Address:").grid(row=2, column=0, sticky=W)
Entry(ship_frame, textvariable=ship_address_var, width=30).grid(row=2, column=1)

# Service Info Frame with Treeview
service_frame = LabelFrame(main_frame, text="Service Details", padx=10, pady=10)
service_frame.grid(row=1, column=1, padx=10)

columns = ("Description", "Quantity", "Rate", "Amount")
item_tree = ttk.Treeview(service_frame, columns=columns, show="headings", height=8)
for col in columns:
    item_tree.heading(col, text=col)
    item_tree.column(col, width=100)
item_tree.grid(row=0, column=0, columnspan=4)

# Entry fields to add items
entry_desc = Entry(service_frame, width=20)
entry_desc.grid(row=1, column=0)
entry_quantity = Entry(service_frame, width=10)
entry_quantity.grid(row=1, column=1)
entry_rate = Entry(service_frame, width=10)
entry_rate.grid(row=1, column=2)
Button(service_frame, text="Add Item", command=add_item).grid(row=1, column=3, padx=5)

# Delete item button
Button(service_frame, text="Delete Selected", command=delete_item).grid(row=2, column=3, pady=5)

# GST and Total display
Label(service_frame, text="GST (%):").grid(row=3, column=2, sticky=E)
Entry(service_frame, textvariable=gst_var, width=10).grid(row=3, column=3)
Label(service_frame, text="Total (₹):").grid(row=4, column=2, sticky=E)
Entry(service_frame, textvariable=total_var, width=10, state='readonly').grid(row=4, column=3)

# Buttons
button_frame = Frame(root)
button_frame.pack(pady=10)
Button(button_frame, text="Generate Invoice", bg="blue", fg="white", command=generate_invoice).grid(row=0, column=0, padx=10)
Button(button_frame, text="Clear Form", command=clear_form).grid(row=0, column=1, padx=10)
Button(button_frame, text="Exit", command=exit_app).grid(row=0, column=2, padx=10)
Button(button_frame, text="Open Invoice Folder", command=open_invoice_folder).grid(row=0, column=3, padx=10)

# Start app
root.mainloop()
