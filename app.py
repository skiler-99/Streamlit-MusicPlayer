import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Angry Birds Physics Clone", page_icon="🎯", layout="wide")

st.title("🎯 Streamlit ballistic Destruction Sandbox")
st.caption("A custom HTML5 canvas 2D physics engine running smoothly inside your Streamlit UI wrapper.")

# Sidebar Controls that interface with our game setup
st.sidebar.title("🎮 Sandbox Parameters")
st.sidebar.markdown("Modify environmental variables before launching your projectile.")
gravity_multiplier = st.sidebar.slider("Gravity Strength:", 0.1, 1.5, 0.4, 0.1)
pig_count = st.sidebar.slider("Number of Target Structures:", 1, 5, 3, 1)

# Reset Button
if st.sidebar.button("↻ Reset Arena Layout"):
    st.rerun()

# --- THE GAME ENGINE IN JAVASCRIPT ---
# This executes a 2D physics simulation utilizing Vector physics and elastic collision formulas.
game_html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ margin: 0; overflow: hidden; background: linear-gradient(to bottom, #87CEEB, #E0F6FF); font-family: sans-serif; }}
        canvas {{ display: block; background: #87CEEB; border: 4px solid #2e7d32; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.2); }}
        #hud {{ position: absolute; top: 10px; left: 15px; color: #333; font-weight: bold; font-size: 18px; pointer-events: none; }}
    </style>
</head>
<body>
    <div id="hud">Score: <span id="scoreText">0</span> | Shots Fired: <span id="shotsText">0</span></div>
    <canvas id="gameCanvas" width="900" height="450"></canvas>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');

        // Physics Configuration mapped from Streamlit controls
        const GRAVITY = {gravity_multiplier};
        const TARGET_COUNT = {pig_count};
        
        let score = 0;
        let shotsFired = 0;

        // Slingshot Baseline Coordinates
        const slingX = 150;
        const slingY = 320;

        // Game Objects Structure
        let bird = {{ x: slingX, y: slingY, radius: 16, vx: 0, vy: 0, isDragging: false, isLaunched: false, color: '#e53935' }};
        let targets = [];
        let debris = [];

        // Generate Target Structures (Pigs/Boxes) based on Streamlit inputs
        function initTargets() {{
            targets = [];
            for (let i = 0; i < TARGET_COUNT; i++) {{
                targets.push({{
                    x: 650 + (i * 45),
                    y: 350 - (i * 60),
                    width: 40,
                    height: 50,
                    alive: true,
                    color: '#4caf50',
                    isPig: true
                }});
                // Add a structural wooden plank for physics variety
                targets.push({{
                    x: 630 + (i * 30),
                    y: 390,
                    width: 80,
                    height: 15,
                    alive: true,
                    color: '#8d6e63',
                    isPig: false
                }});
            }}
        }}

        // Mouse Event Interactivity for Slingshot Dragging
        let mouseX = 0, mouseY = 0;

        canvas.addEventListener('mousedown', (e) => {{
            const rect = canvas.getBoundingClientRect();
            mouseX = e.clientX - rect.left;
            mouseY = e.clientY - rect.top;

            // Check if user clicked close enough to the bird inside the sling
            let dist = Math.hypot(mouseX - bird.x, mouseY - bird.y);
            if (dist < 40 && !bird.isLaunched) {{
                bird.isDragging = true;
            }}
        }});

        canvas.addEventListener('mousemove', (e) => {{
            const rect = canvas.getBoundingClientRect();
            mouseX = e.clientX - rect.left;
            mouseY = e.clientY - rect.top;

            if (bird.isDragging) {{
                // Limit maximum sling pull distance
                let dx = mouseX - slingX;
                let dy = mouseY - slingY;
                let angle = Math.atan2(dy, dx);
                let distance = Math.min(Math.hypot(dx, dy), 100);

                bird.x = slingX + Math.cos(angle) * distance;
                bird.y = slingY + Math.sin(angle) * distance;
            }}
        }});

        canvas.addEventListener('mouseup', () => {{
            if (bird.isDragging) {{
                bird.isDragging = false;
                bird.isLaunched = true;
                shotsFired++;
                document.getElementById('shotsText').innerText = shotsFired;

                // Fire Vector Physics calculation (Opposite direction of the pull)
                bird.vx = (slingX - bird.x) * 0.15;
                bird.vy = (slingY - bird.y) * 0.15;
            }}
        }});

        // Basic bounding-box collision framework
        function checkCollision(circle, rect) {{
            let closestX = Math.max(rect.x, Math.min(circle.x, rect.x + rect.width));
            let closestY = Math.max(rect.y, Math.min(circle.y, rect.y + rect.height));
            let distanceX = circle.x - closestX;
            let distanceY = circle.y - closestY;
            return (distanceX * distanceX + distanceY * distanceY) < (circle.radius * circle.radius);
        }}

        // Main 60 FPS Simulation Animation Loop
        function update() {{
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            // Draw Ground Environment
            ctx.fillStyle = '#7ec850';
            ctx.fillRect(0, 400, canvas.width, 50);

            // Draw Slingshot stand Structure
            ctx.strokeStyle = '#5d4037';
            ctx.lineWidth = 6;
            ctx.beginPath();
            ctx.moveTo(slingX, slingY);
            ctx.lineTo(slingX, 400);
            ctx.stroke();

            // Draw Aiming Guide Trajectory Line while dragging
            if (bird.isDragging) {{
                ctx.strokeStyle = 'rgba(255, 255, 255, 0.5)';
                ctx.lineWidth = 3;
                ctx.setLineDash([5, 5]);
                ctx.beginPath();
                ctx.moveTo(bird.x, bird.y);
                // Calculate theoretical projection inversion line
                let simVx = (slingX - bird.x) * 0.15;
                let simVy = (slingY - bird.y) * 0.15;
                let tx = bird.x, ty = bird.y, tvy = simVy;
                for(let i=0; i<30; i++) {{
                    tx += simVx;
                    ty += tvy;
                    tvy += GRAVITY;
                    ctx.lineTo(tx, ty);
                }}
                ctx.stroke();
                ctx.setLineDash([]);
            }}

            // Apply Flight Vector Calculations if launched
            if (bird.isLaunched) {{
                bird.x += bird.vx;
                bird.y += bird.vy;
                bird.vy += GRAVITY; // Apply simulated acceleration gravity constant

                // Ground boundary collision safety check
                if (bird.y > 385) {{
                    resetBird();
                }}
            }}

            // Draw Projectile (Bird)
            ctx.fillStyle = bird.color;
            ctx.beginPath();
            ctx.arc(bird.x, bird.y, bird.radius, 0, Math.PI * 2);
            ctx.fill();
            // Bird Eye detailing
            ctx.fillStyle = '#fff';
            ctx.beginPath();
            ctx.arc(bird.x + (bird.isLaunched ? 5 : 0), bird.y - 4, 4, 0, Math.PI * 2);
            ctx.fill();

            // Handle Target Calculations & Structural Collisions
            targets.forEach(t => {{
                if (t.alive) {{
                    if (bird.isLaunched && checkCollision(bird, t)) {{
                        t.alive = false;
                        score += t.isPig ? 100 : 20;
                        document.getElementById('scoreText').innerText = score;
                        
                        // Spawn physical fragments explosion particles
                        for(let p=0; p<8; p++) {{
                            debris.push({{
                                x: t.x + t.width/2,
                                y: t.y + t.height/2,
                                vx: (Math.random() - 0.5) * 6,
                                vy: (Math.random() - 0.5) * 6,
                                size: Math.random() * 6 + 2,
                                color: t.color,
                                alpha: 1
                            }});
                        }}
                    }}
                    
                    // Render targets
                    ctx.fillStyle = t.color;
                    ctx.fillRect(t.x, t.y, t.width, t.height);
                    if(t.isPig) {{ // Draw inner circle for pig eyes
                        ctx.fillStyle = '#388e3c';
                        ctx.beginPath();
                        ctx.arc(t.x + 20, t.y + 25, 8, 0, Math.PI*2);
                        ctx.fill();
                    }}
                }}
            }});

            // Render Debris Particle Dynamics
            debris.forEach((d, index) => {{
                d.x += d.vx;
                d.y += d.vy;
                d.alpha -= 0.02;
                ctx.fillStyle = d.color;
                ctx.globalAlpha = Math.max(0, d.alpha);
                ctx.fillRect(d.x, d.y, d.size, d.size);
                ctx.globalAlpha = 1.0;
                if(d.alpha <= 0) debris.splice(index, 1);
            }});

            requestAnimationFrame(update);
        }}

        function resetBird() {{
            bird.x = slingX;
            bird.y = slingY;
            bird.vx = 0;
            bird.vy = 0;
            bird.isLaunched = false;
            bird.isDragging = false;
        }}

        // Setup Initial Field state
        initTargets();
        update();
    </script>
</body>
</html>
"""

# Render the game frame component layout container securely into Streamlit window block
components.html(game_html, height=480, scrolling=False)

st.markdown("---")
