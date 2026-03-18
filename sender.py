import socket
import json
import time

def make_packet(seq, data):
    return json.dumps({
        "seq": seq,
        "data": data
    }).encode()

def parse_ack(bytes_data):
    return json.loads(bytes_data.decode())


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1)  # 1 second timeout

DEST = ("localhost", 10000)


MAX_RETRIES = 5
seq = 0

while seq < 10:
    message = f"message {seq}"
    pkt = make_packet(seq, message)

    retries = 0

    while True:
        sock.sendto(pkt, DEST)
        print(f"Sent: seq={seq}")

        try:
            data, _ = sock.recvfrom(2048)
            ack = parse_ack(data)

            if ack.get("ack") == seq:
                print(f"ACK received for seq={seq}\n")
                break
            else:
                print(f"Unexpected ACK: {ack}")

        except (socket.timeout, ConnectionResetError):
            retries += 1
            print(f"Retry {retries}")
            time.sleep(1)

            if retries >= MAX_RETRIES:
                print("Too many retries. Waiting before continuing...\n")
                time.sleep(3)
                retries = 0   # reset, KEEP TRYING

    seq += 1
    time.sleep(1)