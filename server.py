import socket
import sys
import time
import random
from _thread import start_new_thread

# Color codes for better visibility
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

if len(sys.argv) != 3:
    print(f"{YELLOW}Usage:{RESET} python3 server.py <IP> <PORT>")
    sys.exit()

IP_address = str(sys.argv[1])
Port = int(sys.argv[2])

server.bind((IP_address, Port))
server.listen(100)

list_of_clients = []

Q = [
    "Which IPC mechanism allows processes to communicate via a shared memory segment?\n a. Pipes\n b. Message Queues\n c. Shared Memory\n d. Sockets",
    "Which IPC method uses a kernel-managed queue to send messages between processes?\n a. Semaphores\n b. Message Queues\n c. Signals\n d. Shared Memory",
    "Which IPC mechanism is commonly used for communication between processes on different machines?\n a. Pipes\n b. Sockets\n c. Semaphores\n d. Shared Memory",
    "What does a semaphore primarily help with in IPC?\n a. Data transmission\n b. Synchronization\n c. Process creation\n d. Memory allocation",
    "Which IPC mechanism is considered fastest for processes on the same machine?\n a. Pipes\n b. Shared Memory\n c. Message Queues\n d. Sockets",
]

A = ['c', 'b', 'b', 'b', 'b']  # Correct answers

Count = []
client = ["address", -1]
bzr = [0, 0, 0]


def clientthread(conn, addr):
    intro = f"""
{CYAN}====================================
🎮 Welcome to the Quiz Game! 🎮
====================================
Rules:
- Press ENTER to buzz in first!
- Then type your answer (a/b/c/d).
- Answer 5 questions correctly to win!
- +1 for correct answer, -1 for wrong.
===================================={RESET}
"""
    conn.send(intro.encode())

    while True:
        try:
            message = conn.recv(2048).decode().strip()
            if message:
                global bzr, client

                # Handle buzzer press
                if message == "BUZZER":
                    if bzr[0] == 0:  # No one has buzzed yet
                        client[0] = conn
                        bzr[0] = 1
                        i = list_of_clients.index(conn)
                        client[1] = i
                        print(f"{YELLOW}⚡ Player {i+1} pressed the buzzer first!{RESET}")
                        broadcast(f"\n{YELLOW}⚡ Player {i+1} pressed the buzzer first!{RESET}\n")
                        conn.send(f"{GREEN}✅ You buzzed in! Now type your answer (a/b/c/d):{RESET}\n".encode())
                    else:
                        i = list_of_clients.index(conn)
                        conn.send(f"{RED}❌ Too late! Player {client[1]+1} already buzzed in.{RESET}\n".encode())
                
                # Handle answer submission
                elif bzr[0] == 1 and conn == client[0] and message.lower() in ['a', 'b', 'c', 'd']:
                    bol = message.lower() == A[bzr[2]]
                    i = client[1]
                    if bol:
                        broadcast(f"{GREEN}✅ Player {i+1} answered correctly! +1 point.{RESET}\n")
                        Count[i] += 1
                    else:
                        broadcast(f"{RED}❌ Player {i+1} answered wrong! Correct answer: {A[bzr[2]]} | -1 point.{RESET}\n")
                        Count[i] -= 1

                    # Show current scores
                    score_msg = f"{CYAN}📊 Current Scores: "
                    for idx, score in enumerate(Count):
                        score_msg += f"Player {idx+1}: {score}  "
                    score_msg += f"{RESET}\n"
                    broadcast(score_msg)

                    # Check for win
                    if Count[i] >= 5:
                        broadcast(f"\n{GREEN}🏆 Player {i+1} WON the game with {Count[i]} points! 🏆{RESET}\n")
                        end_quiz()
                        sys.exit()

                    # Reset buzzer and next question
                    bzr[0] = 0
                    if len(Q) != 0:
                        Q.pop(bzr[2])
                        A.pop(bzr[2])
                    if len(Q) == 0:
                        end_quiz()
                    else:
                        time.sleep(2)
                        quiz()

                elif bzr[0] == 1 and conn != client[0]:
                    conn.send(f"{YELLOW}⏳ Player {client[1]+1} is answering. Wait for next question.{RESET}\n".encode())
                    
            else:
                remove(conn)
        except Exception as e:
            print(f"{RED}⚠️ Error with player: {e}{RESET}")
            remove(conn)
            break


def broadcast(message):
    """Send message to all connected clients"""
    for clients in list_of_clients:
        try:
            clients.send(message.encode())
        except:
            clients.close()
            remove(clients)


def end_quiz():
    broadcast(f"\n{CYAN}=============================\n🛑 Game Over! 🛑\n============================={RESET}\n")
    bzr[1] = 1
    i = Count.index(max(Count))
    broadcast(f"{GREEN}🏅 Player {i+1} wins with {Count[i]} points!{RESET}\n")
    for x in range(len(list_of_clients)):
        list_of_clients[x].send(f"📊 You scored {Count[x]} points.\n".encode())
    print(f"\n{GREEN}✅ Game Over. Player {i+1} won with {Count[i]} points.{RESET}")
    time.sleep(2)
    server.close()
    sys.exit()


def quiz():
    """Send next random question"""
    bzr[2] = random.randint(0, len(Q) - 1)
    question = f"\n{CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n🧠 Question: {Q[bzr[2]]}\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}\n"
    print(f"{CYAN}Sent new question to all players.{RESET}")
    for connection in list_of_clients:
        connection.send(question.encode())


def remove(connection):
    if connection in list_of_clients:
        i = list_of_clients.index(connection)
        list_of_clients.remove(connection)
        print(f"{RED}⚠️ Player {i+1} disconnected.{RESET}")
        broadcast(f"{RED}⚠️ Player {i+1} has left the game.{RESET}\n")


print(f"{CYAN}Server started... Waiting for players to join...{RESET}\n")

while True:
    conn, addr = server.accept()
    list_of_clients.append(conn)
    Count.append(0)
    player_no = len(list_of_clients)
    print(f"{GREEN}✅ Player {player_no} connected from {addr[0]}{RESET}")
    broadcast(f"{GREEN}✅ Player {player_no} has joined the game!{RESET}\n")

    start_new_thread(clientthread, (conn, addr))

    # Start quiz automatically when 3 players join
    if len(list_of_clients) == 3:
        print(f"{CYAN}\n🎮 All 3 players connected! Starting the quiz...{RESET}")
        broadcast(f"\n{CYAN}🎯 The quiz is starting now! Get ready!{RESET}\n")
        time.sleep(2)
        quiz()

conn.close()
server.close()