
from flask import Flask, request, jsonify, render_template_string
from flask_socketio import SocketIO, emit, join_room
from datetime import datetime
import uuid

app = Flask(__name__)
app.config["SECRET_KEY"] = "pywhatsapp-secret-key-change-this"

socketio = SocketIO(app, cors_allowed_origins="*")

users = {}
messages = {}
groups = {}

HTML = """
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PYWhatsApp</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#0b141a;color:white;font-family:Arial}
header{background:#202c33;padding:20px;font-size:24px;color:#25d366;font-weight:bold}
.container{display:flex;height:calc(100vh - 65px)}
.sidebar{width:320px;background:#111b21;padding:15px}
.chat{flex:1;display:flex;flex-direction:column}
input,button{padding:13px;border:0;border-radius:8px;margin:4px}
input{background:#202c33;color:white}
button{background:#25d366;cursor:pointer;font-weight:bold}
#messages{flex:1;padding:20px;overflow:auto}
.message{background:#202c33;padding:12px;margin:8px;border-radius:10px;max-width:75%;overflow-wrap:anywhere}
.mine{background:#005c4b;margin-left:auto}
.bottom{padding:12px;background:#202c33;display:flex}
.bottom input{flex:1}
#login{padding:30px;text-align:center}
#app{display:none}
@media(max-width:600px){.sidebar{width:110px;padding:5px}.sidebar input{width:95%}}
</style>
</head>
<body>
<header>🟢 PYWhatsApp</header>

<div id="login">
<h2>PYWhatsApp'a Hoş Geldin</h2>
<input id="username" placeholder="Kullanıcı adın">
<button onclick="login()">Giriş Yap</button>
</div>

<div id="app" class="container">
<div class="sidebar">
<h3>Sohbetler</h3>
<input id="target" placeholder="Alıcı kullanıcı adı">
<p>🌍 Her yerden erişilebilir</p>
</div>
<div class="chat">
<div id="messages"></div>
<div class="bottom">
<input id="message" placeholder="Mesaj yaz...">
<button onclick="sendMessage()">Gönder</button>
</div>
</div>
</div>

<script src="https://cdn.socket.io/4.7.5/socket.io.min.js"></script>
<script>
let socket, username;

function login(){
 username=document.getElementById("username").value.trim();
 if(!username)return alert("Kullanıcı adı gir!");
 socket=io();
 socket.on("connect",()=>{
  socket.emit("login",{username});
  document.getElementById("login").style.display="none";
  document.getElementById("app").style.display="flex";
 });
 socket.on("message",data=>showMessage(data));
}

function sendMessage(){
 let text=document.getElementById("message").value.trim();
 let target=document.getElementById("target").value.trim();
 if(!text||!target)return alert("Alıcı ve mesaj gerekli!");
 socket.emit("send_message",{sender:username,target,text});
 document.getElementById("message").value="";
}

function showMessage(data){
 let box=document.createElement("div");
 box.className="message"+(data.sender===username?" mine":"");
 box.textContent=data.sender+": "+data.text;
 document.getElementById("messages").appendChild(box);
 box.scrollIntoView();
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@socketio.on("login")
def login_user(data):
    username = data.get("username", "").strip()
    if not username:
        return
    users[username] = request.sid
    join_room(username)

@socketio.on("send_message")
def send_message(data):
    sender = data.get("sender", "").strip()
    target = data.get("target", "").strip()
    text = data.get("text", "").strip()

    if not sender or not target or not text:
        return

    message = {
        "id": str(uuid.uuid4()),
        "sender": sender,
        "text": text,
        "time": datetime.utcnow().isoformat(),
        "status": "iletildi"
    }

    messages.setdefault(sender + ":" + target, []).append(message)
    socketio.emit("message", message, room=target)
    socketio.emit("message", message, room=sender)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=10000)
