import socket
import json

def get_checksum(seq, data):
    s = str(seq) + data
    return sum(bytearray(s.encode())) % 256

#def parse_packet(bytes_data):
#    return json.loads(bytes_data.decode())

def parse_packet(bytes_data):
    try:
        return json.loads(bytes_data.decode())
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None  # corrupted beyond parsings

def make_ack(seq):
    return json.dumps({
        "ack": seq
    }).encode()


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)



sock.bind(("localhost", 10000))

expected_seq = 0

print("Receiver listening...\n")

while True:
    data, addr = sock.recvfrom(2048)
    pkt = parse_packet(data)

    if pkt is None:
        print("Packet corrupted (unreadable), discarded")
        ack = make_ack(expected_seq)
        sock.sendto(ack, addr)
        print(f"Sent ACK={expected_seq}\n")
        continue

    seq = pkt["seq"]
    message = pkt["data"]
    received_checksum = pkt["checksum"]
    calculated_checksum = get_checksum(seq, message)

    if received_checksum != calculated_checksum:
        print(f"Checksum mismatch for seq={seq}")
    elif seq == expected_seq:
        print(f"Received: seq={seq}, data='{message}'")
        expected_seq += 1
    else:
        print(f"Out of order packet: expected seq={expected_seq}, got seq={seq}")

    #ack last correct packet
    ack = make_ack(expected_seq)
    sock.sendto(ack, addr)
    print(f"Sent ACK (next expected)={expected_seq}\n")