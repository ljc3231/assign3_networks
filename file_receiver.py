import socket
import json

def get_checksum(seq, data):
    s = str(seq) + data
    return sum(bytearray(s.encode())) % 256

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
file_data = []
print("File receiver listening.")
#rec loop
while True:
    data, addr = sock.recvfrom(2048)
    pkt = parse_packet(data)

    if pkt is None:
        print("Corrupted data found")
        sock.sendto(make_ack(expected_seq), addr)
        continue

    seq = pkt["seq"]
    message = pkt["data"]
    pkt_type = pkt["type"]

    if get_checksum(seq, message) != pkt["checksum"]:
        print(f"Checksum mismatch for seq={seq}")

    elif seq == expected_seq:
        print(f"Received: seq={seq}, type={pkt_type}")
        if pkt_type == "data":
            file_data.append(message)
            print("Received data chunk")
        elif pkt_type == "eof":
            print("Received end-of-file")
            break
        expected_seq += 1

    else:
        print(f"Out of order packet: expected seq={expected_seq}, got seq={seq}")
    
    sock.sendto(make_ack(expected_seq), addr)

with open("output.txt", "w") as f:
    f.write("".join(file_data))

print("File received and saved as output.txt")
sock.close()