import asyncio
import websockets
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
import threading

CSV_PATH =  Path("messages.csv")
TIMESTAMP_LOG = Path("listener_timestamps.log")

class Listener(threading.Thread):

    def open_csv_log(self, csv_path: Path):
        file_exists = csv_path.exists()
        csv_file = csv_path.open("a", newline="", encoding="utf-8")
        writer = csv.writer(csv_file)
    
        if not file_exists:
            writer.writerow(["received_at_utc", "message_type", "raw_message"])
            csv_file.flush()

        return csv_file, writer
    
    async def listen(self):
        uri = "ws://192.168.2.2:6040/v1/ws/mavlink"
        csv_file, csv_writer = self.open_csv_log(CSV_PATH)
            
        try:
            async with websockets.connect(uri) as websocket:
                print("Connecté au ROV")
        
                while True:
                    message = await websocket.recv()
                    received_at = datetime.now(timezone.utc).isoformat()
                    message_type = ""
            
                    try:
                        data = json.loads(message)
                        print(data)
                        message_type = data["message"].get("type", "")
                    except json.JSONDecodeError:
                        data = None

                    csv_writer.writerow([received_at, message_type, json.dumps(message)])
                    csv_file.flush()

        
                    if data is None:
                        continue  # ignore si pas JSON
        
                    if data.get("type") == "AHRS":
                        print("AHRS reçu :", data)
        finally:
            csv_file.close()
    
    def run(self):
        asyncio.run(self.listen())
