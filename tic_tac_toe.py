import socket
import random

def make_move(board, space, player):
    board[space] = player
    return board

def check_win(board):
    equiv = lambda x, y, z: x == y == z
    for i in range(3):
        if equiv(*board[3*i:3*(i+1)]) or equiv(board[0+i], board[3+i], board[6+i]):
            return True
    if equiv(board[0], board[4], board[8]) or equiv(board[2], board[4], board[6]):
        return True
    return False

def print_board(board):
    for i in range(3):
        print(" {0} | {1} | {2} ".format(*board[3*i: 3*(i+1)]))
        if i != 2:
            print("---|---|---")
    return

def valid_move(board, move):
    spaces = set(range(9))
    if move not in set(map(str, spaces)):
        return False
    space = int(move)
    if space not in spaces:
        return False
    if board[space] not in map(str, spaces):
        return False
    return True

game_board = list(map(str, range(9)))

def start_game():
    role = input("Do you want to host or join? (host/join): ").strip().lower()
    my_name = input("Enter your name: ").strip()
    if role == "host":
        host_game(my_name)
    elif role == "join":
        join_game(my_name)
    else:
        print("Invalid choice. Restart the program.")

def host_game(my_name):
    port = int(input("Enter the port to host on: "))
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('', port))
    server_socket.listen(1)
    print("Waiting for another player to join...")
    conn, addr = server_socket.accept()
    print("Player connected.")
    conn.send(my_name.encode())
    opponent_name = conn.recv(1024).decode()
    print(f"Connected with {opponent_name}.")
    my_char = input("Choose your character: ")[0]
    opponent_char = input(f"{opponent_name}'s character: ")[0]
    player_chars = [my_char, opponent_char]
    play_game(conn, game_board, player_chars, my_name, opponent_name, is_host=True)

def join_game(my_name):
    host_ip = input("Enter the host IP: ")
    port = int(input("Enter the host port: "))
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host_ip, port))
    opponent_name = client_socket.recv(1024).decode()
    client_socket.send(my_name.encode())
    print(f"Connected with {opponent_name}.")
    opponent_char = input(f"{opponent_name}'s character: ")[0]
    my_char = input("Choose your character: ")[0]
    player_chars = [opponent_char, my_char]
    play_game(client_socket, game_board, player_chars, opponent_name, my_name, is_host=False)

def play_game(sock, board, chars, host_name, client_name, is_host):
    players = [host_name, client_name]
    turn = 0
    move_counter = 0
    game_over = False

    while not game_over:
        print_board(board)

        if turn == 0:
            if is_host:
                move = input(f"{players[turn]} ({chars[turn]}), enter your move (0-8): ")
                sock.send(move.encode())
                while not valid_move(board, move):
                    print(f"Invalid move: {move}. Try again.")
                    move = input(f"{players[turn]} ({chars[turn]}), enter your move (0-8): ")
                    sock.send(move.encode())
                board = make_move(board, int(move), chars[turn])
                move_counter += 1
                if check_win(board):
                    winner_message = f"{players[turn]} wins! GG"
                    print(winner_message)
                    sock.send(winner_message.encode())
                    game_over = True
            else:
                move = sock.recv(1024).decode()
                print(f"{players[turn]} ({chars[turn]}) chose: {move}")
                while not valid_move(board, move):
                    print(f"Invalid move received: {move}")
                    move = sock.recv(1024).decode()
                    print(f"{players[turn]} ({chars[turn]}) chose: {move}")
                board = make_move(board, int(move), chars[turn])
                move_counter += 1
                if check_win(board):
                    winner_message = f"{players[turn]} wins! GG"
                    print(winner_message)
                    game_over = True

            turn = 1

        else:
            if not is_host:
                move = input(f"{players[turn]} ({chars[turn]}), enter your move (0-8): ")
                sock.send(move.encode())
                while not valid_move(board, move):
                    print(f"Invalid move: {move}. Try again.")
                    move = input(f"{players[turn]} ({chars[turn]}), enter your move (0-8): ")
                    sock.send(move.encode())
                board = make_move(board, int(move), chars[turn])
                move_counter += 1
                if check_win(board):
                    winner_message = f"{players[turn]} wins! GG"
                    print(winner_message)
                    sock.send(winner_message.encode())
                    game_over = True
            else:
                move = sock.recv(1024).decode()
                print(f"{players[turn]} ({chars[turn]}) chose: {move}")
                while not valid_move(board, move):
                    print(f"Invalid move received: {move}")
                    move = sock.recv(1024).decode()
                    print(f"{players[turn]} ({chars[turn]}) chose: {move}")
                board = make_move(board, int(move), chars[turn])
                move_counter += 1
                if check_win(board):
                    winner_message = f"{players[turn]} wins! GG"
                    print(winner_message)
                    game_over = True

            turn = 0

        if move_counter == 9 and not check_win(board):
            print("It's a draw! GG")
            sock.send("Draw! GG".encode())
            game_over = True

if __name__ == "__main__":
    start_game()