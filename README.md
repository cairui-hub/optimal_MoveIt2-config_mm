# Untersuchung der optimalen MoveIt2-Konfiguration für die Bewegungsplanung mobiler Manipulatoren

## Stichworte
MoveIt2, Bewegungsplanung, mobile Manipulatoren, virtuelle Gelenke, Benchmarking, statistische Modellierung

## Beschreibung
Dank der planaren virtuellen Gelenke lässt sich MoveIt2 auch für mobilen Manipulatoren adaptieren. Dieses Projekt untersucht, wie unterschiedliche Konfigurationskomponenten (u. a. virtuelle Gelenke, IK-Löser, Planungsgruppen, Planer) in MoveIt2 die Bewegungsplanung mobiler Manipulatoren beeinflussen. Ziel ist es, eine optimale Kombination aus Planungsgruppenstruktur und Bewegungsplaner zu identifizieren, um die Planungsleistung (z. B. Erfolgsrate, Planungszeit, Pfadqualität) zu maximieren.

Die Analyse basiert auf der angepassten Benchmark-Infrastruktur von MoveIt2 und nutzt statistische Methoden (z.B. Mixed-Effects-Modelle). Das Projekt richtet sich an Entwickler:innen, Forschende und Anwender:innen von MoveIt2, die ihre MoveIt2-Konfigurationen für mobilen Manipultoren datenbasiert verbessern möchten.
### Merkmale
- Integration von mobilen Basen über virtuelle Gelenke zur Simulation der Basisbewegung
- Auswahl der funktionsfähigen IK-Löser für mobile Manipulatoren
- Anpassung und erfolgreiche Ausführung der Benchmark-Infrastruktur von MoveIt2 für mobile Manipulatoren
- Vergleich verschiedener Planungsgruppenstrukturen (Gesamtplanungsgruppe vs. Kombination von zwei Untergruppen)
- Systematische Evaluation von 23 Planern aus dem OMPL (CHOMP, STOMP und Pilz wurden aus technischen Gründen nicht berücksichtigt)
- Benchmark mit unterschiedlicher mobilen Manipulatoren
- Ergebnisauswertung hauptsächlich mittels statistischer Modellierung (z. B. LMM, GLMM, GAM)

## Visualisierung
Im Folgenden ist eine GIF-Animation, die einen exemplarischen Benchmark-Durchlauf zeigt.  Sie veranschaulicht die Bewegungsplanung des mobilen Manipulators in der Doppelraumszene.

![Benchmark-Demo](benchmark_results/Benchmark-Demo.gif)

## Installation
### Voraussetzungen
- Ubuntu 22.04
- ROS2 Humble
- Python 3.10
- R (≥ 4.3) mit den Paketen `lme4`, `mgcv`, `DHARMa`, `ggplot2` etc.

Die Verwendung von Docker wird empfohlen, da sie eine saubere und reproduzierbare Entwicklungsumgebung gewährleistet.
### Schritte zur Installation (empfohlen über Docker)
1. Repository klonen:
   ```bash
   git clone https://igm-git.igm.rwth-aachen.de/mp_mm/optimal_MoveIt2-Config_mm.git
   cd optimal_MoveIt2-Config_mm
   ```
2. Container erstellen und starten:
   ```bash
   ./create.sh         # Erstinitialisierung
   ./start.sh          # Starte Container und öffne Entwicklungsumgebung
   ```
3. Im geöffneten Container-Terminal Abhängigkeiten installieren, Projekt kompilieren und Umgebung einrichten:
   ```bash
   cd ~/my_ws
   rosdep install --from-paths src --ignore-src -r -y
   colcon build
   source install/setup.bash
   ```
### Schritte zur Installation (direkt auf dem lokalen System)
Falls Sie das Projekt lokal ohne Docker verwenden möchten, beachten Sie bitte:
1. Vorherige Installation von MoveIt2 auf Ihrem System entfernen, um Konflikte zu vermeiden.
2. Repository klonen:
   ```bash
   git clone https://igm-git.igm.rwth-aachen.de/mp_mm/optimal_MoveIt2-Config_mm.git
   ```
3. Abhängigkeiten installieren, Projekt kompilieren und Umgebung einrichten:
   ```bash
   cd ~/optimal_MoveIt2-Config_mm/my_ws
   rosdep install --from-paths src --ignore-src -r -y
   colcon build
   source install/setup.bash
   ```

## Nutzung
### Verzeichnisstruktur
- **`fundament/`**  
  Enthält alle grundlegenden Pakete, darunter:
  - das Modellpaket der mobilen Manipulatoren  
  - die MoveIt2-Pakete  
  - die IK-Löser-Pakete (*bio_ik*, *pick_ik*)  
  - das von mir angepasste Benchmark-Paket von MoveIt2
- **`mm_moveit_config/`**  
  Enthält die MoveIt2-Konfigurationspakete für die mobilen Manipulatoren.
