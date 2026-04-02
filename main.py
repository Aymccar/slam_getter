import biduly
import truc


if __name__ == "__main__":
    
    thread_cam1 = EnregistreurUDP("Caméra 1", 5600, "sortie_cam1.mp4")
    thread_cam2 = EnregistreurUDP("Caméra 2", 5601, "sortie_cam2.mp4")

    thread_cam1.start()
    thread_cam2.start()

    thread_listener = Listener()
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

        print("✅ Terminé proprement")
