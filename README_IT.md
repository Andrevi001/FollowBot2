# FollowBot2

**FollowBot2** è la seconda versione di [FollowBot](https://github.com/Andrevi001/FollowBot). E' un rover 2WD in grado di seguire una specifica persona ed eseguire comandi semplici tramite gesture. 

Le immagini vengono acquisite da una fotocamera collegata a una **Raspberry Pi 5** ed elaborate in locale tramite script **Python** che impiegano modelli **IA** ultra-leggeri dedicati. I dati di tracciamento e movimento calcolati dalla Pi 5 vengono inviati via **UART** a una scheda **ESP32**, che gestisce la cinematica e il controllo dei motori del robot.

---

## Tecnologie e componenti

- **Raspberry Pi 5** per la cattura ed elaborazione immagini
- **ESP32** per la gestione dei movimenti
- **2x Servo 180°** per il meccanismo pan/tilt
- **1x TB6612FNG** per il controllo dei motori
- **2x Motori DC** ridotti per la trazione 2WD
- **1x VL53L0X** sensore per misurare la distanza dal bersaglio
- **1x LM2596** per l'alimentazione del "corpo"
- **1x Convertitore DC-DC 5V 10A** per l'alimentazione PI 5 ed ESP32
- **4x Batterie 18650** per l'alimentazione del sistema
- **Software & Tools**: Python, C++, PlatformIO

---

## Upgrade rispetto a FollowBot

FollowBot è un rover che segue un volto muovendosi nello spazio e tenendosi a una distanza tra 120 cm e 170 cm dal bersaglio. 
L'elaborazione delle immagini è svolta da un server che riceve le immagini catturate dal rover restituendo i dati per il movimento. 

### Altri punti deboli di FollowBot:
- Comportamento imprevedibile in presenza di più volti nel frame.
- Perdita definitiva del tracciamento quando il soggetto usciva dal campo visivo.
- Movimento a scatti del telaio per centrare il target quando il servo di Pan raggiungeva il fine corsa (rotazione improvvisa di 90°).

### Miglioramenti introdotti in FollowBot2:
- **Hardware**: L'integrazione della Raspberry Pi 5 a bordo elimina la dipendenza dal server esterno e dalla rete Wi-Fi, consentendo l'elaborazione in loco. I nuovi motoriduttori garantiscono un movimento più fluido.
- **Software**: Ottimizzazione del controllo cinematico.

### Novità:
- Riconoscimento facciale
- Tracking di spalle
- Gesture control

---

## Versioni

Le funzionalità proposte vengono sviluppate su più versioni.

### Versione 1.0:

In questa release il robot segue un volto rilevato all'interno del frame. 
Come in FollowBot questa versione ha un comportamento imprevedibile quando ci sono più volti. 

Nel rover originale è stato impiegato YuNet per la rilevazione dei volti. In questa versione è stato testato un modello alternativo: MediaPipe/BlazeFace. Confrontando i due modelli dai benchmark risulta che, dopo una taratura del voto di *confidence*, si hanno performance migliori. 

#### Confronto prestazioni modelli (YuNet vs BlazeFace)

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/face_tracking/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/face_tracking/RAM.png) |

| Inference Latency | FPS |
| :---: | :---: |
| ![Inference_Latency_ms](Eye/ModelPerformance/Graphs/face_tracking/Inference.png) | ![fps](Eye/ModelPerformance/Graphs/face_tracking/fps.png) |

#### Considerazioni pratiche ed empiriche:
Nonostante le metriche favorevoli nei benchmark, i test sul campo evidenziano alcune limitazioni rispetto a YuNet:
- L'abbassamento della soglia di *confidence* ha introdotto falsi positivi (ombre o elementi dello sfondo scambiati per volti).
- A medie distanze (2-3 metri) il modello mostra un'accuratezza inferiore rispetto al rilevamento da vicino (< 1 metro).
- La costante per la stima della distanza era tarata sul bounding box di YuNet, risultando meno precisa con le proporzioni restituite da BlazeFace.

### Versione 2.0:
In questa versione il rover non segue più un volto ma una posa rilevata all'interno del frame. 
La posa che verrà tracciata è quella più vicina al centro.

La rilevazione delle pose è delegata a un modello IA specializzato. Per la scelta di questo modello si è svolto un confronto tra 3 modelli:
MediaPipePose, YoLov8Pose e RTMPose. Come si vedrà dal confronto, dando priorità agli fps, MediaPipe pose è la scelta più adeguata.

