import os
import sys
import time
import urllib.request
import subprocess  # <-- Ajouté pour filtrer les appareils ADB
import uiautomator2 as u2

# ================== COULEURS SYSTEME ==================
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
WHITE = "\033[97m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

TXT_WATCH = "Watch"
TXT_OUVRIR_APP = "Ouvrir app"
TXT_NEXT_VIDEO = "NEXT VIDEO"
GITHUB_URL = "https://raw.githubusercontent.com/MichelPrincy/telebot/main/main.py"

def clear_screen():
    os.system("clear" if os.name != "nt" else "cls")

class PureAutomationBot:
    
    def __init__(self):
        self.d = None
        self.total_cycles = 0
        self.adb_connected = False
        self.device_serial = None
        self.init_device(silent=True)

    def get_real_device_serial(self):
        """Détecte les appareils et ignore explicitement l'émulateur-5554"""
        try:
            # Exécute 'adb devices' et récupère la sortie
            result = subprocess.run(["adb", "devices"], capture_output=True, text=True, check=True)
            lines = result.stdout.strip().split("\n")[1:]  # Ignore la première ligne d'en-tête
            
            for line in lines:
                if not line.strip():
                    continue
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device":
                    serial = parts[0]
                    # On zappe l'émulateur
                    if "emulator" in serial or "5554" in serial:
                        continue
                    return serial  # Retourne le premier vrai appareil trouvé
        except Exception as e:
            print(f"{RED}⚠️ Erreur lors du scan ADB : {e}{RESET}")
        return None

    def init_device(self, silent=False):
        """Initialisation et sélection forcée du vrai appareil"""
        if not silent:
            clear_screen()
            print(f"{CYAN}🔌 Filtrage et connexion à l'appareil physique...{RESET}")
        
        try:
            self.device_serial = self.get_real_device_serial()
            
            if self.device_serial:
                if not silent:
                    print(f"{GREEN}🎯 Vrai appareil détecté : {WHITE}{self.device_serial}{RESET}")
                # Connexion ciblée sur le numéro de série unique du téléphone
                self.d = u2.connect(self.device_serial)
            else:
                if not silent:
                    print(f"{YELLOW}⚠️ Aucun smartphone physique trouvé, tentative globale...{RESET}")
                self.d = u2.connect()

            self.d.implicitly_wait(5.0)
            self.d.settings['operation_delay'] = (0.1, 0.1)
            _ = self.d.info
            self.adb_connected = True
            
            if not silent:
                print(f"{GREEN}✅ Appareil connecté avec succès !{RESET}")
                time.sleep(1.5)
        except Exception as e:
            self.adb_connected = False
            if not silent:
                print(f"{RED}❌ Impossible de se connecter : {e}{RESET}")
                input(f"\n{WHITE}[Appuie sur Entrée]{RESET}")

    def loop_search_text(self, text_to_find, check_interval=5):
        print(f"{CYAN}🔍 Attente du texte : '{text_to_find}'...{RESET}")
        while True:
            if self.d(textContains=text_to_find).exists:
                print(f"{GREEN}🎯 Texte '{text_to_find}' détecté !{RESET}")
                return True
            print(f"{YELLOW}⏳ '{text_to_find}' introuvable. Réessai dans {check_interval}s...{RESET}")
            time.sleep(check_interval)

    def update_script(self):
        clear_screen()
        print(f"{CYAN}☁️  Vérification de la mise à jour sur GitHub...{RESET}")
        try:
            with urllib.request.urlopen(GITHUB_URL, timeout=10) as response:
                if response.status == 200:
                    code = response.read().decode('utf-8')
                    current_file = sys.argv[0]
                    with open(current_file, "w", encoding="utf-8") as f:
                        f.write(code)
                    print(f"\n{GREEN}████████████████████████████████████████{RESET}")
                    print(f"{GREEN}✅ MISE À JOUR INSTALLÉE AVEC SUCCÈS !{RESET}")
                    print(f"{YELLOW}🔄 Relance le script pour appliquer les changements.{RESET}")
                    print(f"{GREEN}████████████████████████████████████████{RESET}")
                    sys.exit(0)
                else:
                    print(f"{RED}❌ Erreur serveur GitHub : Code {response.status}{RESET}")
        except Exception as e:
            print(f"{RED}❌ Échec du téléchargement : {e}{RESET}")
        input(f"\n{WHITE}[Appuie sur Entrée pour revenir au menu]{RESET}")

    def start_farming(self):
        if not self.adb_connected:
            clear_screen()
            print(f"{RED}❌ Erreur : Aucun appareil ADB détecté. Fais un Re-scan d'abord.{RESET}")
            input(f"\n{WHITE}[Appuie sur Entrée]{RESET}")
            return

        clear_screen()
        print(f"{BOLD}{GREEN}🚀 Lancement de l'automation sur {WHITE}{self.device_serial or 'l`appareil'}{RESET}... {RESET}")
        print(f"{DIM}Le script tourne en arrière-plan, reste sur ton navigateur.{RESET}\n")
        
        print(f"{YELLOW}⏱️ Premier lancement : Attente de 30 secondes...{RESET}")
        time.sleep(30)

        self.loop_search_text(TXT_WATCH, check_interval=2)
        self.d(textContains=TXT_WATCH).click()
        print(f"{GREEN}👉 Clic effectué sur '{TXT_WATCH}'{RESET}")
        
        print(f"{YELLOW}⏳ Attente de 10 secondes...{RESET}")
        time.sleep(10)

        while True:
            self.total_cycles += 1
            print(f"\n{BOLD}{CYAN}🔄 --- Début du Cycle #{self.total_cycles} ---{RESET}")

            self.loop_search_text(TXT_OUVRIR_APP, check_interval=5)
            
            print(f"{GREEN}👉 Clic coordonné Play Vidéo -> x:540, y:675{RESET}")
            self.d.click(540, 675)

            print(f"{YELLOW}📺 Visionnage de la vidéo en cours (30 sec)...{RESET}")
            time.sleep(30)

            print(f"{GREEN}👉 Clic -> x:800, y:2110{RESET}")
            self.d.click(800, 2110)
            print(f"{YELLOW}⏳ Attente 4 secondes...{RESET}")
            time.sleep(4)

            print(f"{GREEN}👉 Clic -> x:960, y:760{RESET}")
            self.d.click(960, 760)
            print(f"{YELLOW}⏳ Attente 2 secondes...{RESET}")
            time.sleep(2)

            print(f"{GREEN}👉 Clic -> x:208, y:513{RESET}")
            self.d.click(208, 513)
            print(f"{YELLOW}⏳ Attente 10 secondes...{RESET}")
            time.sleep(10)

            self.loop_search_text(TXT_NEXT_VIDEO, check_interval=2)
            self.d(textContains=TXT_NEXT_VIDEO).click()
            print(f"{GREEN}👉 Clic effectué sur '{TXT_NEXT_VIDEO}'{RESET}")

            print(f"{YELLOW}⏳ Attente de 10 secondes avant le prochain cycle...{RESET}")
            time.sleep(10)

    def main_menu(self):
        while True:
            clear_screen()
            if self.adb_connected:
                adb_status = f"{GREEN}CONNECTÉ ({self.device_serial}){RESET}"
            else:
                adb_status = f"{RED}NON DÉTECTÉ{RESET}"
            
            print(f"""
{BLUE}███╗   ███╗██╗ ██████╗██╗  ██╗
████╗ ████║██║██╔════╝██║  ██║
██╔████╔██║██║██║     ███████║
██║╚██╔╝██║██║██║     ██╔══██║
██║ ╚═╝ ██║██║╚██████╗██║  ██║
╚═╝     ╚═╝╚═╝ ╚═════╝╚═╝  ╚═╝{RESET}
{DIM}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}
{WHITE}🤖 PURE BROWSER BOT V3.1 {DIM}|{RESET} {CYAN}BY MICH{RESET}
{DIM}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}
 📱 Status ADB    : {adb_status}
 🔄 Cycles Execs  : {YELLOW}{self.total_cycles}{RESET}
{DIM}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}
 {WHITE}[1]{RESET} ▶️  LANCER L'AUTOMATION
 {WHITE}[2]{RESET} 🔄  RE-SCAN ADB
 {WHITE}[3]{RESET} ☁️  MISE À JOUR SCRIPT
 {WHITE}[4]{RESET} ❌  QUITTER
{DIM}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}
""")
            choice = input(f"{BOLD}{BLUE}➜ CHOIX : {RESET}")

            if choice == "1":
                self.start_farming()
            elif choice == "2":
                self.init_device(silent=False)
            elif choice == "3":
                self.update_script()
            elif choice == "4":
                print(f"\n{YELLOW}👋 À la prochaine !{RESET}")
                sys.exit(0)

if __name__ == "__main__":
    try:
        bot = PureAutomationBot()
        bot.main_menu()
    except KeyboardInterrupt:
        print(f"\n{RED}🛑 Script interrompu par l'utilisateur.{RESET}")
        sys.exit(0)
