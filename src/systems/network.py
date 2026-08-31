import socket
import threading
import json
import time
import random

DISCOVERY_PORT = 5556
DISCOVERY_MAGIC = "BB_LOBBY"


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
        self.fair_play = True
        self.game_seed = None
        self._lock = threading.Lock()

        # Host-specific
        self.client_conns = {}  # {player_id: socket_conn}
        self.next_client_num = 2
        self.udp_beacon_sock = None

        # Client-specific
        self.client_sock = None
        self.udp_discovery_sock = None
        self.discovered_rooms = {}  # {ip_port_str: room_info_dict}
        self.discovering = False

    def start_host(self, port=5555):
        self.close()
        self.is_host = True
        self.my_id = 'p1'
        self.players = {'p1': 'Jugador 1 (Anfitrión)'}
        self.status = 'listening'
        self.is_connected = True
        self.running = True
        self.game_seed = None
        t = threading.Thread(target=self._host_listener, args=(port,), daemon=True)
        t.start()
        t_beacon = threading.Thread(target=self._host_udp_beacon, args=(port,), daemon=True)
        t_beacon.start()

    def _host_udp_beacon(self, port):
        # ponytail: lightweight UDP broadcast beacon to announce game room on LAN
        try:
            self.udp_beacon_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.udp_beacon_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.udp_beacon_sock.settimeout(0.5)
            my_ip = get_local_ip()
            while self.running and self.is_host:
                if not self.is_game_started:
                    beacon_data = {
                        "magic": DISCOVERY_MAGIC,
                        "name": self.players.get("p1", "Sala Block Blast"),
                        "ip": my_ip,
                        "port": port,
                        "players": len(self.players),
                        "fair_play": self.fair_play,
                    }
                    raw = json.dumps(beacon_data).encode("utf-8")
                    for target_ip in ("255.255.255.255", "127.0.0.1", "<broadcast>"):
                        try:
                            self.udp_beacon_sock.sendto(raw, (target_ip, DISCOVERY_PORT))
                        except Exception:
                            pass
                time.sleep(1.0)
        except Exception:
            pass
        finally:
            if self.udp_beacon_sock:
                try:
                    self.udp_beacon_sock.close()
                except Exception:
                    pass
                self.udp_beacon_sock = None

    def start_discovery(self):
        if self.discovering:
            return
        self.discovering = True
        self.discovered_rooms.clear()
        t = threading.Thread(target=self._udp_discovery_worker, daemon=True)
        t.start()

    def stop_discovery(self):
        self.discovering = False
        if self.udp_discovery_sock:
            try:
                self.udp_discovery_sock.close()
            except Exception:
                pass
            self.udp_discovery_sock = None

    def _udp_discovery_worker(self):
        try:
            self.udp_discovery_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.udp_discovery_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.udp_discovery_sock.bind(("", DISCOVERY_PORT))
            self.udp_discovery_sock.settimeout(0.5)
            while self.discovering:
                try:
                    data, addr = self.udp_discovery_sock.recvfrom(2048)
                    msg = json.loads(data.decode("utf-8"))
                    if msg.get("magic") == DISCOVERY_MAGIC:
                        ip = msg.get("ip") or addr[0]
                        port = msg.get("port", 5555)
                        key = f"{ip}:{port}"
                        with self._lock:
                            self.discovered_rooms[key] = {
                                "name": msg.get("name", "Sala"),
                                "ip": ip,
                                "port": port,
                                "players": msg.get("players", 1),
                                "fair_play": msg.get("fair_play", True),
                                "last_seen": time.time(),
                            }
                except socket.timeout:
                    continue
                except Exception:
                    continue
        except Exception:
            pass
        finally:
            if self.udp_discovery_sock:
                try:
                    self.udp_discovery_sock.close()
                except Exception:
                    pass
                self.udp_discovery_sock = None

    def get_active_lan_rooms(self):
        now = time.time()
        with self._lock:
            # Filter rooms seen within last 3.5 seconds
            active = [r for r in self.discovered_rooms.values() if now - r.get("last_seen", 0) < 3.5]
            active.sort(key=lambda x: x.get("last_seen", 0), reverse=True)
            return active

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
                        'is_game_started': self.is_game_started,
                        'fair_play': self.fair_play,
                    }
                    self._send_to_conn(conn, welcome_msg)

                    # Broadcast updated lobby to all clients
                    self._broadcast({'type': 'lobby_update', 'players': self.players, 'fair_play': self.fair_play})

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
        self._broadcast({'type': 'lobby_update', 'players': self.players, 'fair_play': self.fair_play})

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
        self.game_seed = None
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
                self.fair_play = msg.get('fair_play', True)
                if msg.get('is_game_started'):
                    self.is_game_started = True
        elif m_type == 'lobby_update':
            with self._lock:
                self.players = msg.get('players', {})
                self.fair_play = msg.get('fair_play', self.fair_play)
        elif m_type == 'start_game':
            with self._lock:
                self.is_game_started = True
                self.fair_play = msg.get('fair_play', True)
                self.game_seed = msg.get('seed')
        elif m_type == 'return_to_lobby':
            with self._lock:
                self.is_game_started = False
                self.game_seed = None
                self.rivals.clear()
                self.players = msg.get('players', self.players)
                self.fair_play = msg.get('fair_play', self.fair_play)
        elif m_type == 'broadcast_states':
            sender = msg.get('sender_id')
            state = msg.get('state')
            if sender and sender != self.my_id and state:
                with self._lock:
                    self.rivals[sender] = state

    def toggle_fair_play(self):
        self.fair_play = not self.fair_play
        if self.is_host:
            self._broadcast({'type': 'lobby_update', 'players': self.players, 'fair_play': self.fair_play})
        return self.fair_play

    def reset_match_state(self):
        with self._lock:
            self.is_game_started = False
            self.game_seed = None
            self.rivals.clear()

    def return_to_lobby(self):
        self.reset_match_state()
        if self.is_host:
            self._broadcast({'type': 'return_to_lobby', 'players': self.players, 'fair_play': self.fair_play})
        else:
            if self.client_sock and self.is_connected:
                self._send_to_conn(self.client_sock, {'type': 'client_ready_lobby'})

    def start_game_signal(self):
        with self._lock:
            self.is_game_started = True
            if self.fair_play:
                self.game_seed = random.randint(100000, 9999999)
            else:
                self.game_seed = None
        if self.is_host:
            self._broadcast({
                'type': 'start_game',
                'fair_play': self.fair_play,
                'seed': self.game_seed
            })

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
        self.stop_discovery()
        if self.udp_beacon_sock:
            try:
                self.udp_beacon_sock.close()
            except Exception:
                pass
            self.udp_beacon_sock = None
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
