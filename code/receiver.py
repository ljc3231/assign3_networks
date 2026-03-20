import socket
import json

def get_checksum(seq, data):
    """
    Simple checksum function that sums the byte values of the sequence number and data.
    :param seq: sequence number of the packet
    :type seq: int
    :param data: payload of the packet
    :type data: str
    :rtype: int
    :return: checksum value
    """
    s = str(seq) + data
    return sum(bytearray(s.encode())) % 256

#def parse_packet(bytes_data):
#    return json.loads(bytes_data.decode())

def parse_packet(bytes_data):
    """
     Parses the incoming bytes data into a packet dictionary. If the data is corrupted and cannot be decoded or parsed as JSON, it returns None.
     :param bytes_data: raw bytes received from the socket
     :type bytes_data: bytes
     :rtype: dict or None
     :return: parsed packet as a dictionary, or None if corrupted"""
    try:
        return json.loads(bytes_data.decode())
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None  # corrupted beyond parsings

def make_ack(seq):
    """
    Creates an ACK packet for the given sequence number.
    :param seq: sequence number to acknowledge
    :type seq: int
    :rtype: bytes
    :return: ACK packet as bytes
    """
    return json.dumps({
        "ack": seq
    }).encode()

def main():
        
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    sock.bind(("localhost", 10000))

    expected_seq = 0

    print("Receiver listening...\n")

    while True:
        """
        Main loop to receive packets, check for corruption, and send ACKs.
        """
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

if __name__ == "__main__":
    main()  