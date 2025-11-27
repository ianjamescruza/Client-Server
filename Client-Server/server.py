import socket
import threading # Importing the threading module

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5555

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((SERVER_HOST, SERVER_PORT))
server_socket.listen()

clients = {}


def broadcast(message, sender_name=None): # Defines a function named 'broadcast' that takes two parameters: message and sender_name (with a default value of None).
    if sender_name: # Checks if sender_name exists
        formatted_message = f"{sender_name}: {message}" # Formats the message with sender's name
    else:
        formatted_message = f"Server: {message}" # Formats the message as from the server

    for client, name in clients.items(): # Iterates through clients and their names
        if client != sender_name: # Checks if the client is not the sender
            try:
                client.send(formatted_message.encode('utf-8'))  # Sends the formatted message to the client
            except:    # Sends the formatted message to the client
                remove(client) # Removes the client


def remove(client):
    if client in clients: # Checks if the client exists in the 'clients' dictionary
        name = clients.pop(client, None) # Removes the client from the 'clients' dictionary and gets the associated name
        if name:   # Checks if a name was associated with the client
            broadcast(f'{name} has left the chat.', None) # Sends a broadcast message that the client has left

        client.close() # Closes the connection with the client


def handle_client(client, name):
    try:
        clients[client] = name # Associates the client object with a name in the 'clients' dictionary
        broadcast(f'{name} has joined the chat.', None) # Broadcasts a message that the client has joined

        while True:  # Loop to continuously receive and handle messages from the client
            message = client.recv(1024).decode('utf-8') # Receives a message from the client
            if not message: # If an empty message is received
                remove(client) # Removes the client
                break  # Breaks out of the loop
            broadcast(message, name) # Broadcasts the received message to all clients


    except: # Handles exceptions
        remove(client) # Removes the client in case of an exception


def accept_clients():
    while True: # Infinite loop to continuously accept client connections
        client, address = server_socket.accept() # Accepts a client connection and gets its details
        print(f'Connection established from {address}') # Prints the information about the connection

        name = client.recv(1024).decode('utf-8') # Receives the client's name sent by the client
 # Creates a new thread for each client connection, passing the client object and its name
        thread = threading.Thread(target=handle_client, args=(client, name))
        thread.start() # Starts the thread to handle the client


if __name__ == "__main__": #checks whether the script is being run directly as the main program.
    print("Ready to chat! Our server is tuned in and excited to be your communication hub...")
    accept_clients()
