#!/usr/bin/env python3

#FTP is a client-server oriented protocol for uploading, downloading, and managing files
#The FTP server’s job is to listen for incoming connections from clients and then respond to their requests. 
#These requests include all common file and directory operations, such as listing the files in a directory,
#making and deleting directories, uploading files from the client machine to the server, and downloading files from the server to the client machines. FTP clients connect to FTP servers and issue commands to tell the server what to do.
#FTP clients connect to FTP servers and issue commands to tell the server what to do.

#ftp://ftp.4700.network.

#Username: Your username for the FTP server is your Northeastern username (i.e., username@northeastern.edu, not including @northeastern.edu)
#Password: 2930f08e64269929ecfd6fa5d5e17d2ffbef96e56f2c55d494ded566d56ea427

#$ ./4700ftp [operation] [param1] [param2]

#operation is a string that specifies what operation the user is attempting to perform.

#Valid operations are ls, mkdir, rm, rmdir, cp, and mv.
#Each operation requires either one or two parameters, denoted by param1 and param2 on the command line.
#param1 and param2 are strings that either represent a path to a file on the local filesystem, 
#or a URL to a file or directory on an FTP server

#4700ftp is not required to print anything to STDOUT or STDERR. 
#That said, students may add functionality that prints out FTP protocol messages
# (e.g., to aid debugging), directory listings, and errors (e.g., network or socket errors, FTP protocol errors, etc.).

#For example, if you were to write your FTP client in Python3, the following modules would all be allowed: socket and urllib.parse.
#However, the following modules would not be allowed: urllib.request, ftplib, and pycurl.

#When checking if its ftp:// or URL:
#we can simply check: if it starts with "ftp://", it's a URL, otherwise it's a local path.

''' 
Argument Logic:
ls <URL>  1 URL parameter

mkdir <URL>  1 URL parameter


rm <URL>  1 URL parameter

rmdir <URL> 1 URL parameter

cp <ARG1> <ARG2> 2 parameters, one must be URL, one must be local

mv <ARG1> <ARG2> 2 parameters, one must be URL, one must be local



'''

import sys
import os
from url_parser import parse_ftp_url
from ftp_client import FTPClient

def is_ftp_url(param):
    return param.startswith('ftp://')

def execute_operation(operation, params):
    """Execute the FTP operation"""
    client = FTPClient()
    
    try:
        # ls <URL>
        if operation == 'ls':
            url_info = parse_ftp_url(params[0])
            client.connect(url_info['host'], url_info['port'], 
                          url_info['username'], url_info['password'])
            
            listing = client.list_directory(url_info['path'])
            print(listing)
        # mkdir <URL> 
        elif operation == 'mkdir':
            url_info = parse_ftp_url(params[0])
            client.connect(url_info['host'], url_info['port'], 
                          url_info['username'], url_info['password'])
            
            response = client.make_directory(url_info['path'])
            print(f"Directory created: {response}")
        # rmdir <URL>   
        elif operation == 'rmdir':
            url_info = parse_ftp_url(params[0])
            client.connect(url_info['host'], url_info['port'], 
                          url_info['username'], url_info['password'])
            
            response = client.remove_directory(url_info['path'])
            print(f"Directory removed: {response}")
        # rm <URL>   
        elif operation == 'rm':
            url_info = parse_ftp_url(params[0])
            client.connect(url_info['host'], url_info['port'], 
                          url_info['username'], url_info['password'])
            
            response = client.delete_file(url_info['path'])
            print(f"File deleted: {response}")
        # cp <local> <URL> or cp <URL> <local>    
        elif operation == 'cp':
            if is_ftp_url(params[0]):
                # Download: cp <URL> <local>
                url_info = parse_ftp_url(params[0])
                local_path = params[1]
                
                client.connect(url_info['host'], url_info['port'], 
                              url_info['username'], url_info['password'])
                
                response = client.download_file(url_info['path'], local_path)
                print(f"File downloaded: {response}")
                
            else:
                # Upload: cp <local> <URL>
                local_path = params[0]
                url_info = parse_ftp_url(params[1])
                
                client.connect(url_info['host'], url_info['port'], 
                              url_info['username'], url_info['password'])
                
                response = client.upload_file(local_path, url_info['path'])
                print(f"File uploaded: {response}")
                
        elif operation == 'mv':
            # mv is like cp but deletes the source
            if is_ftp_url(params[0]):
                # Download then delete remote: mv <URL> <local>
                url_info = parse_ftp_url(params[0])
                local_path = params[1]
                
                client.connect(url_info['host'], url_info['port'], 
                              url_info['username'], url_info['password'])
                
                response = client.download_file(url_info['path'], local_path)
                print(f"File downloaded: {response}")
                
                response = client.delete_file(url_info['path'])
                print(f"Remote file deleted: {response}")
                
            else:
                # Upload then delete local: mv <local> <URL>
                local_path = params[0]
                url_info = parse_ftp_url(params[1])
                
                client.connect(url_info['host'], url_info['port'], 
                              url_info['username'], url_info['password'])
                
                response = client.upload_file(local_path, url_info['path'])
                print(f"File uploaded: {response}")
                
                os.remove(local_path)
                print(f"Local file deleted: {local_path}")
                
        else:
            print(f"Operation {operation} not implemented yet")
            
    except Exception as e:
        print(f"Operation failed: {e}")
    finally:
        if client.control_socket:
            client.disconnect()

def main():
    if len(sys.argv) < 3:
        print('Error: Not enough arguments')
        sys.exit(1)

    operation = sys.argv[1]
    params = sys.argv[2:]

    valid_operations = ['ls', 'mkdir', 'rm', 'rmdir', 'cp', 'mv']

    if operation not in valid_operations:
        print('Error: Not a valid operation')
        sys.exit(1)
    
    if operation in ['cp', 'mv']:
        if len(params) != 2:
            print('Error: cp and mv need exactly 2 parameters')
            sys.exit(1)
        
        ftp_count = sum(1 for p in params if is_ftp_url(p))
        if ftp_count != 1:
            print('Error: One parameter must be FTP URL, one must be local')
            sys.exit(1)
    
    else:  # ls, mkdir, rm, rmdir
        if len(params) != 1:
            print('Error: This operation needs exactly 1 parameter')
            sys.exit(1)
        
        if not is_ftp_url(params[0]):
            print('Error: Parameter must be an FTP URL')
            sys.exit(1)

    # Execute the operation
    execute_operation(operation, params)

if __name__ == "__main__":
    main()