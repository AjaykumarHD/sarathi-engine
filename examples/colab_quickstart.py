"""
Run this inside any future Google Colab notebook after pushing sarathi-engine to GitHub:

Cell 1:
  !apt-get -qq install -y ffmpeg
  !wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O /usr/local/bin/cloudflared
  !chmod +x /usr/local/bin/cloudflared
  # Also install your Gnani Python SDK package from your original Colab Cell 1
  !pip install -q "git+https://github.com/<YOUR_GITHUB_USERNAME>/sarathi-engine.git"

Cell 2:
  import os, re, subprocess, uvicorn
  from google.colab import userdata

  os.environ["GNANI_API_KEY"] = userdata.get("GNANI_API_KEY")
  os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")

  from server.app import app

  tunnel = subprocess.Popen(
      ["cloudflared", "tunnel", "--url", "http://127.0.0.1:8000"],
      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
  )
  for _ in range(100):
      line = tunnel.stdout.readline()
      m = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", line)
      if m:
          print("OPEN SARATHI:", m.group(0))
          break

  await uvicorn.Server(uvicorn.Config(app, host="0.0.0.0", port=8000)).serve()
"""
