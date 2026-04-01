import socket

def zebra_status(ip):
    try:
        s = socket.socket()
        s.settimeout(2)
        s.connect((ip, 9100))
        s.send(b"~HQES\n")
        data = s.recv(4096)
        s.close()
        return data.decode(errors="ignore")
    except Exception:
        return None