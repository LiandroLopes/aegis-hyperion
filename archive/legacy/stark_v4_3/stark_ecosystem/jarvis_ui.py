"""
╔══════════════════════════════════════════════════════════════╗
║   INTERFACE VISUAL J.A.R.V.I.S. — Círculo animado + Voz      ║
║                                                              ║
║   - Círculo "reagente" que pulsa enquanto ele fala           ║
║   - Vibração suave do núcleo (haptic visual) durante a fala  ║
║   - Histórico de conversas e status dos 3 agentes            ║
║   - Funciona em Windows (nativo), Linux e macOS              ║
║                                                              ║
║ Uso:                                                         ║
║   python jarvis_ui.py                                        ║
╚══════════════════════════════════════════════════════════════╝
"""

import math
import os
import queue
import sys
import threading
import time
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.config import load_config, save_config
from core.voice import speak

# ============================================================================
# ESTADO COMPARTILHADO (thread-safe)
# ============================================================================

class JarvisState:
    """Estado compartilhado entre a UI (main thread) e os agentes (threads)."""

    def __init__(self):
        self.speaking = False          # True = círculo pulsa/vibra
        self.thought = ""              # texto sendo "pensado" pelo Jarvis
        self.log_queue = queue.Queue() # mensagens para o painel de logs
        self.done_callback = None      # chamado quando o time conclui

    def log(self, agent: str, tag: str, text: str):
        self.log_queue.put(f"[{agent}] [{tag}] {text}")


# ============================================================================
# CÍRCULO ANIMADO (Canvas puro, sem imagens externas)
# ============================================================================

class ArcReactor(tk.Canvas):
    """Círculo estilo J.A.R.V.I.S. que pulsa e vibra enquanto fala."""

    def __init__(self, master, size: int = 320):
        super().__init__(master, width=size, height=size,
                         bg="#050a14", highlightthickness=0)
        self.cx = self.cy = size // 2
        self.radius = size // 2 - 20
        self.phase = 0.0
        self._draw_items()
        self.animate()

    def _draw_items(self):
        self.rings = []
        # Anel externo
        r1 = self.radius - 8
        self.rings.append(self.create_oval(
            self.cx - r1, self.cy - r1, self.cx + r1, self.cy + r1,
            outline="#1e90ff", width=3))
        # Anel do núcleo
        r2 = self.radius - 30
        self.rings.append(self.create_oval(
            self.cx - r2, self.cy - r2, self.cx + r2, self.cy + r2,
            outline="#00c8ff", width=2))
        # Segmentos rotativos (anéis pontilhados)
        self.arcs = []
        for i, (width, color) in enumerate([(24, "#4fc3f7"), (18, "#81d4fa"), (12, "#b3e5fc")]):
            arc = self.create_arc(
                self.cx - self.radius + i * 14, self.cy - self.radius + i * 14,
                self.cx + self.radius - i * 14, self.cy + self.radius - i * 14,
                start=0, extent=width, outline=color, width=2, style="arc")
            self.arcs.append(arc)
        # Núcleo sólido
        self.core = self.create_oval(
            self.cx - 14, self.cy - 14, self.cx + 14, self.cy + 14,
            fill="#00e5ff", outline="#80d8ff", width=1)
        self.glow = self.create_oval(
            self.cx - 60, self.cy - 60, self.cx + 60, self.cy + 60,
            outline="#00bcd4", width=1)

    def animate(self, speaking: bool = None):
        self.phase += 0.04 if speaking else 0.015

        # Rotação contínua dos segmentos
        for i, arc in enumerate(self.arcs):
            base = (i * 120 + self.phase * (90 if i % 2 else -90)) % 360
            self.itemconfigure(arc, start=base)

        if speaking:
            # Pulsação + vibração (tremor pequeno e rápido)
            pulse = 1 + 0.08 * math.sin(self.phase * 6)
            jitter_x = 1.5 * math.sin(self.phase * 27)
            jitter_y = 1.5 * math.cos(self.phase * 21)
            glow_r = 60 + 10 * math.sin(self.phase * 6)
        else:
            pulse = 1
            jitter_x = 0
            jitter_y = 0
            glow_r = 55 + 5 * math.sin(self.phase * 1.2)

        # Aplica ao núcleo
        s = 14 * pulse
        self.coords(self.core, self.cx - s + jitter_x, self.cy - s + jitter_y,
                    self.cx + s + jitter_x, self.cy + s + jitter_y)
        self.coords(self.glow, self.cx - glow_r, self.cy - glow_r,
                    self.cx + glow_r, self.cy + glow_r)

        # Muda a cor conforme o estado
        color = "#00e5ff" if not speaking else "#76ff03"  # ciano -> verde ao falar
        self.itemconfigure(self.core, fill=color)

        self.after(16, lambda: self.animate(
            speaking if speaking is not None else self._speaking_flag))

    @property
    def _speaking_flag(self):
        return getattr(self, "is_speaking", False)

    def set_speaking(self, value: bool):
        self.is_speaking = value


# ============================================================================
# TAREFA DOS AGENTES EM THREAD (não congela a interface)
# ============================================================================

