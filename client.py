#a
import socket
import threading
from config import IP, PORT, BUFFER_SIZE
from protocol import extract_messages



client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((IP, PORT))




def receive():
	buffer = b''
	
	while True:
		response = client.recv(BUFFER_SIZE)
		if not response:
			print("отключение!!")
			client.close()
			break
		buffer += response
		messages, buffer = extract_messages(buffer)
		for message in messages:
			print(message.decode())

client_thread = threading.Thread(target=receive)
client_thread.start()


while True:
	message = input('#> ')
	client.sendall((message + '\n').encode())
	if message == '/exit':
		client.close()
		break
client.close()
