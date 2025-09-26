I built this FTP client in Python using the socket library.
The project has three main parts: 
- 4700ftp.py, which handles command-line parsing, argument validation, and deciding which operation to run, 
- ftp_client.py, which contains the main FTP client class that manages the socket connections and implements FTP commands
- url_parser.py, which helps take the connection details from FTP URLs. 

The client follows FTP’s two-socket design, with a control channel for sending commands and receiving responses, and separate data channels for file transfers and directory listings. It connects to the control channel on port 21, logs in with USER and PASS, switches to binary transfer mode, and opens passive-mode data channels for data operations like uploads, downloads, and listing directories.

One of the trickiest parts was handling the data channel correctly. For example, the server’s PASV response gives the IP address and port in a unusual format, so I had to parse it carefully to get the correct 16-bit port number. Another challenge was handling file transfers in both directions for the cp command, since the source and destination could be either local or remote. To make sure transfers worked reliably for all file types, I used binary mode for everything.

I approached the implementation in a straightforward way. I started by parsing and validating the command-line arguments, extracting connection details from the FTP URL, and establishing the control connection. After logging in, I set the transfer parameters (binary mode, stream mode, file structure). For any operation involving data, I open a passive-mode data connection, execute the command, perform the transfer, and then close the data socket. 

I tested the client a couple times throughout development. I first checked that command-line parsing worked for all operations, with both valid and invalid inputs. I tested URL parsing with different combinations of usernames, passwords, ports, and paths. Then I confirmed that I could successfully connect and log in to ftp.4700.network. Simple commands like MKD and RMD were tested first, since they don’t require a data channel. From there, I tested the data channels and file transfers making sure I get the correct output. 