def run_agent_pipeline(state: JarvisState, task: str):
    """Executa o fluxo Dev -> Ops -> Sys em background."""
    from agents.devbuilder import create_agent as devbuilder_agent
    from agents.opstester import create_agent as opstester_agent
    from agents.sysorchestrator import create_agent as sysorchestrator_agent
    from core.agent_base import RESET, BOLD, GREEN

    cfg = load_config()

    # Envelope que captura os logs dos agentes para a UI
    class UIAgent:
        def __init__(self, agent, tag):
            self.agent = agent
            self.tag = tag
            agent.out.log = self._log
            agent.out.report = self._report

        def _log(self, text, tag="INFO"):
            line = text.replace(RESET, "").replace(BOLD, "").replace(GREEN, "")
            state.log(self.tag, tag, line)
            return line

        def _report(self, text, speak_it=True):
            self._log(text, "RELATÓRIO")

        def run(self, task):
            return self.agent.run(task)

    try:
        dev = UIAgent(devbuilder_agent(cfg), "DEV")
        ops = UIAgent(opstester_agent(cfg), "OPS")
        sysag = UIAgent(sysorchestrator_agent(cfg), "SYS")

        state.log("SISTEMA", "TAREFA", task)

        state.thought = "DevBuilder desenvolvendo..."
        build = dev.run(task)

        state.thought = "OpsTester testando..."
        tests = ops.run(f"Avalie e teste: {build}")

        state.thought = "SysOrchestrator validando..."
        final = sysag.run(
            f"Valide: DevBuilder: {build}. OpsTester: {tests}. Resuma.")

        state.log("SISTEMA", "CONCLUSÃO", final)
        state.thought = "Tarefa concluída."
    except Exception as e:
        state.log("SISTEMA", "ERRO", str(e))
        state.thought = "Ocorreu um erro. Verifique os logs."
    finally:
        if state.done_callback:
            state.done_callback()


# ============================================================================
# JANELA PRINCIPAL
# ============================================================================

def main():
    cfg = load_config()

    root = tk.Tk()
    root.title("STARK — Assistente J.A.R.V.I.S.")
    root.geometry("480x760")
    root.configure(bg="#050a14")

    # ---------- Círculo ----------
    reactor = ArcReactor(root)
    reactor.pack(pady=15)

    # ---------- Status / pensamento ----------
    thought_var = tk.StringVar(value="Pronto para servir, senhor.")
    tk.Label(root, textvariable=thought_var, fg="#4fc3f7", bg="#050a14",
             font=("Consolas", 11), wraplength=440).pack()

    # ---------- Entrada ----------
    frame = tk.Frame(root, bg="#050a14")
    frame.pack(pady=10)
    entry = tk.Entry(frame, width=42, bg="#0d1b2e", fg="#e0f7fa",
                     insertbackground="#e0f7fa",
                     font=("Consolas", 12), relief="flat", bd=2)
    entry.pack(side="left", padx=5)
    entry.bind("<Return>", lambda e: submit())

    busy = {"value": False}

    def submit():
        if busy["value"]:
            return
        task = entry.get().strip()
        if not task:
            return
        entry.delete(0, "end")
        if task.lower() in ("sair", "exit", "quit"):
            root.destroy()
            return

        busy["value"] = True
        reactor.set_speaking(True)
        entry.configure(state="disabled")
        thought_var.set(f"Processando: {task[:40]}...")

        def worker():
            run_agent_pipeline(state, task)

        threading.Thread(target=worker, daemon=True).start()

    tk.Button(root, text="ENVIAR", command=submit, bg="#1e90ff", fg="white",
              font=("Consolas", 11, "bold"), relief="flat").pack()

    # ---------- Painel de logs ----------
    tk.Label(root, text="LOG DO TIME", fg="#2c3e50", bg="#050a14",
             font=("Consolas", 9)).pack(anchor="w", padx=15)
    log_text = tk.Text(root, height=16, width=55, bg="#0a1424", fg="#9ecbff",
                       font=("Consolas", 8), relief="flat", bd=1,
                       state="disabled")
    log_text.pack(padx=15, pady=5)

    state = JarvisState()

    def poll_logs():
        try:
            while True:
                msg = state.log_queue.get_nowait()
                log_text.configure(state="normal")
                log_text.insert("end", msg + "\n")
                log_text.see("end")
                log_text.configure(state="disabled")
        except queue.Empty:
            pass
        root.after(300, poll_logs)

    poll_logs()

    def on_done():
        busy["value"] = False
        reactor.set_speaking(False)
        entry.configure(state="normal")
        entry.focus()
        thought_var.set("Concluído. O que mais, senhor?")
        if cfg.get("use_voice", True):
            threading.Thread(target=lambda: speak(
                "Tarefa concluída. O que mais, senhor?"), daemon=True).start()

    state.done_callback = on_done

    # ---------- Voz na abertura ----------
    if cfg.get("use_voice", True):
        threading.Thread(target=lambda: speak(
            "Todos os sistemas online. Equipe pronta para servir, senhor."),
                         daemon=True).start()

    root.mainloop()


if __name__ == "__main__":
    main()
