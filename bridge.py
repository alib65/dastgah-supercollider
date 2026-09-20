import asyncio
import websockets
from pythonosc import dispatcher, osc_server

# Store connected browser clients
CLIENTS = set()

def osc_handler(address, *args):
    if CLIENTS:
        # Convert OSC message to a string: "tension,motion,modeIndex"
        message = ",".join(map(str, args))
        asyncio.run_coroutine_threadsafe(send_to_clients(message), loop)

async def send_to_clients(msg):
    for client in CLIENTS:
        await client.send(msg)

async def handler(websocket):
    CLIENTS.add(websocket)
    try:
        await websocket.wait_closed()
    finally:
        CLIENTS.remove(websocket)

async def main():
    global loop
    loop = asyncio.get_running_loop()
    
    # OSC Server (Listen to SuperCollider on port 57120 or 12345)
    disp = dispatcher.Dispatcher()
    disp.map("/vaziri/data", osc_handler)
    
    server = osc_server.AsyncIOOSCUDPServer(("127.0.0.1", 12345), disp, loop)
    transport, protocol = await server.create_serve_endpoint()
    
    # WebSocket Server (Talk to Browser on port 8080)
    async with websockets.serve(handler, "localhost", 8080):
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    asyncio.run(main())