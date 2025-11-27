import tkinter as tk
from tkinter import simpledialog, messagebox
import socket
import threading
from datetime import datetime

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5555

class ClientGUI:
    def __init__(self, root):
        self.root = root # Assigns the 'root' parameter to an attribute 'self.root'
        self.root.title("Chat Room")  # Sets the title of the GUI window
        self.root.geometry("600x550") # Sets the initial size of the GUI window

        self.name = self.get_name() # Calls the 'get_name' method

        # Toggle variable for day/night mode
        self.day_night_mode = tk.BooleanVar()
        self.day_night_mode.set(True)  # Day mode initially

        # Top Frame for displaying username and date
        self.top_frame = tk.Frame(root)
        self.top_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5, anchor=tk.W)

        self.username_label = tk.Label(self.top_frame, text=f"Username: {self.name}", fg='black', font=("Helvetica", 10, "bold"))
        self.username_label.grid(row=0, column=0, sticky=tk.W)

        self.date_label = tk.Label(self.top_frame, text=f"Date: {self.get_current_date()}", fg='black', font=("Helvetica", 10))
        self.date_label.grid(row=1, column=0, sticky=tk.W)

        # Chat Frame for displaying messages
        self.chat_frame = tk.Frame(root)
        self.chat_frame.pack(pady=10, fill=tk.BOTH, expand=True)

        self.scrollbar = tk.Scrollbar(self.chat_frame)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Decreased height of the Text widget
        self.chat_box = tk.Text(self.chat_frame, height=18, width=50, yscrollcommand=self.scrollbar.set, bg='#ECE5DD', fg='black')
        self.chat_box.pack(fill=tk.BOTH, expand=True)

        self.scrollbar.config(command=self.chat_box.yview)

        # Entry Frame for message entry
        self.entry_frame = tk.Frame(root, bg="#F0F2F5")
        self.entry_frame.pack(pady=10, anchor=tk.W)

        # Increased width and height of the Entry widget to match buttons
        self.entry = tk.Entry(self.entry_frame, width=35, fg="#ECE5DD", bd=3)
        self.entry.insert(0, "Write a message...")
        self.entry.bind("<FocusIn>", self.clear_entry)
        self.entry.bind("<FocusOut>", self.restore_default)
        self.entry.grid(row=0, column=0, padx=10, ipady=10)  # Increased ipady (internal padding in the y-direction)

        # Increased size and rounded edges of the buttons
        self.send_button = tk.Button(self.entry_frame, text="Send", command=self.send_message, relief=tk.GROOVE, width=8, height=2, bd=3, borderwidth=3, bg="#FFA500", fg='white', font=("Helvetica", 10, "bold"))
        self.send_button.grid(row=0, column=1, padx=10)

        self.leave_button = tk.Button(self.entry_frame, text="Leave Chat", command=self.leave_chat, relief=tk.GROOVE, width=10, height=2, bd=3, borderwidth=3, bg="#FFA500", fg='white', font=("Helvetica", 10, "bold"))
        self.leave_button.grid(row=0, column=2, padx=10)

        # Day/Night mode toggle button
        self.mode_button = tk.Button(self.entry_frame, text="Night Mode", command=self.toggle_day_night_mode, relief=tk.GROOVE, width=10, height=2, bd=3, borderwidth=3, bg="#FFA500", fg='white', font=("Helvetica", 10, "bold"))
        self.mode_button.grid(row=0, column=3, padx=10)

        # Connection to the server
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client_socket.connect((SERVER_HOST, SERVER_PORT))
        self.client_socket.send(self.name.encode('utf-8'))

        # Start receiving messages in a separate thread
        self.receive_thread = threading.Thread(target=self.receive_messages)
        self.receive_thread.start()

    def get_name(self):
        name = simpledialog.askstring("Name", "Enter your name:", parent=self.root) #prompts the user with a dialog box to enter a string input
        return name

    def send_message(self):
        message = self.entry.get() # Retrieves the content from the entry widget (presumably where the user types messages)
        # Checks if 'message' is not empty and not the default placeholder text
        if message and message != "Write a message...":
            self.client_socket.send(message.encode('utf-8')) # Sends the message over a client socket after encoding it
            self.entry.delete(0, tk.END)  # Clears the entry widget after sending the message

    def leave_chat(self):
        self.client_socket.send('Exit the dialogue, embrace the silence.'.encode('utf-8'), foreground='red')
        self.root.destroy() #effectively closes the entire application window, ending the program's execution

    def receive_messages(self):
        while True:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')

                # Insert the message with a special tag for labels
                self.chat_box.insert(tk.END, message + '\n', 'message')

                # Tag the username and date labels separately
                self.chat_box.tag_add('username', '1.0', '1.end')
                self.chat_box.tag_config('username', foreground='black')  # Set the username label color
                self.chat_box.tag_add('date', '2.0', '2.end')
                self.chat_box.tag_config('date', foreground='black')  # Set the date label color

                self.chat_box.yview(tk.END)
            except:
                messagebox.showinfo("Error", "Connection lost!")
                self.client_socket.close()
                break

    def clear_entry(self, event):
        if self.entry.get() == "Write a message...": #checks if the content of the entry widget is equal to the placeholder text "Write a message...".
            self.entry.delete(0, tk.END) #clears the default placeholder text.
            self.entry.config(fg="black")

    def restore_default(self, event):
        if not self.entry.get(): #checks if the content of the entry widget is empty
            self.entry.insert(0, "Write a message...") #inserts the default placeholder text "Write a message..."
            self.entry.config(fg="gray")

    def get_current_date(self):
        return datetime.now().strftime("%d - %B - %Y")

    def toggle_day_night_mode(self):
        if self.day_night_mode.get():
            self.set_night_mode()
        else:
            self.set_day_mode()

    def set_night_mode(self):
        self.root.configure(bg='black')
        self.top_frame.configure(bg='black')
        self.username_label.configure(fg='white', bg='black')
        self.date_label.configure(fg='white', bg='black')
        self.chat_frame.configure(bg='white')
        self.chat_box.configure(bg='#CBC3E3', fg='black')
        self.entry_frame.configure(bg='black')
        self.entry.configure(bg='#CBC3E3', fg='black', insertbackground='white')
        self.send_button.configure(bg='#CF9FFF', fg='black')
        self.leave_button.configure(bg='#CF9FFF', fg='black')
        self.mode_button.configure(bg='#CF9FFF', fg='black')
        self.day_night_mode.set(False)
        self.mode_button.config(text="Day Mode")

    def set_day_mode(self):
        self.root.configure(bg='white')
        self.top_frame.configure(bg='white')
        self.username_label.configure(fg='black', bg='white')
        self.date_label.configure(fg='black', bg='white')
        self.chat_frame.configure(bg='white')
        self.chat_box.configure(bg='#ECE5DD', fg='black')
        self.entry_frame.configure(bg='white')
        self.entry.configure(bg='white', fg='black', insertbackground='black')
        self.send_button.configure(bg='#FFA500', fg='white')
        self.leave_button.configure(bg='#FFA500', fg='white')
        self.mode_button.configure(bg='#FFA500', fg='white')
        self.day_night_mode.set(True)
        self.mode_button.config(text="Night Mode")


if __name__ == "__main__":
    root = tk.Tk() # Creates a Tkinter root window
    client_gui = ClientGUI(root) # Instantiates the ClientGUI class with the root window as an argument
    root.mainloop() # Enters the Tkinter event loop to handle GUI events
