import tkinter as tk

fenster = tk.Tk()
fenster.title("Mein Dashboard Test")
fenster.geometry("300x200")

label = tk.Label(fenster, text="Tkinter funktioniert!")
label.pack(pady=20)

fenster.mainloop()