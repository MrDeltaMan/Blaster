# main.py

import sys
import time
import json
import select
import os
import socket
import subprocess

# Força o Qt a tentar o Wayland nativo. Se falhar, ele recua para o XWayland (X11) automaticamente.
if "QT_QPA_PLATFORM" not in os.environ:
    os.environ["QT_QPA_PLATFORM"] = "wayland;xcb"

from pathlib import Path
from typing import Dict, List, Optional, Any
from PyQt6.QtGui import QIcon, QTextCursor

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QLineEdit, QComboBox, QListWidget, QDoubleSpinBox,
    QGroupBox, QListWidgetItem, QMessageBox, QSplitter,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QTextEdit
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from evdev import InputDevice, list_devices, ecodes

# ==============================================================================
# 📝 LISTA DE COMANDOS DA COMUNIDADE
# ==============================================================================
COMANDOS_COMUNIDADE = [
    {
        "comando": "blaster://toggle_catraca",
        "descricao": "Função Catraca: Pausa ou retoma instantaneamente todos os atalhos em segundo plano. Envia notificação nativa.",
        "ambiente": "Universal (X11 / Wayland)"
    },
    {
        "comando": "steam steam://open/bigpicture",
        "descricao": "Inicializa a Steam diretamente no Modo Big Picture (interface de console para TV/Gamepad).",
        "ambiente": "Universal (X11 / Wayland)"
    },
    {
        "comando": "flatpak run org.pegasus_frontend.Pegasus",
        "descricao": "Inicializa o Pegasus Frontend em modo tela cheia para navegação com o Gamepad.",
        "ambiente": "Universal (X11 / Wayland)"
    },
    {
        "comando": "pkill -9 -f pegasus",
        "descricao": "Força o encerramento do processo do Pegasus Frontend caso o app trave ou congele.",
        "ambiente": "Universal (X11 / Wayland)"
    },
    # --- CONTROLE DE MÍDIA COM PLAYERCTL (Excelente para passar músicas jogando) ---
    {
        "comando": "playerctl play-pause",
        "descricao": "Reproduzir/Pausar música ou vídeo em segundo plano (Spotify, VLC, Navegador, etc.).",
        "ambiente": "Universal (X11 / Wayland)"
    },
    {
        "comando": "playerctl next",
        "descricao": "Avança para a próxima faixa de música ou vídeo.",
        "ambiente": "Universal (X11 / Wayland)"
    },
    {
        "comando": "playerctl previous",
        "descricao": "Retorna para a faixa de música ou vídeo anterior.",
        "ambiente": "Universal (X11 / Wayland)"
    },
    # --- GERENCIAMENTO DE ÁUDIO ---
    {
        "comando": "wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+",
        "descricao": "Moderno (PipeWire): Aumenta o volume mestre do áudio do sistema em 5%.",
        "ambiente": "Wayland / Modern Linux Mint"
    },
    {
        "comando": "wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-",
        "descricao": "Moderno (PipeWire): Diminui o volume mestre do áudio do sistema em 5%.",
        "ambiente": "Wayland / Modern Linux Mint"
    },
    {
        "comando": "wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle",
        "descricao": "Silencia (Mute) ou reativa o áudio principal do sistema instantaneamente.",
        "ambiente": "Universal (PipeWire)"
    },
    {
        "comando": "pactl set-sink-volume @DEFAULT_SINK@ +5%",
        "descricao": "Legado (PulseAudio): Aumenta o volume mestre do sistema em 5%.",
        "ambiente": "X11 (PulseAudio)"
    },
    {
        "comando": "pactl set-sink-volume @DEFAULT_SINK@ -5%",
        "descricao": "Legado (PulseAudio): Diminui o volume mestre do sistema em 5%.",
        "ambiente": "X11 (PulseAudio)"
    },
    # --- GERENCIAMENTO DE JANELAS ---
    {
        "comando": "ydotool key alt+f4",
        "descricao": "Simula Alt+F4 para fechar a janela ou jogo ativo que estiver em primeiro plano.",
        "ambiente": "Wayland"
    },
    {
        "comando": "wmctrl -c :ACTIVE:",
        "descricao": "Solicita o fechamento gracioso da janela que está atualmente ativa em primeiro plano.",
        "ambiente": "X11"
    },
    {
        "comando": "pkill unclutter || unclutter -idle 0 &",
        "descricao": "Oculta ou mostra o cursor do mouse na tela (útil se o ponteiro travar no meio do jogo).",
        "ambiente": "X11"
    },
    # --- UTILITÁRIOS ---
    {
        "comando": "nemo",
        "descricao": "Abre o gerenciador de arquivos padrão do sistema (Nemo).",
        "ambiente": "Universal (X11 / Wayland)"
    },
    {
        "comando": "gnome-system-monitor",
        "descricao": "Abre o Monitor de Sistema para checar uso de CPU/RAM ou derrubar processos travados.",
        "ambiente": "Universal (X11 / Wayland)"
    }
]

