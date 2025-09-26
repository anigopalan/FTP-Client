import socket

class FTPClient:
    def __init__(self):
        self.control_socket = None
        self.host = None
        self.port = None
        self.username = None
        self.password = None
    
    def connect(self, host, port, username, password):
        """Connect to FTP server and login"""
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        
        try:
            # Step 1: Create control socket
            self.control_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.control_socket.connect((host, port))
            
            # Step 2: Read welcome message (CRITICAL!)
            welcome = self._read_response()
            print(f"Server: {welcome}")
            
            # Step 3: Send USER command
            self._send_command(f"USER {username}")
            user_response = self._read_response()
            print(f"USER response: {user_response}")
            
            # Step 4: Send PASS command if we have a password
            if password:
                self._send_command(f"PASS {password}")
                pass_response = self._read_response()
                print(f"PASS response: {pass_response}")
            
            print("Connected successfully!")
            
        except Exception as e:
            print(f"Connection failed: {e}")
            if self.control_socket:
                self.control_socket.close()
            raise
    
    def _send_command(self, command):
        """Send a command to the FTP server"""
        full_command = f"{command}\r\n"
        self.control_socket.sendall(full_command.encode("utf-8"))
    
    def _read_response(self):
        """Read a response from the FTP server"""
        response = b""
        while not response.endswith(b"\r\n"):
            chunk = self.control_socket.recv(1024)
            if not chunk:
                break
            response += chunk
        return response.decode("utf-8").strip()
    
    def disconnect(self):
        """Disconnect from FTP server"""
        if self.control_socket:
            self._send_command("QUIT")
            self.control_socket.close()
    
    def set_binary_mode(self):
        """Set binary transfer mode"""
        self._send_command("TYPE I")
        response = self._read_response()
        print(f"TYPE I response: {response}")
        
        self._send_command("MODE S")
        response = self._read_response()
        print(f"MODE S response: {response}")
        
        self._send_command("STRU F")
        response = self._read_response()
        print(f"STRU F response: {response}")

    def make_directory(self, path):
        """Create a directory"""
        self._send_command(f"MKD {path}")
        response = self._read_response()
        return response

    def remove_directory(self, path):
        """Remove a directory"""
        self._send_command(f"RMD {path}")
        response = self._read_response()
        return response

    def delete_file(self, path):
        """Delete a file"""
        self._send_command(f"DELE {path}")
        response = self._read_response()
        return response
    
    def _open_data_channel(self):
        """Open a data channel using PASV mode"""
        self._send_command("PASV")
        response = self._read_response()
        print(f"PASV response: {response}")
        
        # Parse the PASV response: "227 Entering Passive Mode (192,168,150,90,195,149)"
        # Extract IP and port from the parentheses
        start = response.find('(')
        end = response.find(')')
        if start == -1 or end == -1:
            raise Exception(f"Invalid PASV response: {response}")
        
        # Parse the 6 numbers: ip1,ip2,ip3,ip4,port_high,port_low
        numbers = response[start+1:end].split(',')
        if len(numbers) != 6:
            raise Exception(f"Invalid PASV format: {response}")
        
        # Build IP address and port
        ip = f"{numbers[0]}.{numbers[1]}.{numbers[2]}.{numbers[3]}"
        port = int(numbers[4]) * 256 + int(numbers[5])
        
        print(f"Data channel: {ip}:{port}")
        
        # Create data socket
        data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        data_socket.connect((ip, port))
        
        return data_socket

    def list_directory(self, path):
        """List directory contents"""
        # Set binary mode first
        self.set_binary_mode()
        
        # Open data channel
        data_socket = self._open_data_channel()
        
        # Send LIST command
        self._send_command(f"LIST {path}")
        
        # Read the response (should be "150 Opening data connection...")
        response = self._read_response()
        print(f"LIST response: {response}")
        
        # Read directory listing from data channel
        listing_data = b""
        while True:
            chunk = data_socket.recv(1024)
            if not chunk:
                break
            listing_data += chunk
        
        # Close data channel
        data_socket.close()
        
        # Read final response (should be "226 Directory send OK")
        final_response = self._read_response()
        print(f"LIST final response: {final_response}")
        
        return listing_data.decode('utf-8')
    
    def upload_file(self, local_path, remote_path):
        """Upload a file to the server"""
        self.set_binary_mode()
        
        # Open data channel
        data_socket = self._open_data_channel()
        
        # Send STOR command
        self._send_command(f"STOR {remote_path}")
        response = self._read_response()
        print(f"STOR response: {response}")
        
        # Read local file and send it
        try:
            with open(local_path, 'rb') as f:
                while True:
                    chunk = f.read(1024)
                    if not chunk:
                        break
                    data_socket.send(chunk)
        except FileNotFoundError:
            data_socket.close()
            raise Exception(f"Local file not found: {local_path}")
        
        # Close data channel (this tells server we're done)
        data_socket.close()
        
        # Read final response
        final_response = self._read_response()
        print(f"STOR final response: {final_response}")
        return final_response

    def download_file(self, remote_path, local_path):
        """Download a file from the server"""
        self.set_binary_mode()
        
        # Open data channel
        data_socket = self._open_data_channel()
        
        # Send RETR command
        self._send_command(f"RETR {remote_path}")
        response = self._read_response()
        print(f"RETR response: {response}")
        
        # Receive file data and write to local file
        with open(local_path, 'wb') as f:
            while True:
                chunk = data_socket.recv(1024)
                if not chunk:
                    break
                f.write(chunk)
        
        # Close data channel
        data_socket.close()
        
        # Read final response
        final_response = self._read_response()
        print(f"RETR final response: {final_response}")
        return final_response