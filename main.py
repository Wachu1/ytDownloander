import ssl
import certifi
import subprocess
import os
from pytubefix import YouTube
import customtkinter
from tkinter import filedialog

ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())

app = customtkinter.CTk()
app.geometry("1280x720")
app.title("ytDownloander")

label = customtkinter.CTkLabel(app, text="URL video:", fg_color="transparent")
label.pack(pady=10)

url_entry = customtkinter.CTkEntry(app, width=500, placeholder_text="Wklej link do YouTube")
url_entry.pack(pady=10)

status_label = customtkinter.CTkLabel(app, text="")
status_label.pack(pady=10)

progressbar = customtkinter.CTkProgressBar(app, width=400)
progressbar.set(0)
progressbar.pack(pady=10)

current_filesize = 0

def on_progress(stream, chunk, bytes_remaining):
    """Callback do aktualizacji paska postępu"""
    downloaded = current_filesize - bytes_remaining
    progress = downloaded / current_filesize
    progressbar.set(progress)
    app.update_idletasks()

def download():
    global current_filesize
    url = url_entry.get()
    if not url:
        status_label.configure(text="❌ Wklej link do YouTube!")
        return

    try:
        yt = YouTube(url, on_progress_callback=on_progress)

        status_label.configure(text="⬇️ Pobieram wideo i audio...")
        app.update_idletasks()

        video_stream = yt.streams.filter(adaptive=True, only_video=True).order_by('resolution').desc().first()
        audio_stream = yt.streams.filter(adaptive=True, only_audio=True).order_by('abr').desc().first()

        current_filesize = video_stream.filesize
        progressbar.set(0)
        video_file = video_stream.download(filename='video_temp.mp4')

        current_filesize = audio_stream.filesize
        progressbar.set(0)
        audio_file = audio_stream.download(filename='audio_temp.mp4')

        output_file = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=[("Plik MP4", "*.mp4")],
            title="Zapisz jako"
        )

        if not output_file:
            status_label.configure(text="❌ Anulowano zapis")
            return

        status_label.configure(text="⚙️ Łączenie plików...")
        app.update_idletasks()

        subprocess.run([
            "ffmpeg", "-y", "-i", video_file, "-i", audio_file,
            "-c:v", "copy", "-c:a", "aac", output_file
        ], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)

        try:
            os.remove(video_file)
            os.remove(audio_file)
        except:
            pass

        status_label.configure(text=f"✅ Gotowe! Zapisano jako:\n{output_file}")
        progressbar.set(1)

    except Exception as e:
        status_label.configure(text=f"❌ Błąd: {e}")

download_button = customtkinter.CTkButton(app, text="Pobierz", command=download)
download_button.pack(pady=20)

app.mainloop()
