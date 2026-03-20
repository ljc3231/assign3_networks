import socket
import json
import time
import random

def get_checksum(seq, data):
    """
    Computes a simple checksum by summing the byte values of the sequence number and data.
    :param seq: sequence number of the packet
    :type seq: int
    :param data: payload of the packet
    :type data: str
    :rtype: int
    :return: checksum value
    """
    s = str(seq) + data
    return sum(bytearray(s.encode())) % 256

def corrupt_packet(packet_bytes):
    """
    Simulates packet corruption by flipping bits in the packet.
    :param packet_bytes: the original packet as bytes
    :type packet_bytes: bytes
    :rtype: bytes
    :return: the potentially corrupted packet as bytes
    """
    if random.random() < 0.2:  # 20% corruption
        packet = bytearray(packet_bytes)
        packet[0] ^= 0xFF  # flip bits
        return bytes(packet)
    return packet_bytes

def make_packet(seq, data):
    """
    Creates a packet with the given sequence number and data, including a checksum.
    :param seq: sequence number of the packet
    :type seq: int
    :param data: payload of the packet
    :type data: str
    :rtype: bytes
    :return: the packet as bytes
    """
    checksum = get_checksum(seq, data)
    return json.dumps({
        "seq": seq,
        "data": data,
        "checksum": checksum
    }).encode()

def parse_ack(bytes_data):
    """
    Parses an ACK packet from bytes to a dictionary. Returns None if parsing fails.
    :param bytes_data: the ACK packet as bytes
    :type bytes_data: bytes
    :rtype: dict or None
    :return: parsed ACK packet as a dictionary, or None if corrupted
    """
    try:
        return json.loads(bytes_data.decode())
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(1)  # 1 second timeout

    DEST = ("localhost", 12000)
    WINDOW_SIZE = 4
    TOTAL_PACKETS = 10

    base = 0
    next_seq = 0
    packets = {}
    #timeout_counter = 0

    print("Sender starting.\n")

    while base < TOTAL_PACKETS:
        #if random.random() < 0.2:  # Simulate 20% packet loss
        #    print(f"Simulating packet loss for seq={next_seq}")
        #    time.sleep(1)
        #    continue

        # Always ensure packets [base, base+WINDOW_SIZE) exist and are sent
            # Send new packets within window
        while next_seq < base + WINDOW_SIZE and next_seq < TOTAL_PACKETS:
            if next_seq not in packets:
                packets[next_seq] = make_packet(next_seq, f"Message {next_seq}")

            #sock.sendto(packets[next_seq], DEST)
            sock.sendto(packets[next_seq], DEST)
            print(f"Sent: seq={next_seq}")
            next_seq += 1

        try:
            data, _ = sock.recvfrom(2048)
            ack = parse_ack(data)

            if ack is None:
                print("Received corrupted ACK, ignoring.")
                continue

            ack_num = ack["ack"]

            print(f"Received ACK (next expected): {ack_num}")

            #window fwd
            if ack_num > base:
                base = ack_num

                #del ackd
                for seq in list(packets.keys()):
                    if seq < base:
                        del packets[seq]

        except socket.timeout:
            print("Timeout → Resending window...")

            # Go-Back-N retransmission
            for seq in range(base, next_seq):
                print(f"Resending: seq={seq}")
                sock.sendto(packets[seq], DEST)

        time.sleep(0.5)

    print("\nAll packets sent successfully.")

if __name__ == "__main__":
    main()