import  socket 





class Server  : 
    def __init__(self,port = 5000 , host=socket.gethostname()) -> None:
        self.port  = port 
        self.host =host 
        
        self.server_socket  =socket.socket()
        
    def server_program (self) :
        
        self.server_socket.bind((self. host , self.port))
        
        self.server_socket.listen(2)
        
        conn , address  = self.server_socket .accept()
        print(f" connection from  {str(address)}")
        while True :
            data  =conn.recv(1024).decode()
            if not data  :
                break
            
            print(f"data is  {data}")
            data  = input ("-> ")
            conn.send(data.encode())
            
        conn.close()
        
        
        
if __name__ == '__main__':
    server  =Server(5000)
    server.server_program()
    
            
        
        