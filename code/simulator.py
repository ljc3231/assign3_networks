import socket, time, random

#Constants
#rates for errors
LOSS_RATE = 0.05
CORRUPT_RATE = 0.05
REORDER_RATE = 0.05
DELAY_RANGE = (0.1, 0.5)

#port info
SENDER_PORT = 12000
RECEIVER_PORT = 12001
DEST_RECEIVER = ("localhost", 10000)


#error functions
def maybe_corrupt(data):
    """
    Randomly corrupts the data by flipping a random byte.
    :param data: payload to be sent
    :type data: bytes
    :rtype: bytes
    :return: potentially corrupted data
    """
    if random.random() < CORRUPT_RATE:
        print("Simulating corruption")
        b = bytearray(data)
        if len(b) > 0:
            b[random.randint(0, len(b)-1)] ^= 0xFF
        return bytes(b)
    return data

def maybe_drop():
    """
    Randomly decides whether to drop a packet based on LOSS_RATE.
    :rtype: bool
    :return: True if the packet should be dropped, False otherwise
    """
    return random.random() < LOSS_RATE

def maybe_delay():
    """
    Randomly delays the packet by sleeping for a random duration within DELAY_RANGE.
    """
    time.sleep(random.uniform(*DELAY_RANGE))

def main():
    
    sender_addr = None

    #sockets
    sock_from_sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_from_sender.bind(("localhost", SENDER_PORT))

    sock_from_receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_from_receiver.bind(("localhost", RECEIVER_PORT))

    sock_forward = sock_from_receiver

    buffer = None #for reordering

    print("Simulator running...\n")

    #data work
    while True:
        """
        Main loop to check for incoming packets from sender and receiver, apply errors, and forward them.
        """
        #check sender -> rec
        sock_from_sender.settimeout(0.1)
        try:
            data, addr = sock_from_sender.recvfrom(2048)
            sender_addr = addr

            if maybe_drop():
                print("SDropped pkt sender->receiver")
                continue

            data = maybe_corrupt(data)

            if random.random() < REORDER_RATE and buffer is None:
                print("Holding pkt for reorder")
                buffer = (data, DEST_RECEIVER)
                continue

            maybe_delay()
            sock_forward.sendto(data, DEST_RECEIVER)
            print("Forwarded pkt sender->receiver")

            if buffer:
                print("release reordered")
                sock_forward.sendto(buffer[0], buffer[1])
                buffer = None

        except socket.timeout: 
            pass

        #check rec -> sender
        sock_from_receiver.settimeout(0.1)
        try:
            data, addr = sock_from_receiver.recvfrom(2048)
            if maybe_drop():
                print("dropped ack receiver->sender")
                continue

            data = maybe_corrupt(data)
            maybe_delay()
            if sender_addr:
                sock_forward.sendto(data, sender_addr)
                print("Ack forwarded to sender")
            #print("Ack sent")

        except socket.timeout:
            pass

        except ConnectionResetError:
            print("Sender or Receiver has closed connection.")
            break

if __name__ == "__main__":
    main()