- **`mm_mp_benchmark/`**  
  Enthält alle für das Benchmark benötigten Dateien:
  - **`world/`** – Szenendateien für das Benchmark  
  - **`config/`** – Parameterdateien für das Benchmark  
  - **`scripts/`**  
    - `run_all_benchmarks.py` eignet sich für Benutzer:innen, die Benchmark parallel auf mehrerer Robotern **ohne** laufende Konsolenausgabe ausführen möchten.     
    - Die anderen zwei Skripte zur Extraktion und Auswertung der Benchmark-Logdaten  
  - **`databases/db/`** – MongoDB-Verzeichnis mit gespeicherten Szenen und Bewegungsanfragen  
  - **`launch/`** – eignet sich für die Ausführung des Benchmarks eines einzelnen Roboters **mit** laufende Konsolenausgabe.  
  - **`src/`** – Quellcode zur Szenenveröffentlichung und zur Korrektur von Farbe/Transparenz in RViz2
### Benchmark-Reproduktion
1. **Benchmark-Parameter anpassen**  
   Die Parameterdateien in `mm_mp_benchmark/config/` gemäß gewünschter Konfiguration ändern.
2. **Benchmark ausführen**
   - **Parallel (mehrere Roboter, keine Live-Ausgabe)**  
     Im Skript `run_all_benchmarks.py` kann durch Auskommentieren gesteuert werden, welche Kombinationen aus Robotern und Szenen ausgeführt werden sollen:
     ```bash
     ros2 run mm_mp_benchmark run_all_benchmarks.py
     ```
   - **Einzeln (ein Roboter, mit Live-Ausgabe)**  
     Standardwerte der Parameter `benchmark_yaml`, `scene_name`, `robot_name`, `config_package` in der Datei `mm_mp_benchmark.launch.py` anpassen:
     ```bash
     ros2 launch mm_mp_benchmark mm_mp_benchmark.launch.py
     ```
3. **Ergebnisanalyse**
   - Zuerst Log-Dateien extrahieren und in eine Excel-Datei umwandeln:
     ```bash
     python3 ~/optimal_MoveIt2-Config_mm/my_ws/mm_mp_benchmark/scripts/extract_log_data.py <Pfad_zum_Log-Verzeichnis>
     ```
   - Danach Daten analysieren (zweites Tabellenblatt mit fünf Metriken dient als Grundlage):
     ```bash
     python3 ~/optimal_MoveIt2-Config_mm/my_ws/mm_mp_benchmark/scripts/analysis_data.py <Pfad_zur_Excel-Datei>
     ```
### Eigenes Benchmark-Projekt erstellen
1. Mit dem MoveIt Setup Assistant (siehe meine Masterarbeit) ein Konfigurationspaket für den eigenen Roboter erstellen.
2. Eigene Szenen und Benchmark-Parameterdateien in die entsprechenden Unterordner (`world/`, `config/`) einfügen.
3. Alle Dateien in `databases/db/` löschen und gemäß der [offiziellen MoveIt 2-Dokumentation](https://moveit.picknik.ai/humble/doc/examples/benchmarking/benchmarking_tutorial.html) eigene Szenen und Bewegungsanfragen ablegen.
4. In `mm_mp_benchmark.launch.py` oder `run_all_benchmarks.py` die vier Parameter (`benchmark_yaml`, `scene_name`, `robot_name`, `config_package`) anpassen.
5. Benchmark wie unter *Reproduktion* beschrieben ausführen.

## Unterstützung
Bei Fragen oder Problemen:

E-Mail: xilianglanling@gmail.com

## Beitragende
Das Projekt wurde abgeschlossen, aber Beiträge sind willkommen. Für mögliche Weiterentwicklungen oder Anschlussprojekte kann das Kapitel „Ausblick“ der Masterarbeit als Grundlage dienen.

## Autor:innen und Danksagung
Cairui Gao – Masterarbeit an der RWTH Aachen

Betreuer: Yicheng Yan M.Sc. RWTH Aachen

Besonderer Dank gilt:
  - der offiziellen [MoveIt2-Webseite](https://moveit.picknik.ai/main/index.html) und der ROS2-Community-Forum, die als zentrale Referenzquellen dienten,
  - **Ansari Kashif**, für das öffentlich bereitgestellte [URDF-Modell mobiles Manipulators](https://github.com/kashifansaricodes/mobile_manipulator_ROS2_IK), die als Ausgangspunkt für eigene Anpassungen dienten.
  - **Robotnik Automation**, deren Open-Source Robotermodelle ["rbkairos"](https://github.com/RobotnikAutomation/robotnik_description/tree/humble-devel) als Grundlage verwendet wurden, um die Ergebnisse eines anderen Roboters zu validieren.
  
## Lizenz
Dieses Projekt steht unter der BSD-3-Clause-Lizenz. Sie erlaubt eine freie Nutzung, Modifikation und Weiterverbreitung unter bestimmten Bedingungen.

## Projektstatus
🔒 Abgeschlossen – Dieses Projekt wurde im Rahmen einer Masterarbeit im Jahr 2025 durchgeführt und wird nicht mehr aktiv weiterentwickelt.  
📘 Der Quellcode und die Ergebnisse stehen weiterhin zu Referenz- und Forschungszwecken zur Verfügung.