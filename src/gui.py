"""
WhatsApp Chat Analyzer — Advanced Premium GUI
=============================================
A masterfully crafted, advanced graphical interface using CustomTkinter.
Features:
  - Top KPI Ribbon (Key Performance Indicators)
  - Simulated chat-bubble layout for transcript
  - Top 10 words leaderboard accompanying the word cloud
  - Export functionality for the visualizer dashboard
  - Responsive 'Glass/Card' aesthetics
"""

import sys
import datetime
from pathlib import Path
import PIL.Image
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import customtkinter as ctk
from tkinter import filedialog, messagebox

# Import core modules
from src.models import Platform
from src.parser import parse_chat_log
from src.analyzer import (
    get_users,
    count_messages_by_user,
    count_messages_by_month,
    count_messages_by_weekday,
    count_messages_by_time_of_day,
    average_hours_between_messages,
)
from src.nlp import compute_characteristic_words

# ─ Configuration & Theme ──────────────────────────────────────────────────
ctk.set_appearance_mode("Dark")

THEME = {
    "bg_app": "#09090b",          # Deep slate background
    "bg_sidebar": "#121214",      # Sidebar deeper shade 
    "bg_card": "#18181b",         # Floating cards
    "bg_input": "#27272a",        # Inputs / Controls
    "text_main": "#fafafa",       # Main text
    "text_muted": "#a1a1aa",      # Subtitle text
    "accent_primary": "#25D366",  # WhatsApp Green
    "accent_hover": "#128C7E",    # Darker WhatsApp hover
    "border": "#27272a",          # Subtle divider
    "bubble_user": "#1e1e24",     # Chat bubble secondary
    "bubble_own": "#312e81",      # Chat bubble primary
    "success": "#10b981",         # Green metric
}

CHART_BG = THEME["bg_card"]
CHART_FG = THEME["text_muted"]
PALETTE = ["#25D366", "#0ea5e9", "#10b981", "#f59e0b", "#f43f5e", "#d946ef", "#8b5cf6", "#14b8a6"]

class PremiumButton(ctk.CTkButton):
    """Refined glossy button."""
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("fg_color", THEME["accent_primary"])
        kwargs.setdefault("hover_color", THEME["accent_hover"])
        kwargs.setdefault("text_color", "#ffffff")
        kwargs.setdefault("font", ctk.CTkFont(family="Segoe UI", size=13, weight="bold"))
        kwargs.setdefault("corner_radius", 6)
        super().__init__(*args, **kwargs)