Questa versione integra l'utilizzo del **multithreading**. I thread sono: il main thread, il thread dedicato alla cattura immagine e il thread dedicato all'inferenza di MediaPipePose. L'integrazione del **multithreading**, come si vede dal confronto, porta a un leggero miglioramento (5% circa, +1fps circa) rispetto alla versione non threaded, a costo di un utilizzo maggiore della CPU. 

#### Confronto prestazioni modelli (MediaPipePose vs YoLov8Pose vs RTMPose)

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/pose_tracking/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/pose_tracking/RAM.png) |

| Inference Latency | FPS |
| :---: | :---: |
| ![Inference_Latency_ms](Eye/ModelPerformance/Graphs/pose_tracking/Inference.png) | ![fps](Eye/ModelPerformance/Graphs/pose_tracking/fps.png) |

#### Confronto prestazioni threaded e non threaded

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/thread_vs_non_thread/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/thread_vs_non_thread/RAM.png) |

| FPS |
| :---: |
| ![fps](Eye/ModelPerformance/Graphs/thread_vs_non_thread/fps.png) |

#### Considerazioni pratiche ed empiriche:
La stima della distanza si basa su misure fatte su più persone alla stessa distanza di **100 cm**. La misura utilizzata è la distanza tra le spalle. L'utilizzo di questa distanza porta a problemi di stima dovuti alla rotazione del bersaglio. Inoltre questa misura non è utilizzabile di profilo. Per evitare questi problemi il rover scarta tutte le misure che stanno sotto una soglia stabilità.

La posa che verrà tracciata è quella più vicina al centro. Questo però significa che se un soggetto diverso dal bersaglio passa davanti al bersaglio, questo diventa il nuovo bersaglio.

### Versione 3.0:
Questa versione integra l'identificazione per confermare il bersaglio e l'utilizzo di un sensore dedicato per determinare la distanza del bersaglio.

L'identificazione avviene a 3 strati: continuità spaziale, identificazione cromatica e infine identificazione facciale.
L'identificazione introduce una fase di imprinting dove il rover rileva e memorizza le caratteristiche rilevanti della persona più vicina al centro del frame. In questa fase il soggetto deve rimanere fermo e libero di occlusioni anche parziali.
Le caratteristiche memorizzate sono il colore medio della maglietta e le caratteristiche del volto.

La continuità spaziale costituisce il primo strato e permette di riconoscere il bersaglio tracciandone la posizione nel frame a partire dall'ultima identificazione avvenuta con successo.
La continuità spaziale libera dal scegliere la posa più vicina al centro per il tracciamento, scegliendo quella più vicina alla posizione precedente.

Il secondo strato, l'idenficazione cromatica serve a ridurre il numero di bersagli eliminando quelli che non hanno magliette di colore simile a quella memorizzata. Questo serve a ridurre il carico nella terza fase di identificazione.

Il terzo strato è L'identificazione facciale. In questa fase si confronta ciascuna posa con i dati facciali memorizzati. Se si ottiene un match si aggiorna la posizione e si torna al primo strato. Se non si ottiene un match si riparte dal secondo strato finche non si ottiene un match.

La distanza non si affida più alle rilevazioni empiriche per stimare la distanza del bersaglio, ma utilizza un sensore **VL53L0X** dedicato a questo scopo.

Poiché le operazioni di misurazione della distanza, in questa implementazione, sono bloccanti, è stato introdotto FreeRTOS per separare l'acquisizione delle distanze dalle attività di controllo del rover. Attualmente sono definiti tre task: aggiornamento dei dati per il movimento, lettura del sensore di distanza e controllo del movimento.

#### Confronto prestazioni Face Identifiers

I seguenti test confrontano tre algoritmi di riconoscimento facciale:

- **LBPH** (Local Binary Patterns Histograms)
- **MACE** (Minimum Average Correlation Energy)
- **SFace** (Modello IA specializzato)

I test sono stati eseguiti utilizzando due diverse risoluzioni delle immagini: `680×480` e `1024×768`.

Sono state raccolte le seguenti metriche:

| Metrica | Descrizione |
|---|---|
| True Positive Rate (TPR) | Percentuale di campioni positivi correttamente identificati. |
| False Positive Rate (FPR) | Percentuale di campioni negativi classificati erroneamente come positivi. |
| Accuracy | Percentuale di classificazioni corrette sul totale dei campioni. |
| Precision | Percentuale di identificazioni positive che risultano corrette. |
| Average TP Score | Punteggio medio ottenuto sui campioni positivi correttamente identificati. |
| Average FP Score | Punteggio medio ottenuto sui campioni negativi classificati erroneamente come positivi. |

