import socket
import json

def parse_packet(bytes_data):
    return json.loads(bytes_data.decode())

def make_ack(seq):
    return json.dumps({
        "ack": seq
    }).encode()


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("localhost", 10000))

print("Receiver listening...\n")

while True:
    data, addr = sock.recvfrom(2048)
    pkt = parse_packet(data)
    seq = pkt["seq"]
    message = pkt["data"]
    print(f"Received: seq={seq}, data='{message}'")
    # send ACK back
    ack = make_ack(seq)
    sock.sendto(ack, addr)
    print(f"Sent ACK for seq={seq}\n")