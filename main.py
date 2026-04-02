import customtkinter as ctk
import random
import os
import sys
import base64
import io
from PIL import Image

if sys.platform == "win32":
    if sys.stdout is not None:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    if sys.stderr is not None:
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

class GesheftApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        base_path = os.path.dirname(os.path.realpath(__file__))
        heart_path = os.path.join(base_path, "heart.png")

        self.heart_icon = ctk.CTkImage(light_image=Image.open(heart_path),
                                       dark_image=Image.open(heart_path),
                                       size=(30, 30))

        timer_path = os.path.join(base_path, "timer.png")

        self.timer_icon = ctk.CTkImage(light_image=Image.open(timer_path),
                                       dark_image=Image.open(timer_path),
                                       size=(40, 40))

        self.title("Золотой Гешефт: Diamond Edition")
        self.geometry("1400x900")
        self.configure(fg_color="#1a1a1a")

        self.balance_file = "balance.txt"
        self.balance = self.load_balance()

        self.lives_count = 3
        self.time_left = 10
        self.timer_id = None
        self.cheat_str = ""
        self.active_overlay = None

        self.all_questions = [
            {"q": "Как называется головной убор верующего еврея?", "a": ["Кипа", "Тюрбан", "Бейсболка"], "c": "Кипа"},
            {"q": "Какое животное считается кошерным?", "a": ["Свинья", "Корова", "Кролик"], "c": "Корова"},
            {"q": "В какой день недели запрещено работать?", "a": ["Воскресенье", "Пятница", "Шаббат"], "c": "Шаббат"},
            {"q": "Что едят на Рош ха-Шана для сладкого года?",
             "a": ["Яблоки с медом", "Соленые огурцы", "Острый перец"], "c": "Яблоки с медом"},
            {"q": "Как называется свиток с текстом молитвы на косяке двери?", "a": ["Мезуза", "Свиток", "Плакат"],
             "c": "Мезуза"},
            {"q": "Сколько свечей в ханукальном светильнике?", "a": ["7", "8", "9"], "c": "8"},
            {"q": "Традиционный хлеб на Шаббат?", "a": ["Багет", "Хала", "Лаваш"], "c": "Хала"},
            {"q": "Праздник в честь чудесного спасения из Египта?", "a": ["Пурим", "Песах", "Суккот"], "c": "Песах"},
            {"q": "Какую игрушку крутят дети на Хануку?", "a": ["Юлу", "Савивон", "Спиннер"], "c": "Савивон"},
            {"q": "На каком языке написана Тора?", "a": ["Иврит", "Латынь", "Идиш"], "c": "Иврит"}
        ]

        self.tower_level = -1
        self.tower_bet = 50
        self.safe_indices = []
        self.tower_rows_widgets = []

        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.pack(pady=20, fill="x", padx=30)

        self.help_btn = ctk.CTkButton(self.top_bar, text="?", font=("Arial", 35, "bold"),
                                      width=70, height=70, corner_radius=15,
                                      fg_color="#000", border_color="gold", border_width=2,
                                      text_color="gold", hover_color="#222",
                                      command=self.open_smart_help)
        self.help_btn.pack(side="left", padx=(0, 20))

        self.qr_btn = ctk.CTkButton(self.top_bar, text="ПОПОЛНИТЬ", font=("Arial", 18, "bold"),
                                    width=150, height=70, corner_radius=15,
                                    fg_color="#1e5631", text_color="white", hover_color="#2d8049",
                                    command=self.open_qr_deposit)
        self.qr_btn.pack(side="left")

        self.balance_frame = ctk.CTkFrame(self.top_bar, fg_color="#000", border_color="gold", border_width=2,
                                          corner_radius=15, width=300, height=70)
        self.balance_frame.pack(side="right")
        self.balance_frame.pack_propagate(False)

        self.balance_lbl = ctk.CTkLabel(self.balance_frame, text=f"{self.balance} Гелт", font=("Arial", 30, "bold"),
                                        text_color="gold")
        self.balance_lbl.place(relx=0.5, rely=0.5, anchor="center")

        self.tabs = ctk.CTkTabview(self, fg_color="#2b2b2b", segmented_button_fg_color="#1a1a1a")
        self.tabs.pack(expand=True, fill="both", padx=20, pady=10)

        self.tab_quiz = self.tabs.add("📜 Викторина")
        self.tab_tower = self.tabs.add("🏰 Башня")
        self.tab_dreidel = self.tabs.add("🌀 Савивон")

        self.init_quiz_home()
        self.init_tower_game()
        self.init_dreidel_game()
        self.bind("<Any-KeyPress>", self.check_cheat)

        self.show_main_menu()

    def show_main_menu(self):
        self.start_screen = ctk.CTkFrame(self, fg_color="#0a0a0a")
        self.start_screen.place(relx=0, rely=0, relwidth=1, relheight=1)

        menu_box = ctk.CTkFrame(self.start_screen, fg_color="transparent")
        menu_box.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(menu_box, text="ЗОЛОТОЙ ГЕШЕФТ",
                     font=("Arial", 60, "bold"), text_color="gold").pack(pady=10)

        ctk.CTkLabel(menu_box, text="DIAMOND EDITION",
                     font=("Arial", 25, "italic"), text_color="#555").pack(pady=20)

        start_btn = ctk.CTkButton(menu_box, text="ВОЙТИ В ИГРУ",
                                  font=("Arial", 22, "bold"),
                                  width=300, height=60,
                                  fg_color="#1e5631", hover_color="#2d8049",
                                  command=self.enter_game)
        start_btn.pack(pady=40)

    def enter_game(self):
        self.start_screen.destroy()

    def load_balance(self):
        if os.path.exists(self.balance_file):
            try:
                with open(self.balance_file, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if not content: return 1000
                    encoded_data = content.encode("utf-8")
                    decoded_bytes = base64.b64decode(encoded_data)
                    return int(decoded_bytes.decode("utf-8"))
            except Exception as e:
                print(f"Ошибка загрузки: {e}")
                return 1000
        return 1000

    def save_balance(self):
        try:
            data_to_encode = str(self.balance).encode("utf-8")
            encoded_bytes = base64.b64encode(data_to_encode)
            with open(self.balance_file, "w", encoding="utf-8") as f:
                f.write(encoded_bytes.decode("utf-8"))
        except Exception as e:
            print(f"Ошибка сохранения: {e}")

    def update_balance_display(self):
        self.balance_lbl.configure(text=f"{self.balance} гелт")
        self.save_balance()

    def check_cheat(self, event):
        self.cheat_str += event.char.lower()
        if len(self.cheat_str) > 10: self.cheat_str = self.cheat_str[-10:]
        if "hesoyam" in self.cheat_str:
            self.balance += 250000
            self.update_balance_display()
            self.cheat_str = ""
            self.balance_lbl.configure(text_color="#00FF00")
            self.after(1000, lambda: self.balance_lbl.configure(text_color="gold"))

    def show_overlay(self, title, text, btn_text="OK", callback=None, is_qr=False):
        if self.active_overlay: self.active_overlay.destroy()

        self.active_overlay = ctk.CTkFrame(self, fg_color="#0a0a0a", corner_radius=0)
        self.active_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        box = ctk.CTkFrame(self.active_overlay, fg_color="#1a1a1a", border_color="gold", border_width=2,
                           corner_radius=25)
        box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.5, relheight=0.7 if is_qr else 0.5)

        ctk.CTkLabel(box, text=title, font=("Arial", 35, "bold"), text_color="gold").pack(pady=20)

        if is_qr:
            qr_frame = ctk.CTkFrame(box, width=200, height=200, fg_color="white", corner_radius=10)
            qr_frame.pack(pady=10)
            ctk.CTkLabel(qr_frame, text="QR", font=("Arial", 80), text_color="black").place(relx=0.5, rely=0.5,
                                                                                           anchor="center")
            ctk.CTkLabel(box, text="Отсканируйте (виртуально) для доната", font=("Arial", 14)).pack(pady=5)

        ctk.CTkLabel(box, text=text, font=("Arial", 20), justify="center").pack(pady=10, padx=40)

        def close():
            self.active_overlay.destroy()
            self.active_overlay = None
            if callback: callback()

        ctk.CTkButton(box, text=btn_text, fg_color="gold", text_color="black", font=("Arial", 18, "bold"),
                      height=50, width=200, command=close).pack(side="bottom", pady=30)

    def open_qr_deposit(self):
        self.show_overlay("ПОПОЛНЕНИЕ", "Внесите шекели на развитие проекта.\nНачислено: 500 гелт",
                          "ОПЛАЧЕНО",
                          lambda: [setattr(self, 'balance', self.balance + 500), self.update_balance_display()],
                          is_qr=True)

    def open_smart_help(self):
        tab = self.tabs.get()
        rules = {
            "📜 Викторина": "• 10 сек на ответ\n• 3 жизни ❤️\n• Верный ответ: +100 гелт",
            "🏰 Башня": "• Поставь ханукальный гелт\n• Выбирай 1 из 3 ячеек\n• Не попадись на бомбу!\n• Кнопка 'ЗАБРАТЬ' — стоп игра",
            "🌀 Савивон": "• Ставка: 50 гелт\n• Гимель — х3 (Джекпот)\n• Хэй — х1.5\n• Шин — Штраф 50\n• Нун - ничего"
        }
        self.show_overlay("ИНФО", rules.get(tab, "Удачи!"), "ПОНЯЛ")

    def init_quiz_home(self):
        self.stop_timer()
        for widget in self.tab_quiz.winfo_children(): widget.destroy()
        ctk.CTkButton(self.tab_quiz, text="НАЧАТЬ ВИКТОРИНУ", font=("Arial", 30, "bold"), width=350, height=80,
                      command=self.prepare_quiz).place(relx=0.5, rely=0.5, anchor="center")

    def prepare_quiz(self):
        self.lives_count = 3
        self.quiz_queue = self.all_questions.copy()
        random.shuffle(self.quiz_queue)
        self.next_question()

    def next_question(self):
        self.stop_timer()
        if not self.quiz_queue or self.lives_count <= 0:
            msg = "ПОБЕДА!" if self.lives_count > 0 else "ПРОИГРЫШ"
            self.show_overlay(msg, "Викторина окончена.", "В МЕНЮ", self.init_quiz_home)
            return
        self.current_q = self.quiz_queue.pop(0)
        self.time_left = 10
        self.render_quiz_screen()
        self.start_timer()

    def render_quiz_screen(self):
        for widget in self.tab_quiz.winfo_children(): widget.destroy()

        ctk.CTkButton(self.tab_quiz, text="❌ ВЫХОД", fg_color="#444", width=100,
                      command=self.init_quiz_home).place(x=20, y=20)

        box = ctk.CTkFrame(self.tab_quiz, fg_color="#212121", corner_radius=20)
        box.place(relx=0.5, rely=0.5, relwidth=0.8, relheight=0.8, anchor="center")

        lives_frame = ctk.CTkFrame(box, fg_color="transparent")
        lives_frame.pack(pady=10)

        for i in range(self.lives_count):
            ctk.CTkLabel(lives_frame, image=self.heart_icon, text="").pack(side="left", padx=5)

        timer_frame = ctk.CTkFrame(box, fg_color="transparent")
        timer_frame.pack(pady=5)

        ctk.CTkLabel(timer_frame, image=self.timer_icon, text="").pack(side="left", padx=10)

        self.timer_lbl = ctk.CTkLabel(timer_frame, text=str(self.time_left),
                                      font=("Arial", 40, "bold"), text_color="gold")
        self.timer_lbl.pack(side="left")

        ctk.CTkLabel(box, text=self.current_q["q"], font=("Arial", 25, "bold"), wraplength=600).pack(pady=20)

        self.quiz_btns = {}

        vars = self.current_q["a"].copy()
        random.shuffle(vars)

        for a in vars:
            btn = ctk.CTkButton(box, text=a, font=("Arial", 20), width=400, height=60,
                                fg_color="#333", hover_color="#444")
            btn.configure(command=lambda x=a, b=btn: self.check_quiz(x, b))
            btn.pack(pady=10)
            self.quiz_btns[a] = btn

    def check_quiz(self, ans, clicked_btn):
        self.stop_timer()

        for btn in self.quiz_btns.values():
            btn.configure(state="disabled")

        correct_ans = self.current_q["c"]

        if ans == correct_ans:
            clicked_btn.configure(fg_color="#2ECC71", text_color="white")
            self.balance += 100
            self.update_balance_display()
        else:
            clicked_btn.configure(fg_color="#E74C3C", text_color="white")
            self.quiz_btns[correct_ans].configure(fg_color="#2ECC71", text_color="white")
            self.lives_count -= 1
        self.after(1500, self.next_question)

    def start_timer(self):
        if self.time_left > 0:
            self.timer_lbl.configure(text=self.time_left)
            self.time_left -= 1
            self.timer_id = self.after(1000, self.start_timer)
        else:
            self.lives_count -= 1
            self.next_question()

    def stop_timer(self):
        if self.timer_id: self.after_cancel(self.timer_id); self.timer_id = None

    def init_tower_game(self):
        for widget in self.tab_tower.winfo_children(): widget.destroy()
        self.tower_level = -1
        content = ctk.CTkFrame(self.tab_tower, fg_color="transparent")
        content.pack(expand=True, fill="both", padx=50)
        self.t_frame = ctk.CTkFrame(content, fg_color="transparent")
        self.t_frame.pack(side="left", expand=True)
        self.tower_rows_widgets = []
        multipliers = [5.0, 3.5, 2.5, 1.8, 1.2]
        for i, m in enumerate(multipliers):
            if i > 0: ctk.CTkFrame(self.t_frame, height=2, fg_color="#ffd700", width=400).pack(pady=5)
            f = ctk.CTkFrame(self.t_frame, fg_color="transparent")
            f.pack(pady=5)
            btns = []
            for _ in range(3):
                b = ctk.CTkButton(f, text=f"x{m}", width=120, height=60, fg_color="#333", state="disabled",
                                  font=("Arial", 16, "bold"))
                b.pack(side="left", padx=5)
                btns.append(b)
            self.tower_rows_widgets.append({"btns": btns, "m": m})
        self.tower_rows_widgets.reverse()
        side = ctk.CTkFrame(content, fg_color="#1a1a1a", corner_radius=20)
        side.pack(side="right", padx=20, pady=20, fill="y")
        self.tower_bet_lbl = ctk.CTkLabel(side, text=str(self.tower_bet), font=("Arial", 50, "bold"),
                                          text_color="#FF69B4")
        self.tower_bet_lbl.pack(pady=20)
        self.tower_win_lbl = ctk.CTkLabel(side, text="Выигрыш: 0", font=("Arial", 20), text_color="gold")
        self.tower_win_lbl.pack()
        b_grid = ctk.CTkFrame(side, fg_color="transparent")
        b_grid.pack(pady=10)
        for i, v in enumerate(["0", "+50", "+100", "+500", "+1000", "макс"]):
            ctk.CTkButton(b_grid, text=v, width=80, height=40, command=lambda x=v: self.set_tower_bet(x)).grid(
                row=i // 3, column=i % 3, padx=5, pady=5)
        self.tower_action_btn = ctk.CTkButton(side, text="СТАВКА", width=250, height=70, fg_color="#3498DB",
                                              font=("Arial", 20, "bold"), command=self.tower_action)
        self.tower_action_btn.pack(side="bottom", pady=30)

    def set_tower_bet(self, v):
        if self.tower_level != -1: return
        if v == "0":
            self.tower_bet = 0
        elif v == "макс":
            self.tower_bet = self.balance
        else:
            self.tower_bet += int(v[1:])
        if self.tower_bet > self.balance: self.tower_bet = self.balance
        self.tower_bet_lbl.configure(text=str(self.tower_bet))

    def tower_action(self):
        if self.tower_level == -1:
            if self.balance < self.tower_bet or self.tower_bet <= 0: return
            self.balance -= self.tower_bet
            self.update_balance_display()
            self.tower_level = 0
            self.safe_indices = [random.sample([0, 1, 2], 2 if i < 2 else 1) for i in range(5)]
            self.reset_tower_ui()
            self.tower_action_btn.configure(text="ЗАБРАТЬ", fg_color="#E67E22")
            self.refresh_tower_game()
        else:
            prize = int(
                self.tower_bet * self.tower_rows_widgets[self.tower_level - 1]["m"]) if self.tower_level > 0 else 0
            self.balance += prize
            self.finish_tower_game()

    def reset_tower_ui(self):
        for r in self.tower_rows_widgets:
            for b in r["btns"]: b.configure(fg_color="#333", state="disabled")

    def refresh_tower_game(self):
        current_prize = int(
            self.tower_bet * self.tower_rows_widgets[self.tower_level - 1]["m"]) if self.tower_level > 0 else 0
        self.tower_win_lbl.configure(text=f"Выигрыш: {current_prize}")
        for i, r in enumerate(self.tower_rows_widgets):
            for idx, b in enumerate(r["btns"]):
                if i == self.tower_level:
                    b.configure(state="normal", fg_color="#444", command=lambda x=idx: self.tower_click(x))
                else:
                    b.configure(state="disabled")

    def tower_click(self, idx):
        if idx in self.safe_indices[self.tower_level]:
            self.tower_rows_widgets[self.tower_level]["btns"][idx].configure(fg_color="#2ECC71")
            self.tower_level += 1
            if self.tower_level >= 5:
                self.tower_action()
            else:
                self.refresh_tower_game()
        else:
            self.tower_rows_widgets[self.tower_level]["btns"][idx].configure(fg_color="#E74C3C")
            self.finish_tower_game()

    def finish_tower_game(self):
        self.tower_level = -1
        self.tower_action_btn.configure(text="СТАВКА", fg_color="#3498DB")
        self.update_balance_display()
        for i, r in enumerate(self.tower_rows_widgets):
            for idx, b in enumerate(r["btns"]):
                if b.cget("fg_color") not in ["#2ECC71", "#E74C3C"]:
                    if idx in self.safe_indices[i]: b.configure(fg_color="#1E5631")

    def init_dreidel_game(self):
        for widget in self.tab_dreidel.winfo_children(): widget.destroy()
        c = ctk.CTkFrame(self.tab_dreidel, fg_color="#212121", corner_radius=20)
        c.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.5, relheight=0.6)
        self.dr_res = ctk.CTkLabel(c, text="?", font=("Arial", 120, "bold"), text_color="gold")
        self.dr_res.pack(pady=20)
        self.dr_status = ctk.CTkLabel(c, text="Ставь и крути!", font=("Arial", 20, "bold"), text_color="#777")
        self.dr_status.pack(pady=10)

        ctk.CTkButton(c, text="КРУТИТЬ (50)", font=("Arial", 25, "bold"), width=200, height=70, fg_color="#E67E22",
                      command=self.spin_dreidel).pack(pady=20)

    def spin_dreidel(self):
        if self.balance < 50:
            self.dr_status.configure(text="Недостаточно шекелей!", text_color="red")
            return

        self.balance -= 50
        self.update_balance_display()

        self.dr_status.configure(text="Крутим-мутим...", text_color="#777")

        chars = ["נ", "ג", "ה", "ש"]
        self.animate_spin(chars, 20)

    def animate_spin(self, chars, counter):
        if counter > 0:
            random_char = random.choice(chars)
            self.dr_res.configure(text=random_char, text_color="white")
            delay = 50 + (20 - counter) * 5
            self.after(delay, lambda: self.animate_spin(chars, counter - 1))
        else:
            results = {
                "נ": (0, "Ничего не произошло (Нун)", "white"),
                "ג": (150, "ВЫ ВЫИГРАЛИ +150! (Гимель)", "#00FF00"),
                "ה": (75, "ПОЛОВИНА БАНКА +75 (Хэй)", "gold"),
                "ש": (-50, "ШТРАФ -50 (Шин)", "#FF4444")
            }

            char = random.choice(["נ", "ג", "ה", "ש"])
            prize, status_text, color = results[char]

            self.balance += prize
            self.dr_res.configure(text=char, text_color=color)

            self.dr_status.configure(text=status_text, text_color=color)

            self.update_balance_display()

if __name__ == "__main__":
    app = GesheftApp()
    app.mainloop()