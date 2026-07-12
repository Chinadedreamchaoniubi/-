import tkinter as tk
from tkinter import messagebox


def show_window():
    root = tk.Tk()
    root.title("提示")
    root.resizable(False, False)
    root.geometry("260x120")
    root.eval('tk::PlaceWindow . center')

    label = tk.Label(root, text="塞班", font=(None, 14))
    label.pack(pady=(20, 10))

    def on_yes():
        root.destroy()

    def on_no():
        label.config(text="我是塞班")

    def on_close():
        root.destroy()
        messagebox.showinfo("提示", "你以为我不知道")
        show_window()

    button_frame = tk.Frame(root)
    button_frame.pack(pady=5)

    yes_button = tk.Button(button_frame, text="我是塞班", width=10, command=on_yes)
    yes_button.pack(side="left", padx=5)

    no_button = tk.Button(button_frame, text="我不是塞班", width=10, command=on_no)
    no_button.pack(side="left", padx=5)

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


show_window()