CONFIG_DIR = Path.home() / ".config" / "blaster"
ARQUIVO_CONFIG = CONFIG_DIR / "blaster_config.json"
ARQUIVO_LOG = CONFIG_DIR / "daemon.log"

# Mesmo nome de socket abstrato usado em daemon.py::garantir_instancia_unica().
# Usado aqui só para PERGUNTAR se o daemon está de pé; o bind é sempre liberado em seguida.
NOME_LOCK_DAEMON = "\0blaster_daemon_lock"

PATH_ICONE_OPT = Path("/opt/Blaster/blaster.svg")
PATH_ICONE_FALLBACK = CONFIG_DIR / "blaster.svg"
CAMINHO_ICONE_FINAL = PATH_ICONE_OPT if PATH_ICONE_OPT.exists() else PATH_ICONE_FALLBACK

ESTILO_DARK = """
QWidget {
    background-color: #1E1E2E;
    color: #CDD6F4;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QGroupBox {
    border: 1px solid #313244;
    border-radius: 14px;
    margin-top: 14px;
    font-weight: bold;
    background-color: #1B1B2A;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 10px;
    color: #89B4FA;
}
QLineEdit, QDoubleSpinBox, QComboBox {
    background-color: #313244;
    border: 1px solid #45475A;
    border-radius: 10px;
    padding: 9px 10px;
    color: #CDD6F4;
}
QLineEdit:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #89B4FA;
}
QComboBox::drop-down {
    border-left: 1px solid #45475A;
    width: 24px;
}
QPushButton {
    background-color: #45475A;
    color: #CDD6F4;
    border: none;
    border-radius: 10px;
    padding: 10px 12px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #585B70;
}
QPushButton:pressed {
    background-color: #313244;
}
QListWidget {
    background-color: #181825;
    border: 1px solid #313244;
    border-radius: 12px;
    padding: 6px;
    outline: 0;
}
QListWidget::item {
    padding: 10px;
    margin: 4px 2px;
    border-bottom: 1px solid #313244;
    border-radius: 10px;
}
QListWidget::item:selected {
    background-color: #313244;
    color: #89B4FA;
}
QTextEdit#log_debug {
    background-color: #11111B;
    border: 1px solid #313244;
    border-radius: 12px;
    padding: 8px;
    font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
    font-size: 12px;
}
QScrollBar:vertical {
    background: #181825;
    width: 10px;
    margin: 12px 2px 12px 2px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #45475A;
    min-height: 30px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #585B70;
}
QLabel#subtitle {
    color: #9399B2;
}
QLabel#status_ok {
    color: #A6E3A1;
    font-weight: 700;
}
QLabel#status_bad {
    color: #F38BA8;
    font-weight: 700;
}
QLabel#combo_box {
    font-size: 14px;
    color: #CDD6F4;
    padding: 10px 12px;
    background: #181825;
    border-radius: 10px;
    border: 1px dashed #45475A;
}
QToolTip {
    background-color: #1E1E2E;
    color: #CDD6F4;
    border: 1px solid #45475A;
}
QTabWidget::pane {
    border: 1px solid #313244;
    border-radius: 12px;
    background-color: #1E1E2E;
}
QTabBar::tab {
    background-color: #313244;
    color: #CDD6F4;
    padding: 10px 18px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    margin-right: 4px;
    font-weight: bold;
}
QTabBar::tab:selected {
    background-color: #1E1E2E;
    color: #89B4FA;
    border: 1px solid #313244;
    border-bottom-color: #1E1E2E;
}
QTabBar::tab:hover:!selected {
    background-color: #45475A;
}
QTableWidget {
    background-color: #181825;
    border: 1px solid #313244;
    border-radius: 12px;
    gridline-color: #313244;
    color: #CDD6F4;
    outline: 0;
}
QHeaderView::section {
    background-color: #313244;
    color: #89B4FA;
    padding: 8px;
    border: 1px solid #181825;
    font-weight: bold;
}
QTableWidget::item:selected {
    background-color: #313244;
    color: #CDD6F4;
}
"""

