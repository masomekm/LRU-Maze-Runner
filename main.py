import threading
from server import make_server
from client import Client

def main():
    import tkinter as tk
    from game import Game
    server=make_server(); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        root=tk.Tk(); Game(root,Client(server.server_port)); root.mainloop()
    finally: server.shutdown(); server.server_close(); thread.join()
if __name__=='__main__':main()
