import tkinter as tk

fenster = tk.Tk()
fenster.title("Kreisdiagramm Test")
fenster.geometry("300x300")

canvas = tk.Canvas(fenster, width=200, height=200, bg="white")
canvas.pack(pady=20)

# Hintergrundkreis (grau)
canvas.create_arc(50, 50, 150, 150, start=0, extent=360, 
                  fill="#cccccc", outline="")

# Fortschrittskreis (blau) - 80% von 360 Grad = 288 Grad
canvas.create_arc(50, 50, 150, 150, start=90, extent=-288, 
                  fill="#185FA5", outline="")

# Weißer Kreis in der Mitte für den Donut-Effekt
canvas.create_oval(75, 75, 125, 125, fill="white", outline="")

# Text in der Mitte
canvas.create_text(100, 100, text="16/20h", font=("Arial", 10, "bold"))

fenster.mainloop()