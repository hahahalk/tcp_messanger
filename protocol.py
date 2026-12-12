#message farming
def extract_messages(buffer):
	messages = []

	while b'\n' in buffer:
		position = buffer.index(b'\n')

		messages.append(buffer[:position])
		buffer = buffer[position + 1:]

	return messages, buffer