# this program was modified by Karn Sharma ID: n01721225
import socket
import argparse
import time
import os
import struct 

def run_client(target_ip, target_port, input_file):
    # 1. Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(0.05)  # Set timeout to 5 milliseconds for ACK waiting was set to 2 seconds previously but transfer taking 10+ mins
    server_address = (target_ip, target_port)

    print(f"[*] Sending file '{input_file}' to {target_ip}:{target_port}")

    if not os.path.exists(input_file):
        print(f"[!] Error: File '{input_file}' not found.")
        return

    try:
        with open(input_file, 'rb') as f:
            sequence_number = 0
            
            while True:
                # Read a chunk of the file
                chunk = f.read(4092) 
                
                if not chunk:
                    # End of file reached
                    break

                # Part 2: Add Sequence Header
                header = struct.pack('!I', sequence_number)
                packet = header + chunk

                # Part 1: Stop-and-Wait Logic
                acked = False
                while not acked:
                    try:
                        # Send the packet
                        sock.sendto(packet, server_address)
                        
                        # Wait for ACK
                        ack_packet, _ = sock.recvfrom(1024)
                        
                        # Unpack ACK to verify it matches our sequence number
                        ack_seq = struct.unpack('!I', ack_packet)[0]
                        
                        if ack_seq == sequence_number:
                            acked = True
                            # Only increment sequence if ACK is successful
                            sequence_number += 1
                        
                    except socket.timeout:
                        print(f"[!] Timeout for Packet {sequence_number}. Retransmitting...")
                        # Loop continues, forcing retransmission

        # Send empty packet to signal "End of File"
        for _ in range(3):
            sock.sendto(b'', server_address)
            
        print("[*] File transmission complete.")

    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Naive UDP File Sender")
    parser.add_argument("--target_ip", type=str, default="127.0.0.1", help="Destination IP (Relay or Server)")
    parser.add_argument("--target_port", type=int, default=12000, help="Destination Port")
    parser.add_argument("--file", type=str, required=True, help="Path to file to send")
    args = parser.parse_args()

    run_client(args.target_ip, args.target_port, args.file)