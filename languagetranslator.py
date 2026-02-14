import tkinter as tk 
from tkinter import ttk, messagebox 
from deep_translator import GoogleTranslator 
from gtts import gTTS 
import pygame 
import tempfile 
import threading 
import time 
import os 
 
# Initialize pygame mixer once 
pygame.mixer.init() 
 
# Supported languages 
translator = GoogleTranslator() 
supported = translator.get_supported_languages(as_dict=True) 
sorted_lang_names = sorted(supported.keys(), key=lambda x: x.lower()) 
 
class LanguageTranslatorApp: 
    def __init__(self, root): 
        self.root = root 
        self.root.title("  Translator & TTS") 
        self.root.geometry("700x500") 
        self.root.configure(bg="#f5f5f5") 
 
        self.last_translated_text = "" 
        self.last_audio_file = None 
        self.last_lang_code = "" 
 
        # Custom fonts 
        self.input_font = ("Helvetica", 12) 
        self.output_font = ("Helvetica", 12) 
 
        self.create_widgets() 
 
    def create_widgets(self): 
        # Input textbox 
        tk.Label(self.root, text="Enter Text:", bg="#f5f5f5", 
        font=self.input_font).pack(anchor="w", padx=10, pady=(10,0)) 
        self.input_textbox = tk.Text(self.root, height=4, wrap="word", bd=2, relief="groove", 
        font=self.input_font) 
        self.input_textbox.pack(fill="x", padx=10) 

        lang_frame = tk.Frame(self.root, bg="#f5f5f5") 
        lang_frame.pack(padx=10, pady=5, fill="x") 
 
        tk.Label(lang_frame, text="Translate To:", bg="#f5f5f5", 
        font=self.input_font).pack(side="left") 
        self.translate_var = tk.StringVar() 
        self.translate_combobox = ttk.Combobox(lang_frame, textvariable=self.translate_var, 
        width=25, font=self.input_font) 
        self.translate_combobox.pack(side="left", padx=5) 
        self.translate_combobox['values'] = sorted_lang_names 
        self.translate_combobox.bind('<KeyRelease>', self.auto_complete) 
        self.translate_combobox.bind('<Return>', self.enter_key_select) 
        self.translate_combobox.current(sorted_lang_names.index("english")) 
 
        # Buttons 
        btn_frame = tk.Frame(self.root, bg="#f5f5f5") 
        btn_frame.pack(pady=10) 
        self.translate_btn = tk.Button(btn_frame, text="    Translate & Speak", bg="black", 
        fg="white", 
                                              width=20, bd=0, font=self.input_font, command=self.translate_text) 
        self.translate_btn.pack(side="left", padx=5) 
        
        self.listen_again_btn = tk.Button(btn_frame, text="    Listen Again", bg="black", 
        fg="white", 
                                                  width=18, bd=0, font=self.input_font, command=self.listen_again, 
        state="disabled") 
        self.listen_again_btn.pack(side="left", padx=5) 
        
        # Output textbox 
        tk.Label(self.root, text="Output:", bg="#f5f5f5", 
        font=self.output_font).pack(anchor="w", padx=10, pady=(5,0)) 
        self.output_textbox = tk.Text(self.root, height=10, wrap="word", bd=2, relief="groove", 
        font=self.output_font) 
        self.output_textbox.pack(fill="both", expand=True, padx=10, pady=(0,10)) 
        
                # Status label 
        self.status_label = tk.Label(self.root, text="Idle...", fg="#007ACC", bg="#f5f5f5", 
        font=self.input_font) 
        self.status_label.pack(pady=5, fill="x") 
        
    # --- Autocomplete --- 
    def auto_complete(self, event): 
        typed = self.translate_var.get().lower() 
        cursor_pos = self.translate_combobox.index(tk.INSERT) 
        if typed == "": 
          self.translate_combobox['values'] = sorted_lang_names 
          return 
        matches = [lang for lang in sorted_lang_names if lang.lower().startswith(typed)] 
        self.translate_combobox['values'] = matches 
        self.translate_combobox.icursor(cursor_pos) 
 
    def enter_key_select(self, event): 
        typed = self.translate_var.get() 
        matches = [lang for lang in sorted_lang_names if lang.lower().startswith(typed.lower())] 
        if matches: 
            self.translate_var.set(matches[0]) 
            self.translate_combobox.icursor(tk.END) 
        return "break" 
 
    # --- Translate and play --- 
    def translate_text(self): 
        text = self.input_textbox.get("1.0", tk.END).strip() 
        if not text: 
            messagebox.showwarning("Input Required", "Please enter text to translate.") 
            self.status_label.config(text="Idle...") 
            return 
 
        target_lang_name = self.translate_var.get() 
        target_lang_code = supported.get(target_lang_name, target_lang_name) 
        self.last_lang_code = target_lang_code 
 
        try: 
            self.status_label.config(text="Translating...") 
            self.root.update() 
            translated_text = GoogleTranslator(source='auto', 
            target=target_lang_code).translate(text) 
            self.last_translated_text = translated_text 
 
            # Generate TTS safely for Windows 
            self.status_label.config(text="Generating speech...") 
            temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") 
            temp_audio.close() 
            tts = gTTS(text=translated_text, lang=target_lang_code, slow=False) 
            tts.save(temp_audio.name) 
            self.last_audio_file = temp_audio.name 
 
            # Clear output and speak 
            self.output_textbox.delete("1.0", tk.END) 
            self.status_label.config(text="Speaking...") 
 
            threading.Thread(target=self.karaoke_and_play, args=(translated_text, 
            temp_audio.name), daemon=True).start() 
            self.listen_again_btn.config(state="normal") 
 
        except Exception as e: 
            self.status_label.config(text="Error  ") 
            messagebox.showerror("Error", str(e)) 
 
    # --- Karaoke highlighting and playback --- 
    def karaoke_and_play(self, text, audio_file): 
        words = text.split() 
        try: 
            pygame.mixer.music.load(audio_file) 
            pygame.mixer.music.play() 
        except Exception as e: 
            print("Audio playback error:", e) 
            self.status_label.config(text="Audio error  ") 
            return 
 
        for i, word in enumerate(words): 
            self.output_textbox.delete("1.0", tk.END) 
            self.output_textbox.insert("1.0", " ".join(words[:i+1])) 
            self.output_textbox.see("1.0") 
            self.root.update() 
            time.sleep(0.25) 
 
        self.status_label.config(text="Done ✔") 
 
    # --- Listen Again --- 
    def listen_again(self): 
        if self.last_translated_text and self.last_audio_file: 
            self.output_textbox.delete("1.0", tk.END) 
            self.status_label.config(text="Replaying...") 
            threading.Thread(target=self.karaoke_and_play, args=(self.last_translated_text, 
        self.last_audio_file), daemon=True).start() 
        else: 
            messagebox.showinfo("Info", "No previous translation available.") 
            self.status_label.config(text="Idle...") 
 
    # --- Cleanup --- 
    def on_close(self): 
        try: 
            if self.last_audio_file and os.path.exists(self.last_audio_file): 
                os.unlink(self.last_audio_file) 
        except: 
            pass 
        pygame.mixer.quit() 
        self.root.destroy() 
 
if __name__ == "__main__": 
    root = tk.Tk() 
    app = LanguageTranslatorApp(root) 
    root.protocol("WM_DELETE_WINDOW", app.on_close) 
    root.mainloop() 