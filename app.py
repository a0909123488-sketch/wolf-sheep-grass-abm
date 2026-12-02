import random
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.colors import ListedColormap

st.set_page_config(page_title="狼羊草即時代理人模型", page_icon="🐺", layout="wide")
st.title("🐺 狼－羊－草即時代理人模型")
st.caption("Real-time Agent-Based Model｜狼捕食羊、羊吃草、草地再生長")

class Ecosystem:
    def __init__(self, size, sheep_n, wolf_n, grass_ratio, regrowth,
                 sheep_gain, wolf_gain, sheep_birth, wolf_birth, seed):
        self.rng = random.Random(int(seed))
        self.size = size
        self.regrowth = regrowth
        self.sheep_gain = sheep_gain
        self.wolf_gain = wolf_gain
        self.sheep_birth = sheep_birth
        self.wolf_birth = wolf_birth
        self.tick = 0
        self.grass = np.array(
            [[self.rng.random() < grass_ratio for _ in range(size)]
             for _ in range(size)], dtype=bool
        )
        cells = [(r, c) for r in range(size) for c in range(size)]
        self.rng.shuffle(cells)
        self.sheep = [{"pos": p, "energy": 3} for p in cells[:sheep_n]]
        self.wolves = [{"pos": p, "energy": 6}
                       for p in cells[sheep_n:sheep_n + wolf_n]]
        self.history = []
        self.record()

    def neighbors(self, pos):
        r, c = pos
        cells = [((r + dr) % self.size, (c + dc) % self.size)
                 for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]]
        self.rng.shuffle(cells)
        return cells

    def record(self):
        self.history.append({
            "時間步": self.tick,
            "羊 Sheep": len(self.sheep),
            "狼 Wolves": len(self.wolves),
            "草 Grass": int(self.grass.sum())
        })

    def step(self):
        # 草地只在沒有草的格子再生
        for r in range(self.size):
            for c in range(self.size):
                if not self.grass[r, c] and self.rng.random() < self.regrowth:
                    self.grass[r, c] = True

        # 狼移動、捕食與繁殖
        self.rng.shuffle(self.wolves)
        occupied_wolves = {w["pos"] for w in self.wolves}
        occupied_sheep = {s["pos"] for s in self.sheep}
        newborn_wolves = []

        for wolf in list(self.wolves):
            wolf["energy"] -= 1
            prey_positions = [p for p in self.neighbors(wolf["pos"])
                              if p in occupied_sheep]
            if prey_positions:
                target = self.rng.choice(prey_positions)
                prey = next(s for s in self.sheep if s["pos"] == target)
                self.sheep.remove(prey)
                occupied_sheep.remove(target)
                old_pos = wolf["pos"]
                occupied_wolves.discard(old_pos)
                wolf["energy"] += self.wolf_gain
                wolf["pos"] = target
                occupied_wolves.add(target)
            else:
                free = [p for p in self.neighbors(wolf["pos"])
                        if p not in occupied_wolves and p not in occupied_sheep]
                if free:
                    old = wolf["pos"]
                    wolf["pos"] = self.rng.choice(free)
                    occupied_wolves.discard(old)
                    occupied_wolves.add(wolf["pos"])

            if wolf["energy"] <= 0:
                occupied_wolves.discard(wolf["pos"])
                self.wolves.remove(wolf)
                continue

            if wolf["energy"] >= 10 and self.rng.random() < self.wolf_birth:
                free = [p for p in self.neighbors(wolf["pos"])
                        if p not in occupied_wolves and p not in occupied_sheep]
                if free:
                    child_pos = self.rng.choice(free)
                    child_energy = wolf["energy"] // 2
                    wolf["energy"] -= child_energy
                    child = {"pos": child_pos, "energy": child_energy}
                    newborn_wolves.append(child)
                    occupied_wolves.add(child_pos)

        self.wolves.extend(newborn_wolves)

        # 羊移動、吃草與繁殖
        self.rng.shuffle(self.sheep)
        occupied_sheep = {s["pos"] for s in self.sheep}
        occupied_wolves = {w["pos"] for w in self.wolves}
        newborn_sheep = []

        for sheep in list(self.sheep):
            sheep["energy"] -= 1
            free = [p for p in self.neighbors(sheep["pos"])
                    if p not in occupied_sheep and p not in occupied_wolves]
            if free:
                grass_cells = [p for p in free if self.grass[p]]
                old = sheep["pos"]
                sheep["pos"] = self.rng.choice(grass_cells or free)
                occupied_sheep.discard(old)
                occupied_sheep.add(sheep["pos"])

            if self.grass[sheep["pos"]]:
                self.grass[sheep["pos"]] = False
                sheep["energy"] += self.sheep_gain

            if sheep["energy"] <= 0:
                occupied_sheep.discard(sheep["pos"])
                self.sheep.remove(sheep)
                continue

            if sheep["energy"] >= 7 and self.rng.random() < self.sheep_birth:
                free = [p for p in self.neighbors(sheep["pos"])
                        if p not in occupied_sheep and p not in occupied_wolves]
                if free:
                    child_pos = self.rng.choice(free)
                    child_energy = sheep["energy"] // 2
                    sheep["energy"] -= child_energy
                    newborn_sheep.append({"pos": child_pos, "energy": child_energy})
                    occupied_sheep.add(child_pos)

        self.sheep.extend(newborn_sheep)
        self.tick += 1
        self.record()

    def image_grid(self):
        grid = np.zeros((self.size, self.size), dtype=np.int8)
        grid[self.grass] = 1
        for sheep in self.sheep:
            grid[sheep["pos"]] = 2
        for wolf in self.wolves:
            grid[wolf["pos"]] = 3
        return grid

