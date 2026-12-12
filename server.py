#a
import socket
import threading
from config import IP, PORT, BUFFER_SIZE
from protocol import extract_messages


# словарь и защита
clients = {}
lock = threading.Lock()



# основная функция
def main():
	server = None
	# обработчики
	try:
		server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
		server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
		server.bind((IP, PORT))
		server.listen(5)
		print(f'listen: {IP} {PORT}')


		while True:
			client, address = server.accept()
			print(f'accepted: {address[0]}, {address[1]}')
			th = threading.Thread(target=handle_client, args=(client, ))
			th.start()


	except OSError as error:
		print(f"ошибка подключения: {error}")
	except KeyboardInterrupt:
		print('\nвыход с ctrl+c')
	finally:
		if server is not None:
			server.close()
			print('сервер закрыт')




# рассылка всем пользователям
def broadcast(username, message, Connection_client):
	with lock:
		recipients = list(clients.keys())
				
	formatted_message = f'{username}: {message.decode()}\n'

	for recipient in recipients:
		if recipient != Connection_client:
			try:
				recipient.sendall(formatted_message.encode())
			except OSError as error:
				with lock:
					client_name = clients.get(recipient)
				print(f'у пользователя: {client_name} разорвано соединение\n')
				print(f"Ошибка: {error}\n")


# удаление клиента
def remove_client(Connection_client, username):
	with lock:
		clients.pop(Connection_client, None)
	print(f'пользователь: {username} отключился')

# обработчик команд
def handle_command(Connection_client, username, message):
	if message == b'/users':
		with lock:
			users = '\n'.join(clients.values())
		Connection_client.sendall(f'users: \n{users}\n'.encode())
		return True
	else:
		return False


# обработчик клиентов
def handle_client(client_socket):
	username = None
	registered = False
	disconnect = False
	buffer = b''


	try:
		with client_socket as Connection_client:
			# приветствие
			Connection_client.sendall('\nConnected to server\n\n'.encode('utf-8'))
			

			# регистрация имени
			Connection_client.sendall('введите свое имя: \n'.encode('utf-8'))


			username_buffer = b''
			while True:
				data = Connection_client.recv(1024)

				if not data:
					return

				username_buffer += data
				messages, username_buffer = extract_messages(username_buffer)

				if messages:
					username = messages[0].decode().strip()
			
					valid = validate_username(Connection_client, username)
					if valid:
						with lock:
							yes_unique = unique(username)
							
							if not yes_unique:
								clients[Connection_client] = username
								registered = True

							if yes_unique:
								Connection_client.sendall('попробуй еще раз, имя не уникальное\n'.encode())
								continue

							break
							
					else:
						Connection_client.sendall(f'попробуй еще раз:\n'.encode())
						continue


					buffer = b''.join(message + b'\n' for message in messages[1:]) + username_buffer
					break

			
			with lock:
				clients[Connection_client] = username
				registered = True
				print(f'guests: ', len(clients))
				print(f'guest: {username}')


			while True:
				data = Connection_client.recv(BUFFER_SIZE)
				if not data:
					break

				buffer += data
				messages, buffer = extract_messages(buffer)
				
				for message in messages:
					print(f'{username}: {message.decode()}')
					if message == b'/exit':
						disconnect = True
						break
					elif handle_command(Connection_client, username, message):
						continue
					else:
						broadcast(username, message, Connection_client)


				if disconnect:
					break


	finally:
		if registered:
			remove_client(client_socket, username)


def validate_username(Connection_client, username):
	if len(username) < 3 or len(username) > 20 or not all(char.isascii() and (char.isalnum() or char == '_') for char in username):
		Connection_client.sendall(f'Пожалуйста, введите имя не меньше 3 и не больше 20\n'.encode())
		Connection_client.sendall(f'так же используйте латиницу разрешены символы \"_\"\n'.encode())
		return False
	return True

def unique(username):
	if username in clients.values():
		return True

	return False



if __name__ == '__main__':
	main()
