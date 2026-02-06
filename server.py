# this program was modified by Karn Sharma ID: n01721225
import socket
import argparse
import struct  # Added for unpacking sequence numbers

def run_server(port, output_file):
    # 1. Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # 2. Bind the socket to the port
    server_address = ('', port)
    print(f"[*] Server listening on port {port}")
    sock.bind(server_address)

    # 3. Keep listening for new transfers
    try:
        while True:
            f = None
            sender_filename = None
            
            # Reset state for new file transfer
            expected_seq_num = 0
            buffer = {} 

            while True:
                data, addr = sock.recvfrom(4096)
                
                # receive an empty packet, it means "End of File"
                if not data:
                    print(f"[*] End of file signal received from {addr}. Closing.")
                    break
                
                # Safety check for malformed packets
                if len(data) < 4:
                    continue

                # Unpack sequence number and data
                seq_num = struct.unpack('!I', data[:4])[0]
                payload = data[4:]

                # Send ACK back to sender
                ack_packet = struct.pack('!I', seq_num)
                sock.sendto(ack_packet, addr)

                if f is None:
                    print("==== Start of reception ====")
                    # Use the output filename
                    if output_file and output_file != "received_file.jpg":
                         sender_filename = output_file
                    else:
                        ip, sender_port = addr
                        sender_filename = f"received_{ip.replace('.', '_')}_{sender_port}.jpg"
                    
                    f = open(sender_filename, 'wb')
                    print(f"[*] First packet received. File opened as '{sender_filename}'.")

                # Part 2: Reordering Logic
                if seq_num == expected_seq_num:
                    # Correct packet arrived
                    f.write(payload)
                    expected_seq_num += 1
                    
                    # Check buffer for subsequent packets
                    while expected_seq_num in buffer:
                        f.write(buffer.pop(expected_seq_num))
                        expected_seq_num += 1
                
                elif seq_num > expected_seq_num:
                    # Packet arrived early, store in buffer
                    buffer[seq_num] = payload
                
                else:
                    pass

            if f:
                f.close()
            print("==== End of reception ====")
            
    except KeyboardInterrupt:
        print("\n[!] Server stopped manually.")
    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        sock.close()
        print("[*] Server socket closed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reliable UDP File Receiver")
    parser.add_argument("--port", type=int, default=12001, help="Port to listen on")
    parser.add_argument("--output", type=str, default="received_file.jpg", help="File path to save data")
    args = parser.parse_args()

    try:
        run_server(args.port, args.output)
    except KeyboardInterrupt:
        print("\n[!] Server stopped manually.")
    except Exception as e:
        print(f"[!] Error: {e}")