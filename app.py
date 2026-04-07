from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp
import os

app = Flask(__name__)

# Render uses a temporary disk, we'll store files here briefly
TMP_DIR = "downloads"
if not os.path.exists(TMP_DIR):
    os.makedirs(TMP_DIR)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search_videos():
    query = request.json.get('query')
    # Using extract_flat for speed in the cloud
    ydl_opts = {'extract_flat': True, 'quiet': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            results = ydl.extract_info(f"ytsearch50:{query}", download=False)['entries']
            return jsonify(results)
        except: return jsonify([])

@app.route('/get_stream', methods=['POST'])
def get_stream():
    url = request.json.get('url')
    with yt_dlp.YoutubeDL({'format': 'best'}) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            return jsonify({"url": info['url']})
        except: return jsonify({"url": url})

@app.route('/download', methods=['POST'])
def download_video():
    url = request.json.get('url')
    
    # Unique filename to avoid multi-user conflicts
    outtmpl = os.path.join(TMP_DIR, '%(title)s.%(ext)s')
    
    ydl_opts = {
        'outtmpl': outtmpl,
        'format': 'best',
        'noplaylist': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
            
            # This sends the file to your dad's phone "Downloads" folder
            return send_file(file_path, as_attachment=True)
    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
