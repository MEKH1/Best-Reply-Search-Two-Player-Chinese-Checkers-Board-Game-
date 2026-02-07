const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");

const API="http://127.0.0.1:8000";

let HEX_SIZE = 28;
let OFFSET_X = 0;
let OFFSET_Y = 0;

let board=[];
let state=null;
let zones=null;
let selected=null;
let gameOver = false;
let legalMoves=[];


// ---------- INIT ----------

async function init(){  
     board = await fetch(API+"/board").then(r=>r.json());
    state = (await fetch(API+"/state").then(r=>r.json())).state;
    zones = await fetch(API+"/zones").then(r=>r.json());

    resizeCanvas();
    draw();
}

init();


// ---------- HEX TO PIXEL ----------

function hexToPixel(x,y){

    return [
        HEX_SIZE*(Math.sqrt(3)*x + Math.sqrt(3)/2*y)+OFFSET_X,
        HEX_SIZE*(1.5*y)+OFFSET_Y
    ];
}


// ---------- DRAW HEX ----------

function drawHex(coord,color="#ddd"){

    const [px,py]=hexToPixel(coord[0],coord[1]);

    ctx.beginPath();

    for(let i=0;i<6;i++){
        let a=Math.PI/3*i + Math.PI/6;
        let vx=px + HEX_SIZE*Math.cos(a);
        let vy=py + HEX_SIZE*Math.sin(a);
        if(i===0) ctx.moveTo(vx,vy);
        else ctx.lineTo(vx,vy);
    }

    ctx.closePath();
    ctx.fillStyle=color;
    ctx.fill();
    ctx.stroke();
}


// ---------- DRAW PIECE ----------

function drawPiece(coord,player){

    const [px,py]=hexToPixel(coord[0],coord[1]);

    const color={A:"#ff6b9e",B:"#4dd0e1"};

    ctx.beginPath();
    ctx.arc(px,py,HEX_SIZE/2.2,0,Math.PI*2);
    ctx.fillStyle=color[player];
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle="black";
    ctx.font="14px Arial";
    ctx.textAlign="center";
    ctx.textBaseline="middle";
    ctx.fillText(player,px,py);
}


// ---------- DRAW ----------

function draw(){

    ctx.clearRect(0,0,canvas.width,canvas.height);

    for(let c of board){

        let col = "#ddd";

        // ---------- Home zones ----------
        if(zones.home.A.some(z => z[0]==c[0] && z[1]==c[1])) col="#ffc1d3";
        if(zones.home.B.some(z => z[0]==c[0] && z[1]==c[1])) col="#a8f0ff";

        // ---------- Legal move highlight ----------
        if(legalMoves.some(m => m[m.length-1][0]==c[0] && m[m.length-1][1]==c[1]))
            col="#8ef58e";

        // Highlight selected stone tile
        if(selected && selected[0] === c[0] && selected[1] === c[1])
            col="#fff59d";

        drawHex(c,col);
    }

    // ---------- Draw pieces ----------
    for(let p in state){
        for(let piece of state[p]){
            drawPiece(piece,p);
        }
    }

    // dim board when game finished
    if(gameOver){
        ctx.fillStyle = "rgba(0,0,0,0.35)";
        ctx.fillRect(0,0,canvas.width,canvas.height);
    }
}



// ---------- CLICK ----------
canvas.onclick = async e => {

    //  Stop interaction if game finished
    if(gameOver) return;

    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;

    let c = findHex(mx,my);
    if(!c) return;
if(selected && state["B"].some(p => p[0] === c[0] && p[1] === c[1])){
    selected = c;

    let res = await fetch(API+"/legal_moves",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({player:"B",move:[c]})
    });

    legalMoves = await res.json();
    draw();
    return;
}


    // ---------- Selecting a stone ----------
    if(!selected){

        //  Only allow selecting USER stones
        
        if(!state["B"].some(p => p[0] === c[0] && p[1] === c[1])){
            showToast("Select one of your stones.");
            return;
        }

        selected = c;

        let res = await fetch(API+"/legal_moves",{
            method:"POST",
            headers:{"Content-Type":"application/json"},
            body:JSON.stringify({player:"B",move:[c]})
        });

        legalMoves = await res.json();
    }


    // ---------- Selecting destination ----------
    else{

        await move(selected,c);

        selected = null;
        legalMoves = [];
    }

    draw();
};



// ---------- FIND HEX ----------

function findHex(mx,my){

    for(let c of board){

        let [px,py]=hexToPixel(c[0],c[1]);
        if(Math.hypot(mx-px,my-py)<HEX_SIZE) return c;
    }

    return null;
}


const toastEl = document.getElementById("toast");
let toastTimer = null;

function showToast(msg, type="error", ms=2000){
  toastEl.textContent = msg;
  toastEl.className = `toast ${type}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toastEl.className = "toast hidden";
  }, ms);
}


// ---------- MOVE ----------

async function move(from, to){

  try{
    const res = await fetch(API + "/player_move",{
      method:"POST",
      headers:{ "Content-Type":"application/json" },
      body: JSON.stringify({
        player:"B",
        move:[from,to]
      })
    });

    // ---------- Illegal move ----------
    if(!res.ok){
      let msg = "Illegal move. Try another legal move.";
      try{
        const err = await res.json();
        if(err && err.detail) msg = String(err.detail);
      }catch(_){}

      showToast(msg, "error");
      return;
    }

    // ---------- Successful move ----------
    const data = await res.json();

    state = data.state;

    selected = null;
    legalMoves = [];

    draw();

    // check winner
    if(data.winner !== null && data.winner !== undefined){
    showWinner(data.winner);
    }


  }catch(e){
    showToast("Network error. Check server is running.", "error");
  }
}

function showWinner(player){

    gameOver = true;

    const popup = document.getElementById("winnerPopup");
    const text = document.getElementById("winnerText");

    if(player === "B")
        text.innerText = "You Win!";
    else
        text.innerText = "AI Wins!";

    popup.classList.remove("hidden");
}

async function restartGame(){

    const res = await fetch(API + "/restart", {
        method:"POST"
    });

    const data = await res.json();

    state = data.state;

    gameOver = false;
    selected = null;
    legalMoves = [];

    document.getElementById("winnerPopup").classList.add("hidden");

    draw();
}

function resizeCanvas(){

    const rect = canvas.getBoundingClientRect();

    const dpr = window.devicePixelRatio || 1;

    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    updateBoardScale(rect.width, rect.height);

    draw();
}
function updateBoardScale(width, height){

    HEX_SIZE = Math.min(width, height) / 30;

    OFFSET_X = width / 2;
    OFFSET_Y = height / 2;
}
window.addEventListener("resize", resizeCanvas);
