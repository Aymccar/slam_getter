import biduly
import truc
import time


if __name__ == "__main__":
    
    thread_cam1 = biduly.EnregistreurUDP("Caméra left", 5600, "sortie_left.mp4")
    thread_cam2 = biduly.EnregistreurUDP("Caméra right", 5601, "sortie_right.mp4")

    thread_cam1.start()
    thread_cam2.start()

    thread_listener = truc.Listener()
    thread_listener.start()
    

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
