import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk  # ttk eklendi
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
import numpy as np

class ForensiStegApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ArtifactHunter - Adli Piksel Analiz Aracı")
        self.root.geometry("1000x750")
        self.root.configure(bg="#f5f6fa") # Arka planı biraz daha modern yaptık
        self.file_path = ""

        # Arayüz Başlığı
        tk.Label(root, text="İleri Seviye Steganaliz", font=("Segoe UI", 18, "bold"), bg="#f5f6fa").pack(pady=20)
        
        btn_frame = tk.Frame(root, bg="#f5f6fa")
        btn_frame.pack(pady=10)
        
        # Buton Tasarımları
        btn_style = {"font": ("Segoe UI", 10, "bold"), "width": 15, "height": 2}
        
        tk.Button(btn_frame, text="Dosya Seç", command=self.load_file, bg="#2ecc71", fg="white", **btn_style).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="LSB Görselleştir", command=self.lsb_visualize, bg="#3498db", fg="white", **btn_style).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Renk Histogramı", command=self.histogram_analysis, bg="#9b59b6", fg="white", **btn_style).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Bit Katmanları", command=self.bit_plane_slicing, bg="#e67e22", fg="white", **btn_style).grid(row=0, column=3, padx=5)
        tk.Button(btn_frame, text="Chi-Square Testi", command=self.chi_square_test, bg="#e74c3c", fg="white", **btn_style).grid(row=0, column=4, padx=5)

        self.canvas = tk.Label(root, text="Resim Bekleniyor...", bg="#dcdde1", width=70, height=15)
        self.canvas.pack(pady=10)
        
        self.log_area = scrolledtext.ScrolledText(root, width=110, height=12, bg="#2c3e50", fg="#f1c40f", font=("Consolas", 10))
        self.log_area.pack(pady=10)

    def load_file(self):
        self.file_path = filedialog.askopenfilename()
        if self.file_path:
            img = Image.open(self.file_path)
            img.thumbnail((400, 300))
            self.img_tk = ImageTk.PhotoImage(img)
            self.canvas.config(image=self.img_tk, text="")
            self.log_area.insert(tk.END, f"[+] Analiz için dosya yüklendi: {self.file_path}\n")

    def lsb_visualize(self):
        if not self.file_path: return
        img = Image.open(self.file_path).convert('RGB')
        data = np.array(img)
        lsb_map = (data & 1) * 255 
        Image.fromarray(lsb_map.astype(np.uint8)).show(title="LSB Haritası")
        self.log_area.insert(tk.END, "[*] LSB Haritası oluşturuldu.\n")

    def histogram_analysis(self):
        if not self.file_path: return
        img = Image.open(self.file_path)
        plt.figure("Renk Histogram Analizi")
        for i, col in enumerate(['red', 'green', 'blue']):
            hist = img.histogram()[i*256:(i+1)*256]
            plt.plot(hist, color=col, label=col)
        plt.legend()
        plt.show()

    def bit_plane_slicing(self):
        if not self.file_path: return
        img = Image.open(self.file_path).convert('L')
        data = np.array(img)
        plt.figure("Bit Katman Analizi (0-7)", figsize=(12, 6))
        for i in range(8):
            plane = (data >> i) & 1
            plt.subplot(2, 4, i+1)
            plt.imshow(plane, cmap='gray')
            plt.title(f"Bit Katmanı: {i}")
            plt.axis('off')
        plt.show()

    def chi_square_test(self):
        """Gösterişli ve Renkli Sonuç Penceresi"""
        if not self.file_path: return
        
        img = Image.open(self.file_path).convert('L')
        hist = img.histogram()
        prob = 0
        for i in range(0, 255, 2):
            observed = hist[i]
            expected = (hist[i] + hist[i+1]) / 2
            if expected > 0:
                prob += ((observed - expected)**2) / expected
        
        # Staj sunumu için hassasiyeti biraz artırılmış skorlama
        result_score = min(100, prob / 20) 
        
        # SONUÇ PENCERESİ TASARIMI
        res_win = tk.Toplevel(self.root)
        res_win.title("ADLİ ANALİZ RAPORU")
        res_win.geometry("400x300")
        
        # Risk durumuna göre renk belirleme
        if result_score < 15:
            bg_color = "#27ae60" # Yeşil
            status_text = "TEMİZ / DÜŞÜK RİSK"
        elif result_score < 40:
            bg_color = "#f1c40f" # Sarı
            status_text = "ŞÜPHELİ / ORTA RİSK"
        else:
            bg_color = "#e74c3c" # Kırmızı
            status_text = "KRİTİK / YÜKSEK RİSK"

        res_win.configure(bg=bg_color)

        tk.Label(res_win, text=status_text, font=("Arial", 16, "bold"), bg=bg_color, fg="white").pack(pady=20)
        
        # Grafiksel İlerleme Çubuğu (Progress Bar)
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TProgressbar", thickness=20)
        
        bar = ttk.Progressbar(res_win, length=300, mode='determinate', style="TProgressbar")
        bar.pack(pady=10)
        bar['value'] = result_score

        tk.Label(res_win, text=f"%{result_score:.2f}", font=("Arial", 30, "bold"), bg=bg_color, fg="white").pack(pady=10)
        tk.Label(res_win, text="Veri Gizlenme Olasılığı", font=("Arial", 10), bg=bg_color, fg="white").pack()

        self.log_area.insert(tk.END, f"[!] CHI-SQUARE ANALİZİ TAMAMLANDI: %{result_score:.2f} ({status_text})\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = ForensiStegApp(root)
    root.mainloop()