class GamepadListener(QThread):
    botao_pressionado = pyqtSignal(str)
    status_conexao = pyqtSignal(str)

    def __init__(self, device_path: Optional[str] = None):
        super().__init__()
        self.device_path = device_path
        self.rodando = True

    def alterar_dispositivo(self, path: Optional[str]) -> None:
        self.device_path = path

    def run(self) -> None:
        while self.rodando:
            if not self.device_path:
                self.status_conexao.emit("Nenhum controle selecionado")
                for _ in range(10):
                    if not self.rodando:
                        return
                    time.sleep(0.1)
                continue

            try:
                # Resolve links simbólicos (udev por ID) de forma transparente para o evdev
                caminho_aberto = self.device_path
                path_real = os.path.realpath(caminho_aberto) if os.path.islink(caminho_aberto) else caminho_aberto

                dev = InputDevice(path_real)
                self.status_conexao.emit(f"Escutando: {dev.name}")

                lt_pressionado = False
                rt_pressionado = False

                while self.rodando and self.device_path == caminho_aberto:
                    r, _, _ = select.select([dev], [], [], 0.2)
                    if not r:
                        continue

                    for event in dev.read():
                        if event.type == ecodes.EV_KEY and event.value == 1:
                            nome_botao = ecodes.keys.get(event.code, f"KEY_{event.code}")
                            if isinstance(nome_botao, list):
                                nome_botao = nome_botao[0]
                            self.botao_pressionado.emit(str(nome_botao))

                        elif event.type == ecodes.EV_ABS:
                            if event.code == ecodes.ABS_HAT0X and event.value != 0:
                                self.botao_pressionado.emit("DPAD_RIGHT" if event.value == 1 else "DPAD_LEFT")
                            elif event.code == ecodes.ABS_HAT0Y and event.value != 0:
                                self.botao_pressionado.emit("DPAD_DOWN" if event.value == 1 else "DPAD_UP")

                            elif event.code in (ecodes.ABS_Z, getattr(ecodes, "ABS_GAS", -1)):
                                if event.value > 150 and not lt_pressionado:
                                    lt_pressionado = True
                                    self.botao_pressionado.emit("GATILHO_ESQUERDO")
                                elif event.value < 50:
                                    lt_pressionado = False

                            elif event.code in (ecodes.ABS_RZ, getattr(ecodes, "ABS_BRAKE", -1)):
                                if event.value > 150 and not rt_pressionado:
                                    rt_pressionado = True
                                    self.botao_pressionado.emit("GATILHO_DIREITO")
                                elif event.value < 50:
                                    rt_pressionado = False

            except (OSError, FileNotFoundError):
                self.status_conexao.emit("Controle desconectado")
                self.device_path = None
                time.sleep(1)

class DaemonLogTailer(QThread):
    """
    Não conversa com o daemon.py diretamente. Só acompanha o daemon.log (que o daemon já
    escreve sozinho) como um 'tail -f', e reaproveita o mesmo socket abstrato de instância
    única do daemon para checar, de fora, se ele está rodando agora. Assim a aba de debug
    funciona independente de como o daemon foi iniciado (autostart, manual, etc.) e sem
    exigir nenhuma mudança no daemon.py.
    """
    nova_linha = pyqtSignal(str)
    status_daemon = pyqtSignal(bool)

    def __init__(self, caminho_log: Path, parent=None):
        super().__init__(parent)
        self.caminho_log = caminho_log
        self.rodando = True

    @staticmethod
    def daemon_esta_ativo() -> bool:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        try:
            s.bind(NOME_LOCK_DAEMON)
            return False  # conseguiu segurar o lock -> ninguém segurava -> daemon parado
        except OSError:
            return True   # lock já ocupado por outro processo -> daemon rodando
        finally:
            s.close()

    def run(self) -> None:
        posicao = 0
        ultimo_status: Optional[bool] = None

        # Carrega um pouco de histórico ao abrir, pra não começar com a tela em branco
        if self.caminho_log.exists():
            try:
                conteudo = self.caminho_log.read_text(encoding="utf-8", errors="replace")
                for linha in conteudo.splitlines()[-200:]:
                    self.nova_linha.emit(linha)
                posicao = self.caminho_log.stat().st_size
            except OSError:
                pass

        while self.rodando:
            status_atual = self.daemon_esta_ativo()
            if status_atual != ultimo_status:
                self.status_daemon.emit(status_atual)
                ultimo_status = status_atual

            try:
                if self.caminho_log.exists():
                    tamanho_atual = self.caminho_log.stat().st_size
                    if tamanho_atual < posicao:
                        posicao = 0  # log foi rotacionado ou apagado; recomeça do zero
                    if tamanho_atual > posicao:
                        with open(self.caminho_log, "r", encoding="utf-8", errors="replace") as f:
                            f.seek(posicao)
                            trecho = f.read()
                            posicao = f.tell()
                        for linha in trecho.splitlines():
                            if linha.strip():
                                self.nova_linha.emit(linha)
            except OSError:
                pass

            for _ in range(20):  # ~2s no total, fatiado pra reagir rápido ao parar a thread
                if not self.rodando:
                    return
                time.sleep(0.1)

