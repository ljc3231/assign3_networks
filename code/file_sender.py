import socket, time, json

CHUNK_SIZE = 500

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

def make_packet(seq, data, pkt_type="data"):
    """
    Creates a packet with the given sequence number and data, including a checksum.
    :param seq: sequence number of the packet
    :type seq: int
    :param data: payload of the packet
    :type data: str
    :param pkt_type: type of the packet
    :type pkt_type: str
    :rtype: bytes
    :return: the packet as bytes
    """
    checksum = get_checksum(seq, data)
    return json.dumps({
        "seq": seq,
        "data": data,
        "checksum": checksum,
        "type": pkt_type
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
    #READ
    with open("./code/input.txt", "r") as f:
        content = f.read()

    #split in chunks
    chunks = [content[i:i+CHUNK_SIZE] for i in range(0, len(content), CHUNK_SIZE)]
    TOTAL_PACKETS = len(chunks) + 1

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(1)

    DEST = ("localhost", 12000)
    WINDOW_SIZE = 4

    base = 0
    next_seq = 0
    packets = {}

    print("File sender starting.")
    while base < TOTAL_PACKETS:
        while next_seq < base + WINDOW_SIZE and next_seq < TOTAL_PACKETS:
            if next_seq < len(chunks):
                packets[next_seq] = make_packet(next_seq, chunks[next_seq], "data")
            else:
                packets[next_seq] = make_packet(next_seq, "", "eof")
            
            sock.sendto(packets[next_seq], DEST)
            print(f"Sent: seq={next_seq}")
            next_seq += 1
        
        try:
            data, _ = sock.recvfrom(2048)
            ack = parse_ack(data)
            if ack is None:
                print("Corrupted ACK received, ignoring")
                continue
            ack_num = ack["ack"]
            print(f"Received ACK: {ack_num}")
            
            if ack_num > base:
                base = ack_num
                for seq in list(packets.keys()):
                    if seq < base:
                        del packets[seq]

        except socket.timeout:
            print("Timeout-> resending window")
            for seq in range(base, next_seq):
                sock.sendto(packets[seq], DEST)

        except ConnectionResetError:
            print("Receiver has closed connection.")
            break

        time.sleep(0.2)

    print("File sent successfully.")

if __name__ == "__main__":
    main()