---

##### 1. LBPH

LBPH è stato valutato utilizzando due configurazioni della griglia (`4×4` e `8×8`) e due diverse risoluzioni delle immagini.
I risultati sono relativi alla griglia `8×8` sono raccolti utilizzando una soglia personalizzata.

| Configurazione | TPR | FPR | Accuracy | Precision | Avg. TP Score | Avg. FP Score |
|---|---:|---:|---:|---:|---:|---:|
| 4×4 – 680×480 | 0.184 | 0.709 | 0.228 | 0.273 | 0.8171 | 0.8064 |
| 4×4 – 1024×768 | 0.978 | 0.560 | 0.738 | 0.684 | 0.8676 | 0.8097 |
| 8×8 – 680×480 | 0.990 | 0.000 | **0.995** | **1.000** | 0.7241 | N/A |
| 8×8 – 1024×768 | 1.000 | 0.081 | 0.959 | 0.923 | 0.7363 | 0.6576 |

---

##### 2. MACE

Questo algoritmo, nella sua implementzione della libreria **cv2**, non permette di modificare la soglia.

| Risoluzione | TPR | FPR | Accuracy | Precision | Avg. TP Score | Avg. FP Score |
|---|---:|---:|---:|---:|---:|---:|
| 680×480 | 0.670 | 0.000 | 0.849 | 1.000 | N/A | N/A |
| 1024×768 | 0.562 | 0.027 | 0.776 | 0.950 | N/A | N/A |

---

##### 3. SFace

| Risoluzione | TPR | FPR | Accuracy | Precision | Avg. TP Score | Avg. FP Score |
|---|---:|---:|---:|---:|---:|---:|
| 680×480 | 0.995 | 0.870 | 0.584 | 0.559 | 0.6820 | 0.9305 |
| 1024×768 | 1.000 | 0.960 | 0.477 | 0.466 | 0.6252 | 0.9143 |

---

##### Note

- `N/A` indica che il valore non è disponibile o non è stato possibile calcolarlo.
- I punteggi riportati corrispondono ai risultati restituiti dallo script di valutazione.
- I valori di Average TP Score e Average FP Score devono essere interpretati in base al sistema di scoring utilizzato da ciascun algoritmo.

#### Considerazioni empiriche

Un prima implementazione prevedeva di eseguire l'identificazione a ogni frame. Questa soluzione portava a una riduzione degli FPS e un peggioramento del comportamento del rover: il movimento rimaneva sospeso fino a un'identificazione completata con successo, alternando brevi intervalli di movimento a periodi prolungati di inattività.

Con l'introduzione della continuità spaziale si risolve questo problema effettuando la conferma del bersaglio solo quando si ha una collisione di pose.

---

## Uso
1. Accendere il rover.
2. Attendere la conclusione della fase imprinting. Si consiglia di muovere leggermente il volto per avere un identificazione migliore
3. Il robot inizierà a rilevare il corpo e a muoversi in modo autonomo cercando di mantenere una distanza tra **100 cm e 160 cm** dal bersaglio.

---

## REPO
- `/Body`: Codice C++ / PlatformIO per il controllo dei motori (ESP32).
- `/Body/src/MotionState`: Codice che definisce gli stati del rover.
- `/Body/src/Motors`: Codice relativo al controllo delle ruote.
- `/Body/src/Pan_Tilt`: Codice relativo al controllo del meccanismo Pan_Tilt.
- `/Body/src/ToF`: Codice relativo al sensore **VL53L0X**.
- `/Body/src/utils`: Codice utilità che unisce i vari moduli.
- `/Eye`: Codice Python per la computer vision e la gestione della camera (Raspberry Pi 5).
- `/Eye/Distance`: misurazioni a **100 cm** utilizzate per stimare la distanza dal bersaglio.
- `/Eye/ModelPerformance`: Benchmark e grafici sulle prestazioni dei modelli.
- `/Eye/Models`: Modelli IA utilizzati per l'inferenza.
- `/Eye/Identifier`: Codice relativo ai sistemi di identificazione
- `/Eye/TargetDetection`: Codice relativo alla rilevazione delle pose nei frame.
- `/Eye/TargetSelection`: Codice relativo alla selezione del bersaglio.
- `/Eye/TargetTracking`: Codice relativo al tracciamento del bersaglio.

---

## Licenza
Distribuito sotto licenza **MIT**. Vedi il file [`LICENSE`](LICENSE) per i dettagli.