import socket
import threading
import json
import time


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return '127.0.0.1'


class NetworkManager:
    def __init__(self):
        self.sock = None
        self.is_host = False
        self.is_connected = False
        self.status = 'idle'  # idle, listening, connecting, connected, error, disconnected
        self.error_msg = ''
        self.my_id = 'p1'
        self.players = {}  # {player_id: name}
        self.rivals = {}   # {player_id: state_dict}
        self.is_game_started = False
        self.running = False
        self._lock = threading.Lock()

        # Host-specific
        self.client_conns = {}  # {player_id: socket_conn}
        self.next_client_num = 2

        # Client-specific
        self.client_sock = None

    def start_host(self, port=5555):
        self.close()
        self.is_host = True
        self.my_id = 'p1'
        self.players = {'p1': 'Jugador 1 (Anfitrión)'}
        self.status = 'listening'
        self.is_connected = True
        self.running = True
        t = threading.Thread(target=self._host_listener, args=(port,), daemon=True)
        t.start()

    def _host_listener(self, port):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.sock.bind(('0.0.0.0', port))
            self.sock.listen(5)
            self.sock.settimeout(0.5)
            while self.running:
                try:
                    conn, addr = self.sock.accept()
                    conn.settimeout(0.1)
                    with self._lock:
                        p_id = f'p{self.next_client_num}'
                        p_name = f'Jugador {self.next_client_num}'
                        self.next_client_num += 1
                        self.client_conns[p_id] = conn
                        self.players[p_id] = p_name

                    # Send welcome packet to new client
                    welcome_msg = {
                        'type': 'welcome',
                        'my_id': p_id,
                        'players': self.players,
                        'is_game_started': self.is_game_started
                    }
                    self._send_to_conn(conn, welcome_msg)

                    # Broadcast updated lobby to all clients
                    self._broadcast({'type': 'lobby_update', 'players': self.players})

                    # Start receiver thread for this client
                    t = threading.Thread(target=self._host_client_receiver, args=(p_id, conn), daemon=True)
                    t.start()
                except socket.timeout:
                    continue
        except Exception as e:
            if self.running:
                self.status = 'error'
                self.error_msg = str(e)

    def _host_client_receiver(self, p_id, conn):
        buffer = ''
        while self.running and p_id in self.client_conns:
            try:
                data = conn.recv(4096).decode('utf-8')
                if not data:
                    break
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line.strip():
                        try:
                            msg = json.loads(line)
                            self._handle_host_msg(p_id, msg)
                        except Exception:
                            pass
            except socket.timeout:
                continue
            except Exception:
                break

        with self._lock:
            if p_id in self.client_conns:
                del self.client_conns[p_id]
            if p_id in self.players:
                del self.players[p_id]
            if p_id in self.rivals:
                del self.rivals[p_id]
        self._broadcast({'type': 'lobby_update', 'players': self.players})

    def _handle_host_msg(self, p_id, msg):
        m_type = msg.get('type')
        if m_type == 'state':
            state = msg.get('state', {})
            with self._lock:
                self.rivals[p_id] = state
            # Broadcast to all clients
            self._broadcast({'type': 'broadcast_states', 'sender_id': p_id, 'state': state})

    def connect(self, host_ip, port=5555):
        self.close()
        self.is_host = False
        self.status = 'connecting'
        self.running = True
        t = threading.Thread(target=self._client_worker, args=(host_ip, port), daemon=True)
        t.start()

    def _client_worker(self, host_ip, port):
        try:
            self.client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_sock.settimeout(4.0)
            self.client_sock.connect((host_ip, port))
            self.client_sock.settimeout(0.1)
            self.is_connected = True
            self.status = 'connected'
            t = threading.Thread(target=self._client_receiver, daemon=True)
            t.start()
        except Exception as e:
            self.status = 'error'
            self.error_msg = 'No se pudo conectar al anfitrión'

    def _client_receiver(self):
        buffer = ''
        while self.running and self.is_connected and self.client_sock:
            try:
                data = self.client_sock.recv(4096).decode('utf-8')
                if not data:
                    self.is_connected = False
                    self.status = 'disconnected'
                    break
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line.strip():
                        try:
                            msg = json.loads(line)
                            self._handle_client_msg(msg)
                        except Exception:
                            pass
            except socket.timeout:
                continue
            except Exception:
                self.is_connected = False
                self.status = 'disconnected'
                break

    def _handle_client_msg(self, msg):
        m_type = msg.get('type')
        if m_type == 'welcome':
            with self._lock:
                self.my_id = msg.get('my_id', 'p2')
                self.players = msg.get('players', {})
                if msg.get('is_game_started'):
                    self.is_game_started = True
        elif m_type == 'lobby_update':
            with self._lock:
                self.players = msg.get('players', {})
        elif m_type == 'start_game':
            with self._lock:
                self.is_game_started = True
        elif m_type == 'broadcast_states':
            sender = msg.get('sender_id')
            state = msg.get('state')
            if sender and sender != self.my_id and state:
                with self._lock:
                    self.rivals[sender] = state

    def start_game_signal(self):
        with self._lock:
            self.is_game_started = True
        if self.is_host:
            self._broadcast({'type': 'start_game'})

    def send_state(self, grid, score, combo, timer, is_alive=True):
        state = {
            'grid': grid,
            'score': score,
            'combo': combo,
            'timer': timer,
            'is_alive': is_alive,
            'name': self.players.get(self.my_id, self.my_id),
            'ts': time.time()
        }
        if self.is_host:
            with self._lock:
                # Host state is sent to all clients
                pass
            self._broadcast({'type': 'broadcast_states', 'sender_id': self.my_id, 'state': state})
        else:
            if self.client_sock and self.is_connected:
                self._send_to_conn(self.client_sock, {'type': 'state', 'state': state})

    def _send_to_conn(self, conn, data_dict):
        try:
            raw = (json.dumps(data_dict) + '\n').encode('utf-8')
            conn.sendall(raw)
        except Exception:
            pass

    def _broadcast(self, data_dict):
        dead_conns = []
        for p_id, conn in list(self.client_conns.items()):
            try:
                raw = (json.dumps(data_dict) + '\n').encode('utf-8')
                conn.sendall(raw)
            except Exception:
                dead_conns.append(p_id)
        for p_id in dead_conns:
            with self._lock:
                if p_id in self.client_conns:
                    del self.client_conns[p_id]

    def get_connected_players(self):
        with self._lock:
            return list(self.players.items())

    def get_rivals(self):
        with self._lock:
            return dict(self.rivals)

    def close(self):
        self.running = False
        self.is_connected = False
        self.is_game_started = False
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
        if self.client_sock:
            try:
                self.client_sock.close()
            except Exception:
                pass
            self.client_sock = None
        for conn in list(self.client_conns.values()):
            try:
                conn.close()
            except Exception:
                pass
        self.client_conns.clear()
        self.players.clear()
        self.rivals.clear()
        self.status = 'idle'
