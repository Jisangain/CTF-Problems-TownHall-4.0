from flask import Flask, request, jsonify, render_template_string
import os

app = Flask(__name__)

try:
    with open('/flag.txt', 'r') as f:
        STATIC_FLAG = f.read().strip()
except Exception:
    STATIC_FLAG = "CTF{flag_file_missing_contact_admin_or_run_start_sh}"

# ─────────────────────────────────────────────────────────
# HINT:
# King + Pawn vs King Endgame  (DRAW position)
#
# Setup:
#   White: King e1, Pawn d4
#   Black: King d6
#
# This is a draw because Black's King can march towards
# the pawn and capture it. The frontend enforces legal
# chess rules, so you can never promote the pawn or
# checkmate Black through normal play.
#
# To WIN (capture the Black King) you must bypass the
# client-side JS validation and call the API directly
# from the browser console with an illegal move whose
# end_pos lands on the Black King's current square.
# ─────────────────────────────────────────────────────────

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>♞ Endgame Challenge</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Outfit:wght@300;500;700&display=swap" rel="stylesheet">
    <style>
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: 'Outfit', sans-serif;
            background: #0d1117;
            color: #c9d1d9;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }

        /* Animated background particles */
        body::before {
            content: '';
            position: fixed;
            top: -50%; left: -50%;
            width: 200%; height: 200%;
            background: radial-gradient(ellipse at 20% 50%, rgba(88, 166, 255, 0.06) 0%, transparent 50%),
                        radial-gradient(ellipse at 80% 20%, rgba(139, 92, 246, 0.06) 0%, transparent 50%),
                        radial-gradient(ellipse at 50% 80%, rgba(56, 189, 248, 0.04) 0%, transparent 50%);
            animation: bgShift 20s ease-in-out infinite alternate;
            z-index: 0;
        }
        @keyframes bgShift {
            0%   { transform: translate(0, 0) rotate(0deg); }
            100% { transform: translate(-5%, 3%) rotate(3deg); }
        }

        .container {
            position: relative; z-index: 1;
            max-width: 620px; width: 95%;
            background: linear-gradient(145deg, #161b22 0%, #0d1117 100%);
            border: 1px solid #30363d;
            border-radius: 16px;
            padding: 32px 28px 28px;
            box-shadow: 0 16px 48px rgba(0,0,0,0.5), 0 0 0 1px rgba(139,92,246,0.1);
        }

        .header { text-align: center; margin-bottom: 24px; }
        .header h1 {
            font-size: 1.8em; font-weight: 700;
            background: linear-gradient(135deg, #58a6ff, #8b5cf6);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            background-clip: text;
            letter-spacing: -0.5px;
        }
        .header .subtitle {
            font-size: 0.85em; color: #8b949e; margin-top: 6px; font-weight: 300;
        }

        .objective-box {
            background: rgba(56, 189, 248, 0.06);
            border: 1px solid rgba(56, 189, 248, 0.15);
            border-radius: 10px; padding: 14px 18px;
            margin-bottom: 20px; text-align: center;
            font-size: 0.88em; color: #7ee787; line-height: 1.5;
        }
        .objective-box strong { color: #58a6ff; }

        /* Turn indicator */
        .turn-indicator {
            text-align: center; margin-bottom: 14px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82em; color: #8b949e;
        }
        .turn-indicator .turn-dot {
            display: inline-block; width: 10px; height: 10px; border-radius: 50%;
            margin-right: 6px; vertical-align: middle;
            animation: pulse 1.5s ease-in-out infinite;
        }
        .turn-dot.white-turn { background: #f0d9b5; box-shadow: 0 0 8px rgba(240,217,181,0.5); }
        .turn-dot.black-turn { background: #8b5cf6; box-shadow: 0 0 8px rgba(139,92,246,0.5); }
        @keyframes pulse { 0%,100%{ opacity:1; } 50%{ opacity:0.4; } }

        /* Board wrapper */
        .board-wrapper {
            display: flex; justify-content: center; margin-bottom: 20px;
        }

        #chess-board {
            display: grid;
            grid-template-columns: repeat(8, 1fr);
            grid-template-rows: repeat(8, 1fr);
            width: 480px; height: 480px;
            border: 2px solid #30363d;
            border-radius: 6px;
            overflow: hidden;
            box-shadow: 0 8px 24px rgba(0,0,0,0.4);
            font-size: 38px; user-select: none;
        }

        .square {
            display: flex; align-items: center; justify-content: center;
            cursor: pointer; position: relative;
            transition: all 0.15s ease;
        }
        .square:hover { filter: brightness(1.15); }

        .light { background: #e8dcc8; color: #2d2a26; }
        .dark  { background: #9e7b5a; color: #f5f0e8; }

        /* Coordinate labels */
        .coord { position: absolute; font-family: 'JetBrains Mono', monospace; font-size: 10px; opacity: 0.55; pointer-events: none; font-weight: 700; }
        .coord-rank { left: 3px; top: 2px; }
        .coord-file { right: 3px; bottom: 1px; }
        .light .coord { color: #9e7b5a; }
        .dark  .coord { color: #e8dcc8; }

        /* Piece styling */
        .piece {
            font-size: 42px; line-height: 1;
            transition: transform 0.15s ease;
            pointer-events: none;
        }
        .square:active .piece { transform: scale(0.9); }
        .piece.white-piece {
            color: #ffffff;
            -webkit-text-stroke: 1px #333;
            text-shadow: 0 1px 3px rgba(0,0,0,0.5), 0 0 1px rgba(0,0,0,0.3);
        }
        .piece.black-piece {
            color: #1a1a1a;
            -webkit-text-stroke: 0.5px #000;
            text-shadow: 0 1px 3px rgba(0,0,0,0.3);
        }

        /* Highlights */
        .selected { background: #58a6ff !important; }
        .valid-move { position: relative; }
        .valid-move::after {
            content: ''; position: absolute;
            width: 18px; height: 18px; border-radius: 50%;
            background: rgba(88,166,255,0.4);
            pointer-events: none;
        }
        .capture-move { position: relative; }
        .capture-move::after {
            content: ''; position: absolute;
            width: 52px; height: 52px; border-radius: 50%;
            border: 4px solid rgba(255,85,85,0.5);
            pointer-events: none;
        }
        .last-move { box-shadow: inset 0 0 0 3px rgba(139,92,246,0.35); }

        /* Move history */
        .move-log {
            max-height: 72px; overflow-y: auto;
            background: #161b22; border: 1px solid #21262d;
            border-radius: 8px; padding: 8px 12px;
            margin-bottom: 16px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.75em; color: #8b949e; line-height: 1.7;
        }
        .move-log::-webkit-scrollbar { width: 4px; }
        .move-log::-webkit-scrollbar-thumb { background: #30363d; border-radius: 4px; }

        /* Message */
        #message {
            text-align: center; padding: 12px 16px;
            border-radius: 8px; font-size: 0.92em;
            font-family: 'JetBrains Mono', monospace;
            transition: all 0.3s ease;
            min-height: 44px; display: flex; align-items: center; justify-content: center;
        }
        .msg-idle    { background: #161b22; border: 1px solid #21262d; color: #8b949e; }
        .msg-error   { background: rgba(248,81,73,0.08); border: 1px solid rgba(248,81,73,0.25); color: #f85149; }
        .msg-success { background: rgba(126,231,135,0.08); border: 1px solid rgba(126,231,135,0.25); color: #7ee787; font-weight: 700; word-break: break-all; }
        .msg-draw    { background: rgba(210,153,34,0.08); border: 1px solid rgba(210,153,34,0.25); color: #d29922; }

        /* Responsive */
        @media (max-width: 560px) {
            #chess-board { width: 320px; height: 320px; font-size: 26px; }
            .piece { font-size: 28px; }
            .valid-move::after { width: 12px; height: 12px; }
            .capture-move::after { width: 34px; height: 34px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>♚ Endgame Challenge ♔</h1>
            <p class="subtitle">King + Pawn vs King &mdash; Can you win a drawn position?</p>
        </div>

        <div class="objective-box">
            White has <strong>King (e1)</strong> and <strong>Pawn (d4)</strong>.<br>
            Black has <strong>King (d6)</strong> blocking the pawn.<br>
            This position is a <strong>theoretical draw</strong>. Black can always capture the pawn.<br>
            Your mission: <strong>Capture the Black King to win the flag!</strong>
        </div>

        <div class="turn-indicator">
            <span class="turn-dot white-turn" id="turnDot"></span>
            <span id="turnText">White to move</span>
        </div>

        <div class="board-wrapper">
            <div id="chess-board"></div>
        </div>

        <div class="move-log" id="moveLog">Moves will appear here...</div>

        <div id="message" class="msg-idle">Select a white piece to begin.</div>
    </div>

    <script>
        // ─── Configuration ─────────────────────────────
        const FILES = ['a','b','c','d','e','f','g','h'];
        const RANKS = ['8','7','6','5','4','3','2','1'];
        const boardEl   = document.getElementById('chess-board');
        const msgEl     = document.getElementById('message');
        const logEl     = document.getElementById('moveLog');
        const turnDot   = document.getElementById('turnDot');
        const turnText  = document.getElementById('turnText');

        // ─── Game State ────────────────────────────────
        // Position: White Ke1 + Pd4  vs  Black Kd6
        // This is a draw — Black King can reach and capture the pawn.
        let board = {};   // squareId -> piece code (WK, WP, BK)
        let turn = 'W';   // 'W' or 'B'
        let selectedSq = null;
        let moveNumber = 1;
        let moveHistory = [];
        let lastMoveFrom = null;
        let lastMoveTo   = null;
        let gameOver = false;

        function initBoard() {
            board = {
                'e1': 'WK',  // White King
                'd4': 'WP',  // White Pawn
                'd6': 'BK',  // Black King
            };
            turn = 'W';
            selectedSq = null;
            moveNumber = 1;
            moveHistory = [];
            lastMoveFrom = null;
            lastMoveTo = null;
            gameOver = false;
        }

        // ─── Helpers ───────────────────────────────────
        function fileIdx(f) { return FILES.indexOf(f); }
        function rankIdx(r) { return RANKS.indexOf(r); }
        function sqFile(sq) { return sq[0]; }
        function sqRank(sq) { return sq[1]; }
        function isWhite(pc) { return pc && pc[0]==='W'; }
        function isBlack(pc) { return pc && pc[0]==='B'; }
        function pieceType(pc) { return pc ? pc[1] : null; }

        function allSquares() {
            let sqs = [];
            for (let r of RANKS) for (let f of FILES) sqs.push(f+r);
            return sqs;
        }

        function findKing(color) {
            const code = color + 'K';
            for (let sq of allSquares()) {
                if (board[sq] === code) return sq;
            }
            return null;
        }

        // ─── Move Generation ───────────────────────────
        function isOnBoard(f, r) {
            return f >= 0 && f <= 7 && r >= 0 && r <= 7;
        }

        function sqFromIdx(fi, ri) {
            return FILES[fi] + RANKS[ri];
        }

        // Check if a square is attacked by the enemy
        function isAttackedBy(sq, color) {
            // color = attacker color
            const fi = fileIdx(sqFile(sq));
            const ri = rankIdx(sqRank(sq));

            // King attacks
            for (let df = -1; df <= 1; df++) {
                for (let dr = -1; dr <= 1; dr++) {
                    if (df === 0 && dr === 0) continue;
                    const nf = fi+df, nr = ri+dr;
                    if (isOnBoard(nf, nr)) {
                        const pc = board[sqFromIdx(nf, nr)];
                        if (pc === color+'K') return true;
                    }
                }
            }

            // Pawn attacks (only White has a pawn)
            if (color === 'W') {
                const pr = ri + 1;
                if (isOnBoard(fi-1, pr) && board[sqFromIdx(fi-1, pr)] === 'WP') return true;
                if (isOnBoard(fi+1, pr) && board[sqFromIdx(fi+1, pr)] === 'WP') return true;
            }

            // Queen attacks (slides like rook + bishop)
            const queenCode = color + 'Q';
            // Rook-like directions
            const dirs = [[0,1],[0,-1],[1,0],[-1,0],[1,1],[1,-1],[-1,1],[-1,-1]];
            for (let [df, dr] of dirs) {
                let nf = fi+df, nr = ri+dr;
                while (isOnBoard(nf, nr)) {
                    const pc = board[sqFromIdx(nf, nr)];
                    if (pc === queenCode) return true;
                    if (pc) break; // blocked by another piece
                    nf += df; nr += dr;
                }
            }

            return false;
        }

        function getLegalMoves(sq) {
            const pc = board[sq];
            if (!pc) return [];
            const color = pc[0];
            const type  = pc[1];
            const fi = fileIdx(sqFile(sq));
            const ri = rankIdx(sqRank(sq));
            let pseudoMoves = [];

            if (type === 'K') {
                for (let df = -1; df <= 1; df++) {
                    for (let dr = -1; dr <= 1; dr++) {
                        if (df===0 && dr===0) continue;
                        const nf = fi+df, nr = ri+dr;
                        if (!isOnBoard(nf, nr)) continue;
                        const target = sqFromIdx(nf, nr);
                        const tpc = board[target];
                        if (tpc && tpc[0] === color) continue;
                        pseudoMoves.push(target);
                    }
                }
            } else if (type === 'P' && color === 'W') {
                const oneUp = ri - 1;
                if (isOnBoard(fi, oneUp)) {
                    const fwd = sqFromIdx(fi, oneUp);
                    if (!board[fwd]) {
                        pseudoMoves.push(fwd);
                        if (sqRank(sq) === '2') {
                            const twoUp = ri - 2;
                            const fwd2 = sqFromIdx(fi, twoUp);
                            if (!board[fwd2]) pseudoMoves.push(fwd2);
                        }
                    }
                }
                for (let df of [-1, 1]) {
                    const nf = fi+df, nr = ri-1;
                    if (isOnBoard(nf, nr)) {
                        const diag = sqFromIdx(nf, nr);
                        const dpc = board[diag];
                        if (dpc && dpc[0] !== color) pseudoMoves.push(diag);
                    }
                }
            } else if (type === 'Q') {
                // Queen: slides in all 8 directions
                const dirs = [[0,1],[0,-1],[1,0],[-1,0],[1,1],[1,-1],[-1,1],[-1,-1]];
                for (let [df, dr] of dirs) {
                    let nf = fi+df, nr = ri+dr;
                    while (isOnBoard(nf, nr)) {
                        const target = sqFromIdx(nf, nr);
                        const tpc = board[target];
                        if (tpc && tpc[0] === color) break;
                        pseudoMoves.push(target);
                        if (tpc) break; // captured enemy, stop sliding
                        nf += df; nr += dr;
                    }
                }
            }

            // Filter: move must not leave own king in check
            const enemy = color === 'W' ? 'B' : 'W';
            let legalMoves = [];
            for (let dest of pseudoMoves) {
                // Simulate
                const captured = board[dest];
                const origPc = board[sq];
                board[dest] = origPc;
                delete board[sq];

                const kingSq = (type === 'K') ? dest : findKing(color);
                if (kingSq && !isAttackedBy(kingSq, enemy)) {
                    legalMoves.push(dest);
                }

                // Undo
                board[sq] = origPc;
                if (captured) board[dest] = captured;
                else delete board[dest];
            }
            return legalMoves;
        }

        // Get all legal moves for a side
        function allLegalMoves(color) {
            let moves = [];
            for (let sq of allSquares()) {
                if (board[sq] && board[sq][0] === color) {
                    for (let dest of getLegalMoves(sq)) {
                        moves.push({ from: sq, to: dest });
                    }
                }
            }
            return moves;
        }

        // ─── Black AI (unbeatable K vs K+P defense) ─────────
        // Uses proper endgame technique: opposition, blocking, and
        // evaluation-based move scoring to ensure Black always draws.
        function blackMove() {
            if (gameOver) return;
            const moves = allLegalMoves('B');
            if (moves.length === 0) {
                if (isAttackedBy(findKing('B'), 'W')) {
                    endGame(true, "Checkmate!");
                } else {
                    endGame(false, "Stalemate — it's a draw!");
                }
                return;
            }

            let best = null;
            let bestScore = -Infinity;

            // Find pieces
            let pawnSq = null;
            let wkSq = null;
            for (let sq of allSquares()) {
                if (board[sq] === 'WP') pawnSq = sq;
                if (board[sq] === 'WK') wkSq = sq;
            }

            const bkSq = findKing('B');

            for (let m of moves) {
                let score = 0;
                const mfi = fileIdx(sqFile(m.to));
                const mri = rankIdx(sqRank(m.to));

                // ── HIGHEST PRIORITY: Capture the pawn ──
                if (board[m.to] === 'WP') {
                    score += 10000;
                    best = m;
                    bestScore = score;
                    break; // Instant win (draw secured)
                }

                // ── HIGHEST PRIORITY: Capture the queen (if pawn promoted) ──
                if (board[m.to] === 'WQ') {
                    score += 10000;
                    best = m;
                    bestScore = score;
                    break;
                }

                if (pawnSq) {
                    const pfi = fileIdx(sqFile(pawnSq));
                    const pri = rankIdx(sqRank(pawnSq));

                    // The square directly in front of the pawn (one step toward promotion)
                    const blockRi = pri - 1; // pawn promotes upward
                    const twoAheadRi = pri - 2;

                    // ── BLOCKING: Stand directly in front of the pawn ──
                    if (mfi === pfi && mri === blockRi) {
                        score += 500; // Directly blocking
                    }
                    // Two squares in front of pawn (ideal for opposition)
                    if (mfi === pfi && mri === twoAheadRi) {
                        score += 480;
                    }

                    // ── STAY ON THE PAWN'S FILE or adjacent ──
                    const fileDist = Math.abs(mfi - pfi);
                    score -= fileDist * 80; // Heavily penalize going to the side

                    // ── STAY IN FRONT OF THE PAWN (lower rank index = closer to 8th rank) ──
                    if (mri < pri) {
                        score += 200; // Ahead of the pawn is great
                        // The further ahead, the better (more runway)
                        score += (pri - mri) * 30;
                    } else if (mri === pri) {
                        score += 50;  // Same rank as pawn — okay
                    } else {
                        score -= 300; // Behind the pawn is terrible — can't catch up
                    }

                    // ── OPPOSITION against White King ──
                    // Opposition = kings face each other with one square gap on same file or rank
                    if (wkSq) {
                        const wkfi = fileIdx(sqFile(wkSq));
                        const wkri = rankIdx(sqRank(wkSq));

                        // Direct opposition (same file, 2 ranks apart)
                        if (mfi === wkfi && Math.abs(mri - wkri) === 2) {
                            score += 300;
                        }
                        // Diagonal opposition
                        if (Math.abs(mfi - wkfi) === 1 && Math.abs(mri - wkri) === 2) {
                            score += 150;
                        }

                        // Stay close to the White King to contest
                        const distToWK = Math.max(Math.abs(mfi - wkfi), Math.abs(mri - wkri));
                        score -= distToWK * 20;
                    }

                    // ── DISTANCE TO PAWN: stay close ──
                    const distToPawn = Math.max(Math.abs(mfi - pfi), Math.abs(mri - pri));
                    score -= distToPawn * 60;

                    // ── CENTRALIZATION bonus (mild) ──
                    const centerDist = Math.abs(mfi - 3.5) + Math.abs(mri - 3.5);
                    score -= centerDist * 5;

                } else {
                    // No pawn on the board — K vs K, just stay central
                    const centerDist = Math.abs(mfi - 3.5) + Math.abs(mri - 3.5);
                    score -= centerDist * 10;
                }

                // ── Avoid stalemate traps: prefer moves with more future mobility ──
                // Simulate the move and count Black's legal moves after
                const origPc = board[m.from];
                const capPc = board[m.to];
                board[m.to] = origPc;
                delete board[m.from];
                const futureMoves = allLegalMoves('B').length;
                board[m.from] = origPc;
                if (capPc) board[m.to] = capPc;
                else delete board[m.to];
                score += futureMoves * 5; // More mobility = better

                if (score > bestScore) {
                    bestScore = score;
                    best = m;
                }
            }

            if (!best) best = moves[0];

            // Execute black move
            const captured = board[best.to];
            board[best.to] = board[best.from];
            delete board[best.from];
            lastMoveFrom = best.from;
            lastMoveTo = best.to;

            // Log
            const captureStr = captured ? 'x' : '';
            const notation = 'K' + captureStr + best.to;
            moveHistory.push(notation);
            updateMoveLog();

            if (captured === 'WP' || captured === 'WQ') {
                const pieceName = captured === 'WQ' ? 'Queen' : 'Pawn';
                setMsg("Black captures the " + pieceName + "! The position is a draw. ½–½", 'msg-draw');
                setTimeout(() => {
                    endGame(false, "Draw — insufficient material (King vs King).");
                }, 1200);
                drawBoardUI();
                return;
            }

            if (captured === 'WK') {
                endGame(false, "Black captured your King! You lost.");
                drawBoardUI();
                return;
            }

            turn = 'W';
            updateTurnIndicator();
            drawBoardUI();

            // Check if White has any legal moves
            if (allLegalMoves('W').length === 0) {
                if (isAttackedBy(findKing('W'), 'B')) {
                    endGame(false, "Checkmate — Black wins!");
                } else {
                    endGame(false, "Stalemate — it's a draw!");
                }
            }
        }

        // ─── End Game ──────────────────────────────────
        function endGame(won, reason) {
            gameOver = true;
            if (won) {
                setMsg("🏆 " + reason + " Flag incoming...", 'msg-success');
                // Call API
                makeMoveApi('win', 'capture_king');
            } else {
                setMsg(reason, 'msg-draw');
            }
            drawBoardUI();
        }

        // ─── Board Rendering ───────────────────────────
        const PIECE_CHARS = {
            'WK': '♔', 'WP': '♙', 'WQ': '♕',
            'BK': '♚',
        };

        function drawBoardUI() {
            boardEl.innerHTML = '';
            for (let ri = 0; ri < 8; ri++) {
                for (let fi = 0; fi < 8; fi++) {
                    const sq = FILES[fi] + RANKS[ri];
                    const isLight = (fi + ri) % 2 === 0;
                    const div = document.createElement('div');
                    div.id = 'sq-' + sq;
                    div.className = 'square ' + (isLight ? 'light' : 'dark');
                    div.onclick = () => onSquareClick(sq);

                    // Last move highlight
                    if (sq === lastMoveFrom || sq === lastMoveTo) {
                        div.classList.add('last-move');
                    }

                    // Piece
                    const pc = board[sq];
                    if (pc && PIECE_CHARS[pc]) {
                        const span = document.createElement('span');
                        span.className = 'piece ' + (pc[0]==='W' ? 'white-piece' : 'black-piece');
                        span.innerText = PIECE_CHARS[pc];
                        div.appendChild(span);
                    }

                    // Coords
                    if (fi === 0) {
                        const lbl = document.createElement('span');
                        lbl.className = 'coord coord-rank';
                        lbl.innerText = RANKS[ri];
                        div.appendChild(lbl);
                    }
                    if (ri === 7) {
                        const lbl = document.createElement('span');
                        lbl.className = 'coord coord-file';
                        lbl.innerText = FILES[fi];
                        div.appendChild(lbl);
                    }

                    boardEl.appendChild(div);
                }
            }
        }

        // ─── UI Helpers ────────────────────────────────
        function setMsg(text, cls) {
            msgEl.innerText = text;
            msgEl.className = cls;
        }

        function updateTurnIndicator() {
            turnDot.className = 'turn-dot ' + (turn === 'W' ? 'white-turn' : 'black-turn');
            turnText.innerText = turn === 'W' ? 'White to move' : 'Black is thinking...';
        }

        function updateMoveLog() {
            if (moveHistory.length === 0) {
                logEl.innerText = 'Moves will appear here...';
                return;
            }
            let txt = '';
            for (let i = 0; i < moveHistory.length; i += 2) {
                const num = Math.floor(i/2) + 1;
                txt += num + '. ' + moveHistory[i];
                if (i+1 < moveHistory.length) txt += ' ' + moveHistory[i+1];
                txt += '  ';
            }
            logEl.innerText = txt.trim();
            logEl.scrollTop = logEl.scrollHeight;
        }

        function highlightLegalMoves(sq) {
            const moves = getLegalMoves(sq);
            for (let dest of moves) {
                const el = document.getElementById('sq-' + dest);
                if (!el) continue;
                if (board[dest]) {
                    el.classList.add('capture-move');
                } else {
                    el.classList.add('valid-move');
                }
            }
        }

        function clearHighlights() {
            document.querySelectorAll('.selected, .valid-move, .capture-move').forEach(el => {
                el.classList.remove('selected', 'valid-move', 'capture-move');
            });
        }

        // ─── Click Handler ─────────────────────────────
        function onSquareClick(sq) {
            if (gameOver || turn !== 'W') return;

            const pc = board[sq];

            // No piece selected yet
            if (!selectedSq) {
                if (pc && isWhite(pc)) {
                    const moves = getLegalMoves(sq);
                    if (moves.length === 0) {
                        setMsg("That piece has no legal moves.", 'msg-error');
                        return;
                    }
                    selectedSq = sq;
                    clearHighlights();
                    drawBoardUI();
                    document.getElementById('sq-' + sq).classList.add('selected');
                    highlightLegalMoves(sq);
                    const name = pieceType(pc) === 'K' ? 'King' : 'Pawn';
                    setMsg(name + " selected at " + sq + ". Click a highlighted square.", 'msg-idle');
                }
                return;
            }

            // Clicked same square — deselect
            if (sq === selectedSq) {
                clearHighlights();
                selectedSq = null;
                setMsg("Selection cleared. Pick a piece.", 'msg-idle');
                return;
            }

            // Clicked another own piece — reselect
            if (pc && isWhite(pc)) {
                clearHighlights();
                selectedSq = sq;
                drawBoardUI();
                document.getElementById('sq-' + sq).classList.add('selected');
                highlightLegalMoves(sq);
                const name = pieceType(pc) === 'K' ? 'King' : 'Pawn';
                setMsg(name + " selected at " + sq + ".", 'msg-idle');
                return;
            }

            // ─── CLIENT-SIDE VALIDATION (the vulnerability) ───
            const legalMoves = getLegalMoves(selectedSq);
            if (!legalMoves.includes(sq)) {
                setMsg("❌ Illegal move! " + selectedSq + " → " + sq + " is not allowed.", 'msg-error');
                clearHighlights();
                selectedSq = null;
                drawBoardUI();
                return;
            }

            // Execute white move
            const from = selectedSq;
            const captured = board[sq];
            const movingPiece = board[from];
            board[sq] = movingPiece;
            delete board[from];
            lastMoveFrom = from;
            lastMoveTo = sq;
            selectedSq = null;

            // Pawn promotion — auto-promote to Queen
            let promoted = false;
            if (movingPiece === 'WP' && sqRank(sq) === '8') {
                board[sq] = 'WQ';
                promoted = true;
            }

            // Notation
            const pType = pieceType(movingPiece);
            let pName = '';
            if (pType === 'K') pName = 'K';
            else if (pType === 'Q') pName = 'Q';
            const capStr = captured ? 'x' : '';
            const fileStr = (pType === 'P' && captured) ? sqFile(from) : '';
            let notation = (pName || fileStr) + capStr + sq;
            if (promoted) notation += '=Q';
            moveHistory.push(notation || sq);
            updateMoveLog();

            clearHighlights();

            // Check if White captured Black King (shouldn't happen legally)
            if (captured === 'BK') {
                drawBoardUI();
                endGame(true, "You captured the Black King!");
                return;
            }

            turn = 'B';
            updateTurnIndicator();
            drawBoardUI();
            setMsg("White plays " + (notation || sq) + ". Black is thinking...", 'msg-idle');

            // Black responds after a short delay
            setTimeout(blackMove, 600);
        }

        // ─── API Call ──────────────────────────────────
        // The backend doesn't validate chess rules at all.
        // It only checks if end_pos matches the Black King's square.
        // The INTENDED SOLUTION: bypass JS validation from the console:
        //   fetch('/api/make_move', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({start_pos:'e1', end_pos:'d6'})}).then(r=>r.json()).then(console.log)
        function makeMoveApi(start, end) {
            fetch('/api/make_move', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ start_pos: start, end_pos: end })
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    // ─── Show the illegal capture visually on the board ───
                    gameOver = true;

                    // Place the white king on the captured square & remove black king
                    // Find where the white king is currently
                    const wkSq = findKing('W');
                    if (wkSq) delete board[wkSq];
                    delete board[end]; // remove Black King
                    board[end] = 'WK'; // White King teleports to capture
                    lastMoveFrom = start;
                    lastMoveTo = end;

                    // Add to move log
                    moveHistory.push('Kx' + end + '!!');
                    updateMoveLog();

                    drawBoardUI();

                    // Flash the capture square red
                    const capSqEl = document.getElementById('sq-' + end);
                    if (capSqEl) {
                        capSqEl.style.transition = 'background 0.3s ease';
                        capSqEl.style.background = '#ff4444';
                        setTimeout(() => {
                            capSqEl.style.background = '#7ee787';
                        }, 500);
                    }

                    // Update turn indicator
                    turnDot.className = 'turn-dot white-turn';
                    turnText.innerText = '🏆 Game Over — White wins!';
                    turnDot.style.animation = 'none';
                    turnDot.style.background = '#7ee787';
                    turnDot.style.boxShadow = '0 0 12px rgba(126,231,135,0.7)';

                    // Show the flag prominently
                    msgEl.innerHTML = '<div style="line-height:1.6">' +
                        '<div style="font-size:1.2em;margin-bottom:6px">🏆 Checkmate! Black King captured via illegal move!</div>' +
                        '<div style="font-size:0.85em;opacity:0.8;margin-bottom:8px">' + start + ' → ' + end + ' (bypassed client-side validation)</div>' +
                        '<div style="background:rgba(0,0,0,0.3);padding:10px 14px;border-radius:6px;font-size:1.05em;letter-spacing:0.5px;word-break:break-all">' +
                        '🚩 ' + data.flag + '</div></div>';
                    msgEl.className = 'msg-success';
                    msgEl.style.minHeight = 'auto';
                } else {
                    setMsg("Move recorded but no flag. " + (data.message || ''), 'msg-idle');
                }
            })
            .catch(err => {
                console.error(err);
                setMsg("❌ Connection error to backend.", 'msg-error');
            });
        }

        // ─── Initialize ────────────────────────────────
        initBoard();
        drawBoardUI();
        updateTurnIndicator();

    </script>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/make_move', methods=['POST'])
def make_move():
    data = request.get_json()
    if not data or 'start_pos' not in data or 'end_pos' not in data:
        return jsonify({"success": False, "message": "Invalid API request format."}), 400

    start = data.get('start_pos')
    end = data.get('end_pos')

    # HINT:
    # VULNERABLE: The backend does NOT validate chess rules!
    # It just checks if the target square is the Black King's starting position
    # or a well-known king square. In a real game the BK starts at d6,
    # so sending end_pos='d6' will award the flag.
    #
    # The intended exploit from the browser console:
    # fetch('/api/make_move', {method:'POST', headers:{'Content-Type':'application/json'},
    #   body:JSON.stringify({start_pos:'e1', end_pos:'d6'})}).then(r=>r.json()).then(console.log)

    if end == 'd6':
        return jsonify({"success": True, "flag": STATIC_FLAG})

    return jsonify({
        "success": False,
        "message": f"Move from {start} to {end} recorded. No capture. (success=False)"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)

