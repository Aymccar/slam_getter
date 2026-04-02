import threading
import subprocess
import shlex
import signal
import time
from datetime import datetime
from pathlib import Path

class EnregistreurUDP(threading.Thread):
    def __init__(self, nom, port_udp, fichier_sortie):
        super().__init__()
        self.nom = nom
        self.port_udp = port_udp
        self.fichier_sortie = fichier_sortie
        self.process = None
        # Timestamp log file
        self.timestamp_file = Path(f"timestamp_{self.nom.replace(' ', '_')}.log")

    def log_timestamp(self, event):
        now = datetime.now().isoformat()
        with self.timestamp_file.open("a") as f:
            f.write(f"{now}\t{event}\n")

    def run(self):
        print(f"[{self.nom}] Connexion au flux UDP port {self.port_udp}...")
        self.log_timestamp("connect")

        pipeline = (
            f'gst-launch-1.0 -e udpsrc port={self.port_udp} '
            f'caps="application/x-rtp, media=video, encoding-name=H264, payload=96" ! '
            f'rtph264depay ! h264parse ! mp4mux ! filesink location={self.fichier_sortie}'
        )

        print(f"[{self.nom}] Pipeline:\n{pipeline}")
    
        self.process = subprocess.Popen(
            shlex.split(pipeline),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
                
        print(f"[{self.nom}] Enregistrement en cours...")
        self.log_timestamp("start")
        self.process.wait()
        print(f"[{self.nom}] Enregistrement terminé.")
        self.log_timestamp("end")
        
    def stopper(self):
        if self.process:
            print(f"[{self.nom}] Arrêt du flux...")
            self.log_timestamp("stop")
            self.process.send_signal(signal.SIGINT)  # Graceful stop
if __name__ == "__main__":
    thread_cam1 = EnregistreurUDP("Caméra 1", 5600, "sortie_cam1.mp4")
    thread_cam2 = EnregistreurUDP("Caméra 2", 5601, "sortie_cam2.mp4")

    thread_cam1.start()
    thread_cam2.start()

    try:
        print("\n>>> Enregistrement en cours... Ctrl+C pour arrêter <<<\n")
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nArrêt demandé...")

    finally:
        thread_cam1.stopper()
        thread_cam2.stopper()

        thread_cam1.join()
        thread_cam2.join()

        print("✅ Terminé proprement")
