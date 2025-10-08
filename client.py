import socket
import select
import sys

# Color codes for better visibility
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

if len(sys.argv) != 3:
    print(f"{YELLOW}Usage:{RESET} python3 client.py <IP> <PORT>")
    sys.exit()

IP_address = str(sys.argv[1])
Port = int(sys.argv[2])

try:
    server.connect((IP_address, Port))
    print(f"{GREEN}✅ Connected to server!{RESET}\n")
except:
    print(f"{RED}❌ Could not connect to server.{RESET}")
    sys.exit()

buzzer_pressed = False

while True:
    sockets_list = [sys.stdin, server]
    read_sockets, _, _ = select.select(sockets_list, [], [])

    for socks in read_sockets:
        if socks == server:
            message = socks.recv(2048).decode()
            if not message:
                print(f"{RED}Disconnected from server.{RESET}")
                sys.exit()
            print(message)
            
            # Reset buzzer flag when new question arrives (contains "Question:")
            if "Question:" in message:
                buzzer_pressed = False
                print(f"{YELLOW}💡 Press ENTER to buzz in!{RESET}")
        else:
            message = sys.stdin.readline().strip()
            
            # If buzzer not pressed yet and user just hits enter (empty message)
            if not buzzer_pressed and message == "":
                server.send("BUZZER".encode())
                buzzer_pressed = True
                print(f"{CYAN}🔔 You pressed the buzzer!{RESET}")
            # If buzzer already pressed, send the answer
            elif buzzer_pressed and message != "":
                server.send(message.encode())
                print(f"{CYAN}📤 Answer sent: {message}{RESET}")
            # If they type something before buzzing
            elif not buzzer_pressed and message != "":
                print(f"{YELLOW}⚠️ Press ENTER first to buzz in!{RESET}")