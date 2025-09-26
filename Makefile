4700ftp: 4700ftp.py ftp_client.py url_parser.py
	cp 4700ftp.py 4700ftp
	chmod +x 4700ftp

clean:
	rm -f 4700ftp

.PHONY: clean