class KPICard(ctk.CTkFrame):
    """Small card showing a top metric."""
    def __init__(self, master, title, value, **kwargs):
        super().__init__(master, fg_color=THEME["bg_input"], corner_radius=8, **kwargs)
        self.lbl_title = ctk.CTkLabel(self, text=title.upper(), font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_muted"])
        self.lbl_title.pack(anchor="w", padx=15, pady=(10, 0))
        self.lbl_val = ctk.CTkLabel(self, text=str(value), font=ctk.CTkFont(size=22, weight="bold"), text_color=THEME["text_main"])
        self.lbl_val.pack(anchor="w", padx=15, pady=(0, 10))
        
    def set(self, value):
        self.lbl_val.configure(text=str(value))

class WhatsAppAnalyzerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("WhatsApp Chat Analyzer")
        self.geometry("1280x850")
        self.minsize(1100, 750)
        self.configure(fg_color=THEME["bg_app"])

        # State
        self.messages = []
        self.users = []
        self.selected_user = ctk.StringVar(value="All Users")
        self.search_query = ctk.StringVar(value="")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_main_container()
        self.select_tab("Dashboard")

    # ─ UI Initialization ──────────────────────────────────────────────────────
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=THEME["bg_sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1) 

        # Brand
        self.brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.brand_frame.grid(row=0, column=0, padx=25, pady=(50, 25), sticky="w")
        
        title_box = ctk.CTkFrame(self.brand_frame, fg_color="transparent")
        title_box.pack(anchor="w")
        
        try:
            logo_img = ctk.CTkImage(light_image=PIL.Image.open("assets/whatsapp_logo.jpg"), size=(32, 32))
            ctk.CTkLabel(title_box, text="", image=logo_img).pack(side="left", padx=(0, 6))
        except Exception:
            ctk.CTkLabel(title_box, text="💬", font=ctk.CTkFont(size=28), text_color=THEME["accent_primary"]).pack(side="left", padx=(0, 6))

        ctk.CTkLabel(title_box, text="WhatsApp", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"), text_color=THEME["text_main"]).pack(side="left")
        
        ctk.CTkLabel(self.brand_frame, text="CHAT ANALYZER", font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"), text_color=THEME["accent_primary"]).pack(anchor="w", padx=(44, 0))

        # Action
        self.btn_load = PremiumButton(self.sidebar, text="Import Archive...", command=self._load_file, height=42)
        self.btn_load.grid(row=1, column=0, padx=25, pady=(0, 25), sticky="ew")

        # Separator
        ctk.CTkFrame(self.sidebar, height=1, fg_color=THEME["border"]).grid(row=2, column=0, padx=25, pady=(0, 20), sticky="ew")

        # Nav
        self.nav_btns = {}
        for i, (icon, text, name) in enumerate([("📊", "Overview", "Dashboard"), ("💬", "Transcript", "Messages"), ("☁️", "Lexicon", "Word Cloud")]):
            btn = ctk.CTkButton(
                self.sidebar, text=f"{icon}   {text}", fg_color="transparent", text_color=THEME["text_muted"],
                hover_color=THEME["bg_input"], anchor="w", corner_radius=8, height=40,
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                command=lambda n=name: self.select_tab(n)
            )
            btn.grid(row=3+i, column=0, padx=15, pady=4, sticky="ew")
            self.nav_btns[name] = btn

        # Globals Filters
        self.filter_lbl = ctk.CTkLabel(self.sidebar, text="DATA PERSPECTIVE", text_color=THEME["text_muted"], font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"))
        self.filter_lbl.grid(row=7, column=0, padx=25, pady=(35, 5), sticky="w")

        self.user_opt = ctk.CTkOptionMenu(
            self.sidebar, variable=self.selected_user, values=["All Users"], state="disabled",
            fg_color=THEME["bg_input"], button_color=THEME["bg_input"], button_hover_color=THEME["border"],
            dropdown_fg_color=THEME["bg_card"], text_color=THEME["text_main"], corner_radius=6, height=36,
            command=self._on_user_switch
        )
        self.user_opt.grid(row=8, column=0, padx=25, sticky="ew")

        # Stats summary
        self.stats_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.stats_box.grid(row=11, column=0, padx=25, pady=30, sticky="ew")
        
        self.lbl_msg_count = ctk.CTkLabel(self.stats_box, text="—", font=ctk.CTkFont(size=24, weight="bold"), text_color=THEME["text_main"])
        self.lbl_msg_count.pack(anchor="w")
        ctk.CTkLabel(self.stats_box, text="Total Messages", font=ctk.CTkFont(size=12), text_color=THEME["text_muted"]).pack(anchor="w")

    def _build_main_container(self):
        self.main_container = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=35, pady=35)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        self._build_dashboard_tab()
        self._build_messages_tab()
        self._build_wordcloud_tab()

    # ─ Tabs ───────────────────────────────────────────────────────────────────
    def _build_dashboard_tab(self):
        self.tab_dashboard = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.tab_dashboard.grid_rowconfigure(2, weight=1)
        self.tab_dashboard.grid_columnconfigure(0, weight=1)

        # Header 
        header = ctk.CTkFrame(self.tab_dashboard, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        ctk.CTkLabel(header, text="Analytics Hub", font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"), text_color=THEME["text_main"]).pack(side="left")
        
        btn_export = PremiumButton(header, text="Export Snapshot", fg_color="transparent", border_width=1, border_color=THEME["border"], text_color=THEME["text_muted"], hover_color=THEME["bg_input"], command=self._export_dashboard)
        btn_export.pack(side="right")

        # KPI Ribbon
        self.kpi_ribbon = ctk.CTkFrame(self.tab_dashboard, fg_color="transparent")
        self.kpi_ribbon.grid(row=1, column=0, sticky="ew", pady=(0, 25))
        self.kpi_ribbon.grid_columnconfigure((0,1,2,3), weight=1, pad=15)
        
        self.kpi_msgs = KPICard(self.kpi_ribbon, "Total Vol", "—")
        self.kpi_msgs.grid(row=0, column=0, sticky="ew", padx=(0, 7))
        self.kpi_days = KPICard(self.kpi_ribbon, "Active Days", "—")
        self.kpi_days.grid(row=0, column=1, sticky="ew", padx=7)
        self.kpi_top  = KPICard(self.kpi_ribbon, "Top Speaker", "—")
        self.kpi_top.grid(row=0, column=2, sticky="ew", padx=7)
        self.kpi_avg  = KPICard(self.kpi_ribbon, "Avg Gap (Hrs)", "—")
        self.kpi_avg.grid(row=0, column=3, sticky="ew", padx=(7, 0))

        # Charts Area
        self.dash_card = ctk.CTkFrame(self.tab_dashboard, fg_color=THEME["bg_card"], corner_radius=12)
        self.dash_card.grid(row=2, column=0, sticky="nsew")

        self.dash_placeholder = ctk.CTkLabel(self.dash_card, text="Waiting for dataset...", text_color=THEME["text_muted"], font=ctk.CTkFont(size=14))
        self.dash_placeholder.place(relx=0.5, rely=0.5, anchor="center")
        self.dash_canvas_widget = None
        self.current_dashboard_fig = None

    def _build_messages_tab(self):
        self.tab_messages = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.tab_messages.grid_rowconfigure(1, weight=1)
        self.tab_messages.grid_columnconfigure(0, weight=1)

        # Header 
        header = ctk.CTkFrame(self.tab_messages, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        ctk.CTkLabel(header, text="Transcript Viewer", font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"), text_color=THEME["text_main"]).pack(side="left")
        
        search_box = ctk.CTkFrame(header, fg_color=THEME["bg_input"], corner_radius=8)
        search_box.pack(side="right")
        self.search_entry = ctk.CTkEntry(search_box, placeholder_text="Search messages...", border_width=0, fg_color="transparent", width=250, textvariable=self.search_query)
        self.search_entry.pack(side="left", padx=10, pady=6)
        self.search_entry.bind("<Return>", lambda e: self._render_messages())
        ctk.CTkButton(search_box, text="Find", width=60, fg_color="transparent", hover_color=THEME["border"], text_color=THEME["text_main"], font=ctk.CTkFont(weight="bold"), command=self._render_messages).pack(side="right", padx=5)

        # Advanced Textbox
        card = ctk.CTkFrame(self.tab_messages, fg_color=THEME["bg_card"], corner_radius=12)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        self.msg_textbox = ctk.CTkTextbox(card, fg_color="transparent", text_color=THEME["text_main"], font=ctk.CTkFont(family="Segoe UI", size=14), wrap="word", padx=25, pady=25)
        self.msg_textbox.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        
        # Advanced Tags for Chat Bubbles
        self.msg_textbox.tag_config("date_sep", justify="center", foreground=THEME["text_muted"], spacing1=15, spacing3=15)
        self.msg_textbox.tag_config("own_user", justify="right", foreground=THEME["accent_primary"])
        self.msg_textbox.tag_config("other_user", justify="left", foreground=THEME["success"])
        self.msg_textbox.tag_config("own_msg", justify="right", foreground=THEME["text_main"], lmargin1=150, spacing3=10)
        self.msg_textbox.tag_config("other_msg", justify="left", foreground=THEME["text_main"], rmargin=150, spacing3=10)
        self.msg_textbox.tag_config("time", foreground=THEME["text_muted"])

    def _build_wordcloud_tab(self):
        self.tab_wordcloud = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.tab_wordcloud.grid_rowconfigure(1, weight=1)
        self.tab_wordcloud.grid_columnconfigure((0,1), weight=1) 

        # Header
        header = ctk.CTkFrame(self.tab_wordcloud, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        ctk.CTkLabel(header, text="Topic Modeler", font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"), text_color=THEME["text_main"]).pack(side="left")
        
        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.pack(side="right")
        self.wc_target_user = ctk.StringVar()
        self.wc_opt = ctk.CTkOptionMenu(controls, variable=self.wc_target_user, state="disabled", fg_color=THEME["bg_input"], button_color=THEME["bg_input"], height=36)
        self.wc_opt.pack(side="left", padx=10)
        PremiumButton(controls, text="Run NLP Model", command=self._render_wordcloud, width=140, height=36).pack(side="right")

        # Word Cloud Card
        self.wc_card = ctk.CTkFrame(self.tab_wordcloud, fg_color=THEME["bg_card"], corner_radius=12)
        self.wc_card.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        self.wc_placeholder = ctk.CTkLabel(self.wc_card, text="Select user & run model.", text_color=THEME["text_muted"], font=ctk.CTkFont(size=14))
        self.wc_placeholder.place(relx=0.5, rely=0.5, anchor="center")
        self.wc_canvas_widget = None

        # Leaderboard Card
        self.ld_card = ctk.CTkFrame(self.tab_wordcloud, fg_color=THEME["bg_card"], corner_radius=12, width=300)
        self.ld_card.grid(row=1, column=1, sticky="nsew", padx=(10, 0))
        self.ld_card.grid_propagate(False)
        ctk.CTkLabel(self.ld_card, text="NLP Insight: Top Keywords", font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"), text_color=THEME["text_main"]).pack(anchor="w", padx=20, pady=20)
        
        self.ld_list = ctk.CTkScrollableFrame(self.ld_card, fg_color="transparent", border_width=0)
        self.ld_list.pack(fill="both", expand=True, padx=10, pady=(0, 20))
        ctk.CTkLabel(self.ld_list, text="Awaiting data...", text_color=THEME["text_muted"]).pack()

    # ─ Navigation ─────────────────────────────────────────────────────────────
    def select_tab(self, name: str):
        for btn_name, btn in self.nav_btns.items():
            btn.configure(fg_color=THEME["bg_input"] if btn_name == name else "transparent", text_color=THEME["text_main"] if btn_name == name else THEME["text_muted"])
        for tab in [self.tab_dashboard, self.tab_messages, self.tab_wordcloud]:
            tab.grid_forget()

        if name == "Dashboard": self.tab_dashboard.grid(row=0, column=0, sticky="nsew")
        elif name == "Messages": self.tab_messages.grid(row=0, column=0, sticky="nsew")
        elif name == "Word Cloud": self.tab_wordcloud.grid(row=0, column=0, sticky="nsew")

    # ─ Data Handling ──────────────────────────────────────────────────────────
    def _load_file(self):
        filepath = filedialog.askopenfilename(title="Select Chat Log", filetypes=[("Text files", "*.txt"), ("All", "*.*")])
        if not filepath: return

        try:
            self.messages = parse_chat_log(filepath, Platform.ANDROID)
            if not self.messages: raise ValueError("No valid messages found")
        except Exception as e:
            messagebox.showerror("Parse Error", f"Unable to read log format.\n{e}")
            return

        self.users = get_users(self.messages)
        self.user_opt.configure(values=["All Users"] + self.users, state="normal")
        self.selected_user.set("All Users")
        self.wc_opt.configure(values=self.users, state="normal")
        self.wc_target_user.set(self.users[0])

        self.lbl_msg_count.configure(text=f"{len(self.messages):,}")

        self._update_kpis()
        self._render_dashboard()
        self._render_messages()
        self.select_tab("Dashboard")

    def _filtered_messages(self):
        u = self.selected_user.get()
        return self.messages if u == "All Users" else [m for m in self.messages if m.user == u]

    def _on_user_switch(self, _):
        self._update_kpis()
        self._render_dashboard()
        self._render_messages()

    def _update_kpis(self):
        msgs = self._filtered_messages()
        if not msgs: return
        
        self.kpi_msgs.set(f"{len(msgs):,}")
        unique_days = len(set(m.date for m in msgs))
        self.kpi_days.set(str(unique_days))
        
        if self.selected_user.get() == "All Users":
            counts = count_messages_by_user(msgs)
            top_user = max(counts.items(), key=lambda x: x[1])[0] if counts else "—"
            self.kpi_top.lbl_title.configure(text="TOP SPEAKER")
            self.kpi_top.set(top_user)
        else:
            avg_words = sum(len(m.text.split()) for m in msgs) / max(len(msgs), 1)
            self.kpi_top.lbl_title.configure(text="AVG WORDS/MSG")
            self.kpi_top.set(f"{avg_words:.1f}")

        avg_gap = average_hours_between_messages(msgs)
        self.kpi_avg.set(f"{avg_gap:.2f}")

    # ─ Dashboard ──────────────────────────────────────────────────────────────
    def _export_dashboard(self):
        if not getattr(self, "current_dashboard_fig", None):
            messagebox.showwarning("Unavailable", "No data loaded yet.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG file", "*.png"), ("PDF file", "*.pdf")])
        if path:
            self.current_dashboard_fig.savefig(path, facecolor=CHART_BG, dpi=200, bbox_inches="tight")
            messagebox.showinfo("Exported", f"Dashboard successfully saved to {path}")

    def _setup_matplot_theme(self):
        plt.rcParams.update({
            "figure.facecolor": CHART_BG, "axes.facecolor": CHART_BG, "axes.edgecolor": THEME["border"],
            "axes.labelcolor": CHART_FG, "text.color": THEME["text_main"], "xtick.color": CHART_FG,
            "ytick.color": CHART_FG, "grid.color": THEME["border"], "font.sans-serif": ["Segoe UI", "Arial"],
        })

    def _render_dashboard(self):
        msgs = self._filtered_messages()
        if not msgs: return

        if self.dash_placeholder: self.dash_placeholder.destroy(); self.dash_placeholder = None
        if self.dash_canvas_widget: self.dash_canvas_widget.get_tk_widget().destroy()

        self._setup_matplot_theme()
        fig, axes = plt.subplots(2, 2, figsize=(10, 6), dpi=120)
        fig.subplots_adjust(hspace=0.45, wspace=0.35, left=0.08, right=0.95, top=0.9, bottom=0.1)
        self.current_dashboard_fig = fig

        # 1. Volume
        data_u = count_messages_by_user(msgs)
        top = sorted(data_u.items(), key=lambda x: x[1])[-8:] 
        if top:
            u_names, u_counts = zip(*top)
            axes[0, 0].barh(u_names, u_counts, color=PALETTE[0], height=0.6, edgecolor="none", zorder=3)
        axes[0, 0].set_title("Volume Profile", fontsize=11, pad=10, weight="bold")
        axes[0, 0].spines["top"].set_visible(False)
        axes[0, 0].spines["right"].set_visible(False)
        axes[0, 0].grid(axis="x", zorder=0, alpha=0.3)

        # 2. Timeline
        data_t = count_messages_by_month(msgs)
        if data_t:
            months = sorted(data_t.keys(), key=lambda x: datetime.datetime.strptime(x, "%m/%Y"))
            t_counts = [data_t[m] for m in months]
            axes[0, 1].plot(range(len(months)), t_counts, color=PALETTE[1], linewidth=3, zorder=3)
            axes[0, 1].fill_between(range(len(months)), t_counts, alpha=0.15, color=PALETTE[1], zorder=2)
            step = max(1, len(months)//6)
            axes[0, 1].set_xticks(range(0, len(months), step))
            axes[0, 1].set_xticklabels([months[i] for i in range(0, len(months), step)], rotation=25)
        axes[0, 1].set_title("Engagement Over Time", fontsize=11, pad=10, weight="bold")
        axes[0, 1].spines["top"].set_visible(False)
        axes[0, 1].spines["right"].set_visible(False)

        # 3. Heat
        data_w = count_messages_by_weekday(msgs)
        if data_w:
            axes[1, 0].bar(data_w.keys(), data_w.values(), color=PALETTE[2], width=0.6, zorder=3)
        axes[1, 0].set_title("Heatmap: Weekdays", fontsize=11, pad=10, weight="bold")
        axes[1, 0].spines["top"].set_visible(False)
        axes[1, 0].spines["right"].set_visible(False)
        axes[1, 0].grid(axis="y", zorder=0, alpha=0.3)

        # 4. Donut
        data_tod = count_messages_by_time_of_day(msgs)
        if data_tod and sum(data_tod.values()) > 0:
            axes[1, 1].pie(data_tod.values(), labels=data_tod.keys(), colors=PALETTE[3:6],
                autopct="%1.0f%%", startangle=90, wedgeprops=dict(width=0.45, edgecolor=CHART_BG, linewidth=2))
        axes[1, 1].set_title("Time of Day Split", fontsize=11, pad=10, weight="bold")

        canvas = FigureCanvasTkAgg(fig, master=self.dash_card)
        canvas.draw()
        w = canvas.get_tk_widget()
        w.configure(background=THEME["bg_card"], highlightthickness=0)
        w.pack(fill="both", expand=True, padx=20, pady=20)
        self.dash_canvas_widget = canvas
        plt.close(fig)

    # ─ Messages ───────────────────────────────────────────────────────────────
    def _render_messages(self, *_):
        self.msg_textbox.configure(state="normal")
        self.msg_textbox.delete("1.0", "end")
        
        if not self.messages:
            self.msg_textbox.configure(state="disabled")
            return

        query = self.search_query.get().strip().lower()
        msgs = self._filtered_messages()
        if query:
            msgs = [m for m in msgs if query in m.text.lower() or query in m.user.lower()]

        if not msgs:
            self.msg_textbox.insert("end", f"\n\n    No results found matching '{query}'.", "time")
            self.msg_textbox.configure(state="disabled")
            return

        # Determine primary user for formatting
        primary = self.users[0] if self.users else "Unknown"
        MAX_DISP = 300
        prev_date = None
        
        for msg in msgs[:MAX_DISP]:
            if msg.date != prev_date:
                self.msg_textbox.insert("end", f"\n ────────  {msg.date.strftime('%B %d, %Y')}  ──────── \n", "date_sep")
                prev_date = msg.date
            
            # Simple bubble layout heuristic
            is_own = msg.user == primary
            u_tag = "own_user" if is_own else "other_user"
            m_tag = "own_msg" if is_own else "other_msg"

            self.msg_textbox.insert("end", f"{msg.user}   ", u_tag)
            self.msg_textbox.insert("end", f"{msg.time.strftime('%H:%M')}\n", "time")
            self.msg_textbox.insert("end", f"{msg.text}\n", m_tag)

        if len(msgs) > MAX_DISP:
            self.msg_textbox.insert("end", f"\n... [{len(msgs) - MAX_DISP} more entries omitted for performance]", "date_sep")

        self.msg_textbox.configure(state="disabled")

    # ─ Word Cloud ─────────────────────────────────────────────────────────────
    def _render_wordcloud(self):
        user = self.wc_target_user.get()
        if not user or not self.messages: return

        try:
            from wordcloud import WordCloud
        except ImportError:
            messagebox.showerror("Error", "Required library 'wordcloud' missing.")
            return

        if self.wc_placeholder: self.wc_placeholder.configure(text="Modeling...")
        self.update_idletasks()

        scores = compute_characteristic_words(self.messages, user)
        if not scores:
            messagebox.showinfo("Insufficient Data", f"Not enough vocabulary available.")
            if self.wc_placeholder: self.wc_placeholder.configure(text="No data")
            return

        # Update Leaderboard
        for widget in self.ld_list.winfo_children(): widget.destroy()
        
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:15]
        for i, (word, score) in enumerate(sorted_scores, 1):
            row = ctk.CTkFrame(self.ld_list, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=f"#{i}", font=ctk.CTkFont(size=11, weight="bold"), text_color=THEME["text_muted"], width=25).pack(side="left")
            ctk.CTkLabel(row, text=word, font=ctk.CTkFont(size=14, weight="bold"), text_color=THEME["text_main"]).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"{score*100:.1f}", font=ctk.CTkFont(size=12, weight="bold"), text_color=THEME["accent_primary"]).pack(side="right")

        # Generate Cloud
        wc_args = { "background_color": CHART_BG, "width": 800, "height": 600, "max_words": 150, "colormap": "magma" }
        font_path = Path(__file__).parent.parent / "data" / "seguiemj.ttf"
        if font_path.exists(): wc_args["font_path"] = str(font_path)

        wc = WordCloud(**wc_args).generate_from_frequencies(scores)

        if self.wc_placeholder: self.wc_placeholder.destroy(); self.wc_placeholder = None
        if self.wc_canvas_widget: self.wc_canvas_widget.get_tk_widget().destroy()

        fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
        fig.patch.set_facecolor(CHART_BG)
        ax.set_facecolor(CHART_BG)
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")

        canvas = FigureCanvasTkAgg(fig, master=self.wc_card)
        canvas.draw()
        w = canvas.get_tk_widget()
        w.configure(background=THEME["bg_card"], highlightthickness=0)
        w.pack(fill="both", expand=True, padx=20, pady=20)
        self.wc_canvas_widget = canvas
        plt.close(fig)

if __name__ == "__main__":
    app = WhatsAppAnalyzerApp()
    app.mainloop()
