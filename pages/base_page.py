import customtkinter as ctk
from tkinter import messagebox
from config import COLORS
from database.connection import fetch_all,execute
class BasePage(ctk.CTkFrame):
    def __init__(self,master,title,table,columns):
        super().__init__(master,fg_color=COLORS["bg"],corner_radius=0); self.table=table; self.columns=columns
        self.page_title = title  # Displayed once in the shared AppShell header.
        bar=ctk.CTkFrame(self,fg_color="transparent"); bar.pack(fill="x",padx=20,pady=(16,8))
        self.search=ctk.CTkEntry(bar,placeholder_text="Search records...",width=300); self.search.pack(side="left",padx=(0,8))
        self.search.bind("<KeyRelease>",lambda e:self.load())
        ctk.CTkButton(bar,text="Refresh",width=85,command=self.load).pack(side="left",padx=4)
        ctk.CTkButton(bar,text="+ Add Record",command=self.add_record).pack(side="right")
        self.table_frame=ctk.CTkScrollableFrame(self,fg_color="white",corner_radius=10)
        self.table_frame.pack(fill="both",expand=True,padx=20,pady=(8,18)); self.load()
    def load(self):
        try:
            self.rows=fetch_all(f"SELECT {', '.join(self.columns)} FROM {self.table} ORDER BY 1 DESC")
            term=self.search.get().strip().lower()
            if term: self.rows=[r for r in self.rows if any(term in str(r.get(c,"")).lower() for c in self.columns)]
            for w in self.table_frame.winfo_children(): w.destroy()
            if not self.rows:
                ctk.CTkLabel(self.table_frame,text="No records found.",text_color="#6C7A90").pack(pady=25); return
            head=ctk.CTkFrame(self.table_frame,fg_color="#EAF0F8"); head.pack(fill="x",padx=5,pady=5)
            for col in self.columns: ctk.CTkLabel(head,text=col.replace("_"," ").title(),width=112,font=("Segoe UI",10,"bold")).pack(side="left",padx=1,pady=8)
            ctk.CTkLabel(head,text="Actions",width=112,font=("Segoe UI",10,"bold")).pack(side="left")
            for row in self.rows:
                line=ctk.CTkFrame(self.table_frame,fg_color="white"); line.pack(fill="x",padx=5,pady=2)
                for col in self.columns: ctk.CTkLabel(line,text=str(row.get(col,""))[:20],width=112,anchor="w",font=("Segoe UI",10)).pack(side="left",padx=1,pady=7)
                ctk.CTkButton(line,text="Edit",width=48,command=lambda r=row:self.edit_record(r)).pack(side="left",padx=2)
                ctk.CTkButton(line,text="Delete",width=55,fg_color="#C7474D",command=lambda r=row:self.delete_record(r)).pack(side="left",padx=2)
        except Exception as e: messagebox.showerror("Database error",str(e))
    def form(self,title,row=None):
        win=ctk.CTkToplevel(self); win.title(title); win.geometry("520x680"); win.grab_set()
        ctk.CTkLabel(win,text=title,font=("Segoe UI",20,"bold")).pack(pady=15); entries={}
        for col in self.columns[1:]:
            ctk.CTkLabel(win,text=col.replace("_"," ").title()).pack(anchor="w",padx=35)
            ent=ctk.CTkEntry(win,width=440); ent.pack(padx=30,pady=(2,7))
            if row and row.get(col) is not None: ent.insert(0,str(row[col]))
            entries[col]=ent
        def save():
            vals=[entries[c].get().strip() or None for c in self.columns[1:]]
            try:
                if row:
                    sets=", ".join(f"{c}=%s" for c in self.columns[1:])
                    execute(f"UPDATE {self.table} SET {sets} WHERE {self.columns[0]}=%s",vals+[row[self.columns[0]]])
                else:
                    cols=", ".join(self.columns[1:]); marks=", ".join(["%s"]*(len(self.columns)-1))
                    execute(f"INSERT INTO {self.table} ({cols}) VALUES ({marks})",vals)
                win.destroy(); self.load()
            except Exception as e: messagebox.showerror("Save failed",str(e),parent=win)
        ctk.CTkButton(win,text="Save",command=save).pack(pady=15)
    def add_record(self): self.form("Add "+self.table.title())
    def edit_record(self,row): self.form("Edit "+self.table.title(),row)
    def delete_record(self,row):
        if messagebox.askyesno("Confirm","Delete selected record? Foreign-key rules may block this."):
            try: execute(f"DELETE FROM {self.table} WHERE {self.columns[0]}=%s",(row[self.columns[0]],)); self.load()
            except Exception as e: messagebox.showerror("Delete failed",str(e))