class BlasterApp(QWidget):
    def __init__(self):
        super().__init__()
        self.combo_atual: List[str] = []
        self.gravando: bool = False
        self.atalho_editando_index: Optional[int] = None
        self.init_ui()
        self.iniciar_thread()
        self.iniciar_thread_log()
        self.atualizar_lista_controles()
        self.carregar_dispositivo_salvo()  # FIX: Carrega automaticamente ao iniciar o painel
        self.carregar_atalhos_na_lista_visual()
        self.verificar_e_instalar_autostart()

    def init_ui(self) -> None:
        self.setWindowTitle("Blaster - Gamepad Shortcut Generator")
        if CAMINHO_ICONE_FINAL.exists():
            self.setWindowIcon(QIcon(str(CAMINHO_ICONE_FINAL)))

        self.setMinimumSize(980, 680)
        self.resize(1100, 720)

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(16, 16, 16, 16)
        layout_principal.setSpacing(14)

        barra_topo = QGroupBox("🎮 Conexão do Controle")
        layout_topo = QHBoxLayout(barra_topo)

        self.combo_controles = QComboBox(self)
        self.combo_controles.setMinimumWidth(360)
        self.combo_controles.currentIndexChanged.connect(self.ao_selecionar_controle)
        layout_topo.addWidget(self.combo_controles, 3)

        self.botao_atualizar = QPushButton("Atualizar lista", self)
        self.botao_atualizar.clicked.connect(self.atualizar_lista_controles)
        layout_topo.addWidget(self.botao_atualizar, 1)

        self.label_status = QLabel("Status: Aguardando...", self)
        self.label_status.setObjectName("status_bad")
        layout_topo.addWidget(self.label_status, 2)
        layout_principal.addWidget(barra_topo)

        self.abas = QTabWidget(self)
        self.aba_gerenciador = QWidget()
        self.aba_comunidade = QWidget()
        self.aba_debug = QWidget()

        layout_aba_gerenciador = QVBoxLayout(self.aba_gerenciador)
        layout_aba_gerenciador.setContentsMargins(0, 4, 0, 0)

        layout_aba_comunidade = QVBoxLayout(self.aba_comunidade)
        layout_aba_comunidade.setContentsMargins(12, 16, 12, 12)
        layout_aba_comunidade.setSpacing(14)

        layout_aba_debug = QVBoxLayout(self.aba_debug)
        layout_aba_debug.setContentsMargins(12, 16, 12, 12)
        layout_aba_debug.setSpacing(10)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        painel_lista = QGroupBox("⌨️ Atalhos Mapeados")
        layout_lista_painel = QVBoxLayout(painel_lista)

        self.input_busca = QLineEdit(self)
        self.input_busca.setPlaceholderText("Buscar atalho...")
        self.input_busca.textChanged.connect(self.aplicar_filtro_lista)
        layout_lista_painel.addWidget(self.input_busca)

        self.lista_visual_atalhos = QListWidget(self)
        self.lista_visual_atalhos.itemClicked.connect(self.ao_clicar_para_editar)
        layout_lista_painel.addWidget(self.lista_visual_atalhos, 1)

        self.botao_deletar = QPushButton("Deletar atalho selecionado", self)
        self.botao_deletar.setStyleSheet("background-color: #F38BA8; color: #11111B; font-weight: bold;")
        self.botao_deletar.clicked.connect(self.ao_deletar_atalho)
        layout_lista_painel.addWidget(self.botao_deletar)

        painel_editor = QGroupBox("⚙️ Configuração do Atalho")
        layout_editor = QVBoxLayout(painel_editor)

        layout_editor.addWidget(QLabel("Nome do atalho:", self))
        self.input_nome = QLineEdit(self)
        self.input_nome.setPlaceholderText("Ex: Aumentar volume")
        layout_editor.addWidget(self.input_nome)

        layout_editor.addWidget(QLabel("Combo:", self))
        self.botao_gravar = QPushButton("Gravar combo", self)
        self.botao_gravar.setStyleSheet("background-color: #A6E3A1; color: #11111B; font-weight: bold;")
        self.botao_gravar.clicked.connect(self.alternar_gravacao)
        layout_editor.addWidget(self.botao_gravar)

        self.label_combo_visual = QLabel("Combo atual: (clique em 'Gravar combo')", self)
        self.label_combo_visual.setObjectName("combo_box")
        layout_editor.addWidget(self.label_combo_visual)

        layout_editor.addWidget(QLabel("Cooldown (segundos):", self))
        self.input_cooldown = QDoubleSpinBox(self)
        self.input_cooldown.setRange(0.01, 5.0)
        self.input_cooldown.setSingleStep(0.05)
        self.input_cooldown.setValue(0.40)
        layout_editor.addWidget(self.input_cooldown)

        layout_editor.addWidget(QLabel("Comando do terminal:", self))
        self.input_comando = QLineEdit(self)
        layout_editor.addWidget(self.input_comando)

        layout_botoes_acao = QHBoxLayout()
        self.botao_salvar = QPushButton("Salvar atalho", self)
        self.botao_salvar.setStyleSheet("background-color: #89B4FA; color: #11111B; font-weight: bold; font-size: 14px;")
        self.botao_salvar.clicked.connect(self.ao_salvar_atalho)
        layout_botoes_acao.addWidget(self.botao_salvar, stretch=3)

        self.botao_limpar_selecao = QPushButton("Cancelar edição", self)
        self.botao_limpar_selecao.setStyleSheet("background-color: #585B70; color: #CDD6F4;")
        self.botao_limpar_selecao.clicked.connect(self.resetar_modo_criacao)
        self.botao_limpar_selecao.setVisible(False)
        layout_botoes_acao.addWidget(self.botao_limpar_selecao, stretch=1)

        layout_editor.addLayout(layout_botoes_acao)

        splitter.addWidget(painel_lista)
        splitter.addWidget(painel_editor)
        splitter.setSizes([420, 560])
        layout_aba_gerenciador.addWidget(splitter)

        lbl_comunidade_titulo = QLabel("Selecione um comando pronto abaixo para preencher automaticamente o construtor:", self)
        lbl_comunidade_titulo.setObjectName("subtitle")
        layout_aba_comunidade.addWidget(lbl_comunidade_titulo)

        self.tabela_comunidade = QTableWidget(len(COMANDOS_COMUNIDADE), 3, self)
        self.tabela_comunidade.setHorizontalHeaderLabels(["Comando em Shell", "Descrição da Função", "Ambiente Recomendado"])

        # 1. Ativa a quebra automática de texto para textos longos
        self.tabela_comunidade.setWordWrap(True)

        self.tabela_comunidade.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela_comunidade.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tabela_comunidade.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela_comunidade.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela_comunidade.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        for i, item in enumerate(COMANDOS_COMUNIDADE):
            self.tabela_comunidade.setItem(i, 0, QTableWidgetItem(item["comando"]))
            self.tabela_comunidade.setItem(i, 1, QTableWidgetItem(item["descricao"]))
            self.tabela_comunidade.setItem(i, 2, QTableWidgetItem(item["ambiente"]))

        # 2. Força o recálculo da altura de cada linha após o preenchimento dos textos quebrados
        self.tabela_comunidade.resizeRowsToContents()

        layout_aba_comunidade.addWidget(self.tabela_comunidade)

        self.btn_injetar = QPushButton("Injetar comando selecionado no Construtor de Atalhos 📥", self)
        self.btn_injetar.setStyleSheet("background-color: #A6E3A1; color: #11111B; font-weight: bold; font-size: 13px;")
        self.btn_injetar.clicked.connect(self.injetar_comando_comunidade)
        layout_aba_comunidade.addWidget(self.btn_injetar)

        # --- Aba Debug: status do daemon + acompanhamento do daemon.log em tempo real ---
        barra_status_debug = QHBoxLayout()

        self.label_status_daemon = QLabel("● Verificando daemon...", self)
        self.label_status_daemon.setObjectName("status_bad")
        barra_status_debug.addWidget(self.label_status_daemon, 3)

        self.botao_limpar_log = QPushButton("Limpar tela", self)
        self.botao_limpar_log.clicked.connect(lambda: self.texto_log.clear())
        barra_status_debug.addWidget(self.botao_limpar_log, 1)

        self.botao_abrir_log = QPushButton("Abrir arquivo de log", self)
        self.botao_abrir_log.clicked.connect(self.abrir_arquivo_log)
        barra_status_debug.addWidget(self.botao_abrir_log, 1)

        layout_aba_debug.addLayout(barra_status_debug)

        self.texto_log = QTextEdit(self)
        self.texto_log.setObjectName("log_debug")
        self.texto_log.setReadOnly(True)
        layout_aba_debug.addWidget(self.texto_log, 1)

        self.abas.addTab(self.aba_gerenciador, "🛠️ Gerenciador")
        self.abas.addTab(self.aba_comunidade, "📚 Lista da Comunidade")
        self.abas.addTab(self.aba_debug, "🐞 Debug")
        layout_principal.addWidget(self.abas, 1)

        self.label_aviso_daemon = QLabel("", self)
        self.label_aviso_daemon.setWordWrap(True)
        layout_principal.addWidget(self.label_aviso_daemon)

    def verificar_e_instalar_autostart(self) -> None:
        pasta_autostart = Path.home() / ".config" / "autostart"
        pasta_autostart.mkdir(parents=True, exist_ok=True)
        arquivo_desktop = pasta_autostart / "blaster_daemon.desktop"
        caminho_daemon = Path(__file__).resolve().parent / "daemon.py"

        conteudo_autostart = f"""[Desktop Entry]
Type=Application
Exec=python3 {caminho_daemon}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
Name=Blaster Daemon
Comment=Motor de atalhos de controle para segundo plano
Icon={CAMINHO_ICONE_FINAL}
X-GNOME-Autostart-Delay=5
"""
        if not arquivo_desktop.exists():
            try:
                arquivo_desktop.write_text(conteudo_autostart, encoding="utf-8")
                self.label_aviso_daemon.setText("⚠️ Daemon adicionado à inicialização. Reinicie para rodar em segundo plano.")
                self.label_aviso_daemon.setStyleSheet("padding: 12px; background-color: #313244; border-radius: 10px; border-left: 4px solid #FAB387;")
            except Exception as e:
                self.label_aviso_daemon.setText(f"Erro ao criar autostart: {e}")
        else:
            self.label_aviso_daemon.setText("ℹ️ O Blaster Daemon já está configurado para iniciar com o sistema.")
            self.label_aviso_daemon.setStyleSheet("padding: 12px; background-color: #313244; border-radius: 10px; border-left: 4px solid #89B4FA;")

    def ler_configuracoes(self) -> Dict[str, Any]:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        if ARQUIVO_CONFIG.exists():
            try:
                dados = json.loads(ARQUIVO_CONFIG.read_text(encoding="utf-8"))
                # Migração: versões antigas guardavam os atalhos na chave "macros".
                # O arquivo só é regravado no próximo salvamento; o daemon aceita as duas chaves.
                if "macros" in dados:
                    antigos = dados.pop("macros")
                    dados.setdefault("atalhos", antigos)
                return dados
            except json.JSONDecodeError:
                pass
        return {"gamepad_path": None, "atalhos": []}

    def salvar_configuracoes(self, dados: Dict[str, Any]) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        ARQUIVO_CONFIG.write_text(json.dumps(dados, indent=4, ensure_ascii=False), encoding="utf-8")

    def formato_combo(self, combo: List[str]) -> str:
        return " + ".join(combo) if combo else "—"

    def carregar_atalhos_na_lista_visual(self) -> None:
        self.lista_visual_atalhos.clear()
        atalhos = self.ler_configuracoes().get("atalhos", [])
        filtro = self.input_busca.text().strip().lower()

        for idx, atalho in enumerate(atalhos):
            nome = atalho.get("nome", "Sem nome")
            combo = atalho.get("combo", [])
            comando = atalho.get("comando", "")

            if filtro and filtro not in f"{nome} {comando} {' '.join(combo)}".lower():
                continue

            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, idx)
            item.setText(f"{nome} ({atalho.get('cooldown', 0.4):.2f}s)\n➔ {self.formato_combo(combo)}")
            item.setToolTip(f"Comando: {comando}")
            self.lista_visual_atalhos.addItem(item)

    def aplicar_filtro_lista(self) -> None:
        self.carregar_atalhos_na_lista_visual()

    def ao_clicar_para_editar(self, item: QListWidgetItem) -> None:
        idx = item.data(Qt.ItemDataRole.UserRole)
        atalhos = self.ler_configuracoes().get("atalhos", [])

        if 0 <= idx < len(atalhos):
            atalho = atalhos[idx]
            self.atalho_editando_index = idx
            self.input_nome.setText(atalho.get("nome", ""))
            self.input_comando.setText(atalho.get("comando", ""))
            self.input_cooldown.setValue(atalho.get("cooldown", 0.4))
            self.combo_atual = list(atalho.get("combo", []))
            self.label_combo_visual.setText(f"Combo carregado: {self.formato_combo(self.combo_atual)}")

            self.botao_salvar.setText("Atualizar atalho")
            self.botao_salvar.setStyleSheet("background-color: #FAB387; color: #11111B; font-weight: bold;")
            self.botao_limpar_selecao.setVisible(True)

    def resetar_modo_criacao(self) -> None:
        self.input_nome.clear()
        self.input_comando.clear()
        self.input_cooldown.setValue(0.40)
        self.combo_atual.clear()
        self.atalho_editando_index = None
        self.gravando = False
        self.label_combo_visual.setText("Combo atual: (clique em 'Gravar combo')")
        self.lista_visual_atalhos.clearSelection()

        self.botao_salvar.setText("Salvar atalho")
        self.botao_salvar.setStyleSheet("background-color: #89B4FA; color: #11111B; font-weight: bold;")
        self.botao_limpar_selecao.setVisible(False)
        self.botao_gravar.setText("Gravar combo")
        self.botao_gravar.setStyleSheet("background-color: #A6E3A1; color: #11111B; font-weight: bold;")

    def injetar_comando_comunidade(self) -> None:
        linha_selecionada = self.tabela_comunidade.currentRow()
        if linha_selecionada < 0:
            QMessageBox.warning(self, "Aviso", "Por favor, selecione uma linha da tabela primeiro!")
            return

        comando = self.tabela_comunidade.item(linha_selecionada, 0).text()
        descricao = self.tabela_comunidade.item(linha_selecionada, 1).text()

        self.abas.setCurrentIndex(0)
        self.resetar_modo_criacao()

        if comando == "blaster://toggle_catraca":
            self.input_nome.setText("Trava Geral (Catraca)")
        else:
            nome_sugerido = descricao[:25] + ("..." if len(descricao) > 25 else "")
            self.input_nome.setText(nome_sugerido)

        self.input_comando.setText(comando)

    def ao_salvar_atalho(self) -> None:
        nome = self.input_nome.text().strip()
        comando = self.input_comando.text().strip()

        if not nome or not self.combo_atual or not comando:
            QMessageBox.warning(self, "Aviso", "Preencha todos os campos antes de salvar.")
            return

        dados = self.ler_configuracoes()
        novo_atalho = {
            "nome": nome,
            "combo": self.combo_atual,
            "comando": comando,
            "cooldown": round(self.input_cooldown.value(), 2)
        }

        if self.atalho_editando_index is not None:
            dados["atalhos"][self.atalho_editando_index] = novo_atalho
        else:
            dados.setdefault("atalhos", []).append(novo_atalho)

        if hasattr(self, "thread_gamepad") and self.thread_gamepad.device_path:
            dados["gamepad_path"] = self.thread_gamepad.device_path

        self.salvar_configuracoes(dados)
        self.resetar_modo_criacao()
        self.carregar_atalhos_na_lista_visual()

    def ao_deletar_atalho(self) -> None:
        item = self.lista_visual_atalhos.currentItem()
        if not item:
            return

        idx = item.data(Qt.ItemDataRole.UserRole)
        dados = self.ler_configuracoes()

        if 0 <= idx < len(dados.get("atalhos", [])):
            res = QMessageBox.question(
                self, "Confirmar", "Deletar este atalho?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if res == QMessageBox.StandardButton.Yes:
                self.resetar_modo_criacao()
                dados["atalhos"].pop(idx)
                self.salvar_configuracoes(dados)
                self.carregar_atalhos_na_lista_visual()

    def iniciar_thread(self) -> None:
        self.thread_gamepad = GamepadListener()
        self.thread_gamepad.botao_pressionado.connect(self.receber_input_controle)
        self.thread_gamepad.status_conexao.connect(self.atualizar_status_conexao)
        self.thread_gamepad.start()

    def iniciar_thread_log(self) -> None:
        self.thread_log = DaemonLogTailer(ARQUIVO_LOG)
        self.thread_log.nova_linha.connect(self.ao_receber_linha_log)
        self.thread_log.status_daemon.connect(self.ao_atualizar_status_daemon)
        self.thread_log.start()

    def ao_atualizar_status_daemon(self, ativo: bool) -> None:
        if ativo:
            self.label_status_daemon.setText("● Daemon rodando em segundo plano")
            self.label_status_daemon.setObjectName("status_ok")
        else:
            self.label_status_daemon.setText("● Daemon parado (nenhum atalho será executado)")
            self.label_status_daemon.setObjectName("status_bad")
        self.label_status_daemon.style().unpolish(self.label_status_daemon)
        self.label_status_daemon.style().polish(self.label_status_daemon)

    def ao_receber_linha_log(self, linha: str) -> None:
        cor = "#CDD6F4"
        if "[WARNING]" in linha:
            cor = "#FAB387"
        elif "[ERROR]" in linha or "[CRITICAL]" in linha:
            cor = "#F38BA8"
        # "Executando macro" é a mensagem das versões antigas do daemon (ainda presente em logs antigos)
        elif "Executando atalho" in linha or "Executando macro" in linha:
            cor = "#A6E3A1"
        elif "Conectado com sucesso" in linha:
            cor = "#89B4FA"

        linha_segura = linha.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.texto_log.append(f'<span style="color:{cor};">{linha_segura}</span>')
        self._aparar_historico_log()

        barra = self.texto_log.verticalScrollBar()
        barra.setValue(barra.maximum())

    def _aparar_historico_log(self, limite: int = 1000) -> None:
        """Mantém só as últimas `limite` linhas na tela, pra não crescer pra sempre em sessões longas."""
        doc = self.texto_log.document()
        excesso = doc.blockCount() - limite
        if excesso <= 0:
            return
        cursor = QTextCursor(doc)
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        for _ in range(excesso):
            cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
            cursor.removeSelectedText()
            cursor.deleteChar()

    def abrir_arquivo_log(self) -> None:
        try:
            subprocess.Popen(["xdg-open", str(ARQUIVO_LOG)])
        except Exception:
            QMessageBox.information(self, "Arquivo de log", f"O log está em:\n{ARQUIVO_LOG}")

    def atualizar_lista_controles(self) -> None:
        self.combo_controles.blockSignals(True)
        self.combo_controles.clear()
        self.combo_controles.addItem("Selecione um dispositivo...", None)

        controles_adicionados = set()

        # FIX 1: Varre primeiro os caminhos persistentes estáveis por ID do udev
        caminhos_estaveis = Path("/dev/input/by-id")
        if caminhos_estaveis.exists():
            for p in caminhos_estaveis.iterdir():
                try:
                    dev = InputDevice(str(p))
                    caps = dev.capabilities().get(ecodes.EV_KEY, [])
                    if ecodes.BTN_GAMEPAD in caps or "gamepad" in dev.name.lower() or "controller" in dev.name.lower():
                        self.combo_controles.addItem(f"✨ {dev.name} [by-id]", str(p))
                        controles_adicionados.add(dev.name)
                except Exception:
                    continue

        # Fallback tradicional para arquivos eventX comuns do kernel
        for path in list_devices():
            try:
                dev = InputDevice(path)
                if dev.name not in controles_adicionados:
                    caps = dev.capabilities().get(ecodes.EV_KEY, [])
                    if ecodes.BTN_GAMEPAD in caps or "gamepad" in dev.name.lower() or "controller" in dev.name.lower():
                        self.combo_controles.addItem(f"🎮 {dev.name} ({path})", path)
            except Exception:
                pass

        self.combo_controles.blockSignals(False)

    def carregar_dispositivo_salvo(self) -> None:
        """ FIX 2: Busca a configuração salva e injeta de volta na UI para não ter que pegar no tranco """
        dados = self.ler_configuracoes()
        path_salvo = dados.get("gamepad_path")
        if path_salvo:
            idx = self.combo_controles.findData(path_salvo)
            if idx != -1:
                self.combo_controles.setCurrentIndex(idx)

    def ao_selecionar_controle(self, index: int) -> None:
        path = self.combo_controles.itemData(index)
        if hasattr(self, "thread_gamepad"):
            self.thread_gamepad.alterar_dispositivo(path)

        # FIX 3: Salva dinamicamente a alteração da combo box direto no JSON ao mudar de controle
        if path:
            dados = self.ler_configuracoes()
            dados["gamepad_path"] = path
            self.salvar_configuracoes(dados)

    def atualizar_status_conexao(self, texto: str) -> None:
        self.label_status.setText(f"Status: {texto}")
        self.label_status.setObjectName("status_ok" if "Escutando" in texto else "status_bad")
        self.label_status.style().unpolish(self.label_status)
        self.label_status.style().polish(self.label_status)

    def alternar_gravacao(self) -> None:
        self.gravando = not self.gravando
        if self.gravando:
            self.combo_atual.clear()
            self.label_combo_visual.setText("Combo: [gravando...]")
            self.botao_gravar.setText("Parar gravação")
            self.botao_gravar.setStyleSheet("background-color: #F38BA8; color: #11111B; font-weight: bold;")
        else:
            self.botao_gravar.setText("Gravar combo")
            self.botao_gravar.setStyleSheet("background-color: #A6E3A1; color: #11111B; font-weight: bold;")
            self.label_combo_visual.setText(
                f"Combo: {self.formato_combo(self.combo_atual)}" if self.combo_atual else "Combo atual: vazio"
            )

    def receber_input_controle(self, nome_botao: str) -> None:
        if self.gravando and nome_botao not in self.combo_atual:
            self.combo_atual.append(nome_botao)
            self.label_combo_visual.setText(f"Combo: {self.formato_combo(self.combo_atual)}")

    def closeEvent(self, event) -> None:
        if hasattr(self, "thread_gamepad"):
            self.thread_gamepad.rodando = False
            self.thread_gamepad.wait(1500)
        if hasattr(self, "thread_log"):
            self.thread_log.rodando = False
            self.thread_log.wait(1500)
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("blaster")
    app.setDesktopFileName("blaster")
    app.setStyleSheet(ESTILO_DARK)

    if CAMINHO_ICONE_FINAL.exists():
        app.setWindowIcon(QIcon(str(CAMINHO_ICONE_FINAL)))

    janela = BlasterApp()
    janela.show()
    sys.exit(app.exec())
