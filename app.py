import random
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.colors import ListedColormap

st.set_page_config(page_title="狼羊草代理人模型", page_icon="🐺", layout="centered")
st.title("🐺 狼－羊－草代理人模型")
st.caption("狼捕食羊、羊吃草、草地再生長。可調整參數並觀察生態系統變化。")

with st.sidebar:
    st.header("模型參數")
    size = st.slider("世界大小（格數）", 20, 80, 40, 5)
    sheep_n = st.slider("初始羊數量", 0, 400, 100, 10)
    wolf_n = st.slider("初始狼數量", 0, 150, 25, 5)
    grass_ratio = st.slider("初始草地比例", 0.0, 1.0, 0.7, 0.05)
    steps = st.slider("模擬時間步數", 10, 400, 150, 10)
    regrowth = st.slider("草地再生機率", 0.0, 1.0, 0.08, 0.01)
    sheep_gain = st.slider("羊吃草獲得能量", 1, 10, 4)
    wolf_gain = st.slider("狼吃羊獲得能量", 1, 20, 8)
    sheep_birth = st.slider("羊繁殖機率", 0.0, 1.0, 0.08, 0.01)
    wolf_birth = st.slider("狼繁殖機率", 0.0, 1.0, 0.04, 0.01)
    seed = st.number_input("隨機種子", min_value=0, max_value=999999, value=42)
    run = st.button("▶ 開始模擬", type="primary", use_container_width=True)

def simulate():
    rng = random.Random(int(seed))
    # 0=裸地, 1=草, 2=羊, 3=狼
    grid = np.zeros((size, size), dtype=np.int8)
    for r in range(size):
        for c in range(size):
            if rng.random() < grass_ratio:
                grid[r, c] = 1

    def place_agents(count, kind, energy):
        cells = [(r, c) for r in range(size) for c in range(size) if grid[r, c] in (0, 1)]
        rng.shuffle(cells)
        agents = []
        for pos in cells[:count]:
            agents.append({"pos": pos, "energy": energy})
            grid[pos] = kind
        return agents

    sheep = place_agents(sheep_n, 2, 2)
    wolves = place_agents(wolf_n, 3, 5)
    history = []

    def neighbors(pos):
        r, c = pos
        cells = [((r+dr) % size, (c+dc) % size)
                 for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]]
        rng.shuffle(cells)
        return cells

    def reproduce(parent, own, other, kind):
        occupied = {a["pos"] for a in own + other}
        spots = [p for p in neighbors(parent["pos"])
                 if p not in occupied and grid[p] not in (2,3)]
        if not spots:
            return None
        energy = parent["energy"] // 2
        parent["energy"] -= energy
        return {"pos": rng.choice(spots), "energy": energy}

    def record(t):
        history.append({"時間步": t, "Sheep": len(sheep), "Wolves": len(wolves),
                        "Grass": int(np.count_nonzero(grid == 1))})

    record(0)
    for t in range(1, steps + 1):
        # 草地在裸地上再生
        for r in range(size):
            for c in range(size):
                if grid[r, c] == 0 and rng.random() < regrowth:
                    grid[r, c] = 1

        # 狼：消耗能量、捕食鄰近羊、繁殖
        rng.shuffle(wolves)
        new_wolves = []
        for wolf in list(wolves):
            wolf["energy"] -= 1
            prey = next((s for s in sheep if s["pos"] in neighbors(wolf["pos"])), None)
            if prey is not None:
                sheep.remove(prey)
                grid[prey["pos"]] = 0
                wolf["energy"] += wolf_gain
            else:
                occupied = {a["pos"] for a in wolves + sheep}
                options = [p for p in neighbors(wolf["pos"])
                           if p not in occupied and grid[p] not in (2,3)]
                if options:
                    old = wolf["pos"]
                    wolf["pos"] = rng.choice(options)
                    if grid[old] == 3:
                        grid[old] = 0
            if wolf["energy"] <= 0:
                wolves.remove(wolf)
                grid[wolf["pos"]] = 0
            elif wolf["energy"] >= 10 and rng.random() < wolf_birth:
                child = reproduce(wolf, wolves, sheep, 3)
                if child:
                    new_wolves.append(child)
        wolves.extend(new_wolves)

        # 羊：移動、吃草、繁殖
        rng.shuffle(sheep)
        new_sheep = []
        for animal in list(sheep):
            animal["energy"] -= 1
            occupied = {a["pos"] for a in sheep + wolves}
            options = [p for p in neighbors(animal["pos"])
                       if p not in occupied and grid[p] not in (2,3)]
            if options:
                grass_cells = [p for p in options if grid[p] == 1]
                old = animal["pos"]
                animal["pos"] = rng.choice(grass_cells or options)
                if grid[old] == 2:
                    grid[old] = 0
            if grid[animal["pos"]] == 1:
                animal["energy"] += sheep_gain
                grid[animal["pos"]] = 0
            if animal["energy"] <= 0:
                sheep.remove(animal)
                grid[animal["pos"]] = 0
            elif animal["energy"] >= 7 and rng.random() < sheep_birth:
                child = reproduce(animal, sheep, wolves, 2)
                if child:
                    new_sheep.append(child)
        sheep.extend(new_sheep)

        # 重建格網中的代理人圖層
        grid[grid == 2] = 0
        grid[grid == 3] = 0
        for animal in sheep:
            grid[animal["pos"]] = 2
        for wolf in wolves:
            grid[wolf["pos"]] = 3
        record(t)

    return grid, pd.DataFrame(history)

if run or "abm_result" not in st.session_state:
    st.session_state["abm_result"] = simulate()

grid, history = st.session_state["abm_result"]
c1, c2, c3 = st.columns(3)
c1.metric("羊群數量", int(history["Sheep"].iloc[-1]))
c2.metric("狼群數量", int(history["Wolves"].iloc[-1]))
c3.metric("草地格數", int(history["Grass"].iloc[-1]))

st.subheader("圖表一｜生態空間分布")
fig, ax = plt.subplots(figsize=(7, 6))
ax.imshow(grid, cmap=ListedColormap(["#8b6b4a", "#75bd55", "#f5f5f5", "#d9534f"]),
          vmin=0, vmax=3, interpolation="nearest")
ax.set_xticks([])
ax.set_yticks([])
st.pyplot(fig, use_container_width=True)
plt.close(fig)
st.markdown("🟫 裸地　🟩 草　⬜ 羊　🟥 狼")

st.subheader("圖表二｜族群數量隨時間變化")
fig, ax = plt.subplots(figsize=(8, 5))
for col in ["Sheep", "Wolves", "Grass"]:
    ax.plot(history["時間步"], history[col], label=col, linewidth=2)
ax.set_xlabel("時間步")
ax.set_ylabel("族群數量／草地格數")
ax.grid(alpha=0.25)
ax.legend()
st.pyplot(fig, use_container_width=True)
plt.close(fig)

with st.expander("查看模擬數據"):
    st.dataframe(history, use_container_width=True, hide_index=True)
    st.download_button("下載 CSV", history.to_csv(index=False).encode("utf-8-sig"),
                       "wolf_sheep_grass.csv", "text/csv")

st.caption("規則：草地在空地隨機再生；狼捕食相鄰羊；羊吃草獲得能量；能量足夠可在鄰近空格繁殖，能量耗盡則死亡。")
