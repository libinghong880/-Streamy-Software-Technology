import tkinter as tk
from tkinter import ttk, messagebox
from streamy_core import TVShow, Film, Season, Episode, Actor, Genre

class StreamyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Streamy Media Platform - Admin & Playback Console")
        self.root.geometry("760x560")
        self.root.configure(padx=15, pady=15)

        self._init_domain_data()
        self._build_ui()
        self._refresh_status()

    def _init_domain_data(self):
        """初始化测试用的领域对象（继承、组合与聚合示例）"""
        self.sci_fi = Genre("Sci-Fi")

        # 独立聚合实体 (Actors)
        self.actor1 = Actor("Ashley Peacock")
        self.actor2 = Actor("Eddy Gerbil")

        # 组合对象 (TVShow -> Season -> Episode)
        self.show = TVShow("Stranger Things", 2016, "Netflix")
        season1 = Season(1)
        season1.add_episode(Episode("Chapter One: The Vanishing of Will Byers", 2880))
        season1.add_episode(Episode("Chapter Two: The Weirdo on Maple Street", 3300))
        self.show.add_season(season1)
        self.show.link_actor(self.actor1)
        self.show.link_actor(self.actor2)

        # 电影对象 (Film)
        self.film = Film("Inception", 2010, 148)
        self.film.link_actor(self.actor1)

        self.sci_fi.register_title(self.show)
        self.sci_fi.register_title(self.film)
        self.media_map = {
            f"{self.show.name} (TVShow)": self.show,
            f"{self.film.name} (Film)": self.film
        }

    def _build_ui(self):
        # 1. 顶部：媒体选择与播放鉴权区域
        auth_frame = ttk.LabelFrame(self.root, text="1. Playback Authorization (Sequence Diagram Flow)", padding=10)
        auth_frame.pack(fill="x", pady=5)

        ttk.Label(auth_frame, text="Select Media:").grid(row=0, column=0, sticky="w", padx=5)
        self.media_var = tk.StringVar(value=list(self.media_map.keys())[0])
        media_combo = ttk.Combobox(auth_frame, textvariable=self.media_var, values=list(self.media_map.keys()), state="readonly", width=28)
        media_combo.grid(row=0, column=1, padx=5)
        media_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_status())

        ttk.Label(auth_frame, text="Access Token:").grid(row=0, column=2, sticky="w", padx=5)
        self.token_var = tk.StringVar(value="VALID_STREAM_TOKEN_2026")
        token_combo = ttk.Combobox(auth_frame, textvariable=self.token_var, values=["VALID_STREAM_TOKEN_2026", "EXPIRED_TOKEN", ""], width=26)
        token_combo.grid(row=0, column=3, padx=5)

        ttk.Button(auth_frame, text="▶ Play Media", command=self._handle_play).grid(row=0, column=4, padx=8)

        # 2. 中部：新功能（添加用户评分与评论 - Composition 演示）
        review_frame = ttk.LabelFrame(self.root, text="2. New Feature: Add User Review (Composition)", padding=10)
        review_frame.pack(fill="x", pady=5)

        ttk.Label(review_frame, text="Rating (1-5):").grid(row=0, column=0, sticky="w", padx=5)
        self.rating_var = tk.IntVar(value=5)
        ttk.Spinbox(review_frame, from_=1, to=5, textvariable=self.rating_var, width=5).grid(row=0, column=1, padx=5)

        ttk.Label(review_frame, text="Review Comment:").grid(row=0, column=2, sticky="w", padx=5)
        self.review_entry = ttk.Entry(review_frame, width=40)
        self.review_entry.insert(0, "Great cinematography and storyline!")
        self.review_entry.grid(row=0, column=3, padx=5)

        ttk.Button(review_frame, text="+ Submit Review", command=self._handle_add_review).grid(row=0, column=4, padx=8)

        # 3. 架构关系验证区（级联删除 Composition vs 保留聚合 Aggregation）
        lifecycle_frame = ttk.LabelFrame(self.root, text="3. Lifecycle Enforcement (Composition vs. Aggregation)", padding=10)
        lifecycle_frame.pack(fill="x", pady=5)

        ttk.Button(
            lifecycle_frame,
            text="🗑 Purge TVShow Data (Test Cascading Delete)",
            command=self._handle_purge
        ).pack(side="left", padx=5)

        ttk.Button(
            lifecycle_frame,
            text="↻ Reset Demo Data",
            command=self._handle_reset
        ).pack(side="left", padx=5)

        # 4. 实时状态与运行日志输出框
        log_frame = ttk.LabelFrame(self.root, text="4. System State & Runtime Telemetry Logs", padding=10)
        log_frame.pack(fill="both", expand=True, pady=5)

        self.status_label = ttk.Label(log_frame, text="", font=("Consolas", 10, "bold"), foreground="#1a5fb4")
        self.status_label.pack(anchor="w", pady=(0, 5))

        self.log_text = tk.Text(log_frame, height=14, font=("Consolas", 9), bg="#1e1e1e", fg="#d4d4d4", state="disabled")
        self.log_text.pack(fill="both", expand=True)

    def _log(self, message: str):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _refresh_status(self):
        current = self.media_map[self.media_var.get()]
        seasons_count = len(current.seasons)
        episodes_count = sum(len(s.episodes) for s in current.seasons)
        reviews_count = len(current.reviews)
        actors_names = ", ".join(a.full_name for a in current.cast_actors) or "None"

        info = (
            f"Active Title: {current.name} ({current.release_year}) | "
            f"Seasons: {seasons_count} | Episodes: {episodes_count} | "
            f"Reviews: {reviews_count} | Cast (Aggregated): [{actors_names}]"
        )
        self.status_label.configure(text=info)

    def _handle_play(self):
        current = self.media_map[self.media_var.get()]
        token = self.token_var.get().strip()
        self._log(f"\n[Auth Request] Playing '{current.name}' with token='{token}'...")
        result = current.play_media(token)
        if result:
            self._log(" -> Result: 200 OK - Playback Authorized (HLS Stream Ready).")
        else:
            self._log(" -> Result: 401 Unauthorized - Access Denied.")
            messagebox.showwarning("401 Unauthorized", "Invalid or expired access token!")

    def _handle_add_review(self):
        current = self.media_map[self.media_var.get()]
        text = self.review_entry.get().strip()
        rating = self.rating_var.get()
        if not text:
            messagebox.showinfo("Input Required", "Please enter a review comment.")
            return
        current.add_review(rating, text)
        self._log(f"[Composition] Added {rating}★ review to '{current.name}': \"{text}\"")
        self.review_entry.delete(0, "end")
        self._refresh_status()

    def _handle_purge(self):
        self._log(f"\n[Memory Management] Purging '{self.show.name}'...")
        self.show.purge_tv_show_data()
        self._log(f" -> Seasons remaining: {len(self.show.seasons)}, Reviews remaining: {len(self.show.reviews)}")
        self._log(f" -> Aggregated Actors intact: {[a.full_name for a in self.show.cast_actors]}")
        self._refresh_status()
        messagebox.showinfo(
            "Composition Purge Complete",
            "All Seasons, Episodes, and Reviews under Stranger Things were deleted,\n"
            "while aggregated Actor objects remain intact in memory!"
        )

    def _handle_reset(self):
        self._init_domain_data()
        self._refresh_status()
        self._log("\n[System] Demo domain objects reset to initial state.")


if __name__ == "__main__":
    root = tk.Tk()
    app = StreamyApp(root)
    root.mainloop()