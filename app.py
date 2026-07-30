from __future__ import annotations

import json
import os
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from adaptive_archive.clients import ModelClients
from adaptive_archive.config import Settings, application_dir, ensure_work_directories
from adaptive_archive.learning import learn_profile
from adaptive_archive.production import run_production
from adaptive_archive.profile import load_profile


class AdaptiveArchiveApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ContractArchiveAI · 自适应档案归类")
        self.root.geometry("1120x760")
        self.root.minsize(920, 650)
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()
        self.stop_event = threading.Event()

        base = application_dir()
        work_dirs = ensure_work_directories(base)
        self.zhipu_key = tk.StringVar(value=os.getenv("ZHIPU_API_KEY", ""))
        self.deepseek_key = tk.StringVar(value=os.getenv("DEEPSEEK_API_KEY", ""))
        self.profile_model = tk.StringVar(
            value=os.getenv("DEEPSEEK_PROFILE_MODEL", "deepseek-v4-pro")
        )
        self.fast_model = tk.StringVar(
            value=os.getenv("DEEPSEEK_FAST_MODEL", "deepseek-v4-flash")
        )
        self.organization = tk.StringVar(value="")
        self.sample_dir = tk.StringVar(value=str(work_dirs["samples"]))
        self.profile_path = tk.StringVar(
            value=str(work_dirs["profiles"] / "organization_profile.json")
        )
        self.input_dir = tk.StringVar(value=str(work_dirs["input"]))
        self.output_dir = tk.StringVar(value=str(work_dirs["output"]))
        self.copy_source = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value=f"就绪 · 工作目录：{base}")

        self._style()
        self._build()
        self.root.after(120, self._drain)

    def _style(self):
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 20, "bold"))
        style.configure("Hint.TLabel", foreground="#667085")
        style.configure("Primary.TButton", font=("Microsoft YaHei UI", 11, "bold"), padding=(18, 9))

    def _build(self):
        header = ttk.Frame(self.root, padding=(22, 16, 22, 8))
        header.pack(fill="x")
        ttk.Label(header, text="ContractArchiveAI", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="先从组织样本学习，再用快速模型批量归档",
            style="Hint.TLabel",
        ).pack(anchor="w")

        keys = ttk.LabelFrame(self.root, text=" 模型配置 ", padding=12)
        keys.pack(fill="x", padx=20, pady=8)
        for column in (1, 3):
            keys.columnconfigure(column, weight=1)
        ttk.Label(keys, text="智谱 API Key").grid(row=0, column=0, sticky="w")
        ttk.Entry(keys, textvariable=self.zhipu_key, show="•").grid(
            row=0, column=1, sticky="ew", padx=(8, 18)
        )
        ttk.Label(keys, text="DeepSeek API Key").grid(row=0, column=2, sticky="w")
        ttk.Entry(keys, textvariable=self.deepseek_key, show="•").grid(
            row=0, column=3, sticky="ew", padx=(8, 0)
        )
        ttk.Label(keys, text="样本学习模型").grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Entry(keys, textvariable=self.profile_model).grid(
            row=1, column=1, sticky="ew", padx=(8, 18), pady=(8, 0)
        )
        ttk.Label(keys, text="日常生产模型").grid(row=1, column=2, sticky="w", pady=(8, 0))
        ttk.Entry(keys, textvariable=self.fast_model).grid(
            row=1, column=3, sticky="ew", padx=(8, 0), pady=(8, 0)
        )

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=20, pady=8)
        learn_tab = ttk.Frame(notebook, padding=16)
        production_tab = ttk.Frame(notebook, padding=16)
        notebook.add(learn_tab, text="  ① 组织样本学习  ")
        notebook.add(production_tab, text="  ② 日常批量归档  ")
        self._build_learning_tab(learn_tab)
        self._build_production_tab(production_tab)

        footer = ttk.Frame(self.root, padding=(20, 0, 20, 14))
        footer.pack(fill="x")
        ttk.Label(footer, textvariable=self.status).pack(side="left")
        self.progress = ttk.Progressbar(footer, mode="indeterminate", length=240)
        self.progress.pack(side="right")

    def _path_row(self, parent, row, label, variable, save=False, open_file=False):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=7)
        ttk.Entry(parent, textvariable=variable).grid(
            row=row, column=1, sticky="ew", padx=10, pady=7
        )
        if open_file:
            command = lambda: self._choose_open(variable)
        elif save:
            command = lambda: self._choose_save(variable)
        else:
            command = lambda: self._choose_dir(variable)
        ttk.Button(parent, text="浏览…", command=command).grid(row=row, column=2)

    def _build_learning_tab(self, tab):
        tab.columnconfigure(1, weight=1)
        ttk.Label(tab, text="组织名称/标签").grid(row=0, column=0, sticky="w", pady=7)
        ttk.Entry(tab, textvariable=self.organization).grid(
            row=0, column=1, sticky="ew", padx=10, pady=7
        )
        self._path_row(tab, 1, "样本 PDF 目录", self.sample_dir)
        self._path_row(tab, 2, "画像保存位置", self.profile_path, save=True)
        ttk.Label(
            tab,
            text="建议准备 50–100 份具有代表性的文件。模型将分批归纳，不会把全部文档一次塞入上下文。",
            style="Hint.TLabel",
        ).grid(row=3, column=1, sticky="w", padx=10, pady=5)
        self.learn_button = ttk.Button(
            tab, text="开始学习并生成组织画像", command=self.start_learning,
            style="Primary.TButton"
        )
        self.learn_button.grid(row=4, column=1, sticky="w", padx=10, pady=12)
        self.learn_log = self._log_box(tab)
        self.learn_log.grid(row=5, column=0, columnspan=3, sticky="nsew", pady=(8, 0))
        tab.rowconfigure(5, weight=1)

    def _build_production_tab(self, tab):
        tab.columnconfigure(1, weight=1)
        self._path_row(tab, 0, "组织画像 JSON", self.profile_path, open_file=True)
        self._path_row(tab, 1, "待处理 PDF 目录", self.input_dir)
        self._path_row(tab, 2, "归档输出目录", self.output_dir)
        ttk.Checkbutton(
            tab, text="复制源文件（推荐）", variable=self.copy_source
        ).grid(row=3, column=1, sticky="w", padx=10, pady=5)
        controls = ttk.Frame(tab)
        controls.grid(row=4, column=1, sticky="w", padx=10, pady=12)
        self.run_button = ttk.Button(
            controls, text="启动日常批量归档", command=self.start_production,
            style="Primary.TButton"
        )
        self.run_button.pack(side="left")
        ttk.Button(
            controls, text="完成当前文件后停止", command=self.stop_event.set
        ).pack(side="left", padx=10)
        self.production_log = self._log_box(tab)
        self.production_log.grid(row=5, column=0, columnspan=3, sticky="nsew", pady=(8, 0))
        tab.rowconfigure(5, weight=1)

    @staticmethod
    def _log_box(parent):
        return tk.Text(
            parent, wrap="word", font=("Consolas", 9), background="#101828",
            foreground="#e6edf3", relief="flat"
        )

    def _choose_dir(self, variable: tk.StringVar):
        value = filedialog.askdirectory(initialdir=variable.get() or str(application_dir()))
        if value:
            variable.set(value)

    def _choose_save(self, variable: tk.StringVar):
        current = Path(variable.get()).expanduser()
        current.parent.mkdir(parents=True, exist_ok=True)
        value = filedialog.asksaveasfilename(
            initialdir=str(current.parent),
            initialfile=current.name,
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
        )
        if value:
            variable.set(value)

    def _choose_open(self, variable: tk.StringVar):
        current = Path(variable.get()).expanduser()
        initial_dir = current.parent if current.parent.is_dir() else application_dir()
        value = filedialog.askopenfilename(
            initialdir=str(initial_dir),
            filetypes=[("JSON", "*.json")],
        )
        if value:
            variable.set(value)

    def _settings(self) -> Settings:
        return Settings(
            zhipu_api_key=self.zhipu_key.get().strip(),
            deepseek_api_key=self.deepseek_key.get().strip(),
            profile_model=self.profile_model.get().strip(),
            fast_model=self.fast_model.get().strip(),
            copy_source=self.copy_source.get(),
        )

    def _clients(self, settings: Settings) -> ModelClients:
        return ModelClients(settings, logger=lambda text: self.events.put(("log", text)))

    def start_learning(self):
        sample_dir = Path(self.sample_dir.get())
        if not sample_dir.is_dir():
            messagebox.showerror("目录无效", "请选择有效的样本目录")
            return
        settings = self._settings()
        profile_path = Path(self.profile_path.get())
        organization = self.organization.get().strip()
        self._start_busy("正在学习组织样本…")
        threading.Thread(
            target=self._learn_worker,
            args=(settings, sample_dir, profile_path, organization),
            daemon=True,
        ).start()

    def _learn_worker(
        self,
        settings: Settings,
        sample_dir: Path,
        profile_path: Path,
        organization: str,
    ):
        try:
            clients = self._clients(settings)
            profile = learn_profile(
                sample_dir,
                profile_path,
                clients,
                settings,
                organization,
                logger=lambda text: self.events.put(("learn_log", text)),
            )
            self.events.put(("done", f"画像生成完成，共 {len(profile['taxonomy'])} 个分类"))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def start_production(self):
        profile_path = Path(self.profile_path.get())
        try:
            profile = load_profile(profile_path)
        except Exception as exc:
            messagebox.showerror("画像无效", str(exc))
            return
        input_dir = Path(self.input_dir.get())
        output_dir = Path(self.output_dir.get())
        if not input_dir.is_dir():
            messagebox.showerror("目录无效", "请选择有效的待处理目录")
            return
        settings = self._settings()
        self.stop_event.clear()
        self._start_busy("正在执行日常归档…")
        threading.Thread(
            target=self._production_worker,
            args=(settings, profile, input_dir, output_dir),
            daemon=True,
        ).start()

    def _production_worker(
        self,
        settings: Settings,
        profile: dict,
        input_dir: Path,
        output_dir: Path,
    ):
        try:
            clients = self._clients(settings)
            counts = run_production(
                input_dir,
                output_dir,
                profile,
                clients,
                settings,
                logger=lambda text: self.events.put(("production_log", text)),
                should_stop=self.stop_event.is_set,
            )
            self.events.put(("done", "处理完成：" + json.dumps(counts, ensure_ascii=False)))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def _start_busy(self, text):
        self.status.set(text)
        self.progress.start(12)
        self.learn_button.configure(state="disabled")
        self.run_button.configure(state="disabled")

    def _finish_busy(self, text):
        self.progress.stop()
        self.status.set(text)
        self.learn_button.configure(state="normal")
        self.run_button.configure(state="normal")

    @staticmethod
    def _append(box: tk.Text, text: str):
        box.insert("end", text + "\n")
        box.see("end")

    def _drain(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "log":
                    self._append(self.learn_log, str(value))
                    self._append(self.production_log, str(value))
                elif kind == "learn_log":
                    self._append(self.learn_log, str(value))
                elif kind == "production_log":
                    self._append(self.production_log, str(value))
                elif kind == "done":
                    self._finish_busy(str(value))
                    messagebox.showinfo("完成", str(value))
                elif kind == "error":
                    self._finish_busy("运行失败")
                    messagebox.showerror("运行失败", str(value))
        except queue.Empty:
            pass
        self.root.after(120, self._drain)


def main():
    root = tk.Tk()
    try:
        AdaptiveArchiveApp(root)
    except Exception as exc:
        root.withdraw()
        messagebox.showerror(
            "ContractArchiveAI 启动失败",
            "无法准备程序工作目录或初始化界面。\n\n"
            f"{exc}\n\n"
            "可以运行 python scripts/diagnose_paths.py 获取诊断信息。",
        )
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
