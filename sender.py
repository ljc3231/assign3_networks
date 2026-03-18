import socket
import json
import time
import random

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
WINDOW_SIZE = 4
TOTAL_PACKETS = 10

base = 0
next_seq = 0
packets = {}
timeout_counter = 0

while base < TOTAL_PACKETS:
    #if random.random() < 0.2:  # Simulate 20% packet loss
    #    print(f"Simulating packet loss for seq={next_seq}")
    #    time.sleep(1)
    #    continue

    # Always ensure packets [base, base+WINDOW_SIZE) exist and are sent
    window_end = min(base + WINDOW_SIZE, TOTAL_PACKETS)
    for seq in range(base, window_end):
        if seq not in packets:
            packets[seq] = make_packet(seq, f"Message {seq}")
        sock.sendto(packets[seq], DEST)
        print(f"Sent: seq={seq}")
    # Update next_seq to window_end for future reference
    next_seq = window_end

    try:
        data, _ = sock.recvfrom(2048)
        ack = parse_ack(data)
        ack_num = ack["ack"]
        print(f"Received ACK (next expected): {ack_num}")
        timeout_counter = 0

        if ack_num < base:
            print("Receiver reset detected. Restarting transmission...")
            #Restart transmission (i.e receiver resets state)
            base = 0
            next_seq = 0
            packets.clear()  #clear for new base
            continue  #reset

        if ack_num > base:
            base = ack_num
            if next_seq < base:
                next_seq = base

        for seq in list(packets.keys()):
            if seq < base:
                del packets[seq]

    except (socket.timeout, ConnectionResetError):
        timeout_counter += 1
        print("Timeout or connection error, resending packets in window...")
        #print(packets)

        #timeout happens several times, assume receiver reset
        if timeout_counter >= 3:  #3 consecutive timeouts
            print("Assuming receiver reset, restarting from 0")
            base = 0
            next_seq = 0
            packets.clear()
            timeout_counter = 0
            continue

        #go back n
        for seq in range(base, next_seq):
            if seq not in packets:
                packets[seq] = make_packet(seq, f"Message {seq}")
            print(f"Resending: seq={seq}")
            sock.sendto(packets[seq], DEST)

    time.sleep(1)