def new_ecosystem():
    return Ecosystem(
        size=grid_size, sheep_n=sheep_n, wolf_n=wolf_n,
        grass_ratio=grass_ratio, regrowth=regrowth,
        sheep_gain=sheep_gain, wolf_gain=wolf_gain,
        sheep_birth=sheep_birth, wolf_birth=wolf_birth, seed=seed
    )

with st.sidebar:
    st.header("模型參數")
    grid_size = st.slider("世界大小（格數）", 20, 80, 40, 5)
    sheep_n = st.slider("初始羊數量", 0, 500, 100, 10)
    wolf_n = st.slider("初始狼數量", 0, 250, 30, 5)
    grass_ratio = st.slider("初始草地比例", 0.0, 1.0, 0.70, 0.05)
    st.divider()
    regrowth = st.slider("草地再生機率", 0.0, 1.0, 0.08, 0.01)
    sheep_gain = st.slider("羊吃草獲得能量", 1, 10, 4)
    wolf_gain = st.slider("狼吃羊獲得能量", 1, 20, 8)
    sheep_birth = st.slider("羊繁殖機率", 0.0, 1.0, 0.08, 0.01)
    wolf_birth = st.slider("狼繁殖機率", 0.0, 1.0, 0.04, 0.01)
    seed = st.number_input("隨機種子", min_value=0, max_value=999999, value=42)
    speed = st.slider("動畫速度（每次更新步數）", 1, 10, 1)
    max_ticks = st.number_input("停止時間步數（0 為不限）", min_value=0, max_value=10000, value=0)

if "ecosystem" not in st.session_state:
    st.session_state.ecosystem = new_ecosystem()
    st.session_state.running = False

controls = st.columns(4)
if controls[0].button("▶ 開始／繼續", use_container_width=True, type="primary"):
    st.session_state.running = True
if controls[1].button("⏸ 暫停", use_container_width=True):
    st.session_state.running = False
if controls[2].button("↻ 重置", use_container_width=True):
    st.session_state.ecosystem = new_ecosystem()
    st.session_state.running = False
if controls[3].button("⏹ 停止", use_container_width=True):
    st.session_state.running = False

status = "🟢 模擬進行中" if st.session_state.running else "⏸ 已暫停"
st.markdown(f"**狀態：{status}**")

@st.fragment(run_every=0.4)
def live_dashboard():
    eco = st.session_state.ecosystem
    if st.session_state.running:
        for _ in range(speed):
            if max_ticks and eco.tick >= max_ticks:
                st.session_state.running = False
                break
            if not eco.sheep or not eco.wolves:
                # 即使其中一種動物滅絕，剩餘族群與草仍繼續演化
                if not eco.sheep and not eco.wolves:
                    st.session_state.running = False
                    break
            eco.step()

    latest = eco.history[-1]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("時間步", eco.tick)
    k2.metric("🐑 羊", len(eco.sheep))
    k3.metric("🐺 狼", len(eco.wolves))
    k4.metric("🌱 草地格數", int(eco.grass.sum()))

    left, right = st.columns(2)
    with left:
        st.subheader("圖表一｜即時生態空間分布")
        fig, ax = plt.subplots(figsize=(6, 5))
        ax.imshow(eco.image_grid(),
                  cmap=ListedColormap(["#806044", "#70b957", "#f4f4f4", "#d84b45"]),
                  vmin=0, vmax=3, interpolation="nearest")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"World map · Step {eco.tick}")
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("🟫 裸地　🟩 草　⬜ 羊　🟥 狼")

    with right:
        st.subheader("圖表二｜即時族群數量")
        df = pd.DataFrame(eco.history)
        fig, ax = plt.subplots(figsize=(6, 5))
        ax.plot(df["時間步"], df["羊 Sheep"], label="Sheep", linewidth=2)
        ax.plot(df["時間步"], df["狼 Wolves"], label="Wolves", linewidth=2)
        ax.plot(df["時間步"], df["草 Grass"], label="Grass", linewidth=2)
        ax.set_xlabel("時間步")
        ax.set_ylabel("數量")
        ax.grid(alpha=0.25)
        ax.legend()
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with st.expander("查看即時數據與匯出"):
        st.dataframe(pd.DataFrame(eco.history), use_container_width=True, hide_index=True)
        st.download_button("下載 CSV",
            pd.DataFrame(eco.history).to_csv(index=False).encode("utf-8-sig"),
            "wolf_sheep_grass_live.csv", "text/csv")

    if not st.session_state.running and max_ticks and eco.tick >= max_ticks:
        st.info("已達到設定的停止時間步數。")
    elif not st.session_state.running and (not eco.sheep and not eco.wolves):
        st.warning("狼與羊皆已滅絕，模擬已停止。")

live_dashboard()
