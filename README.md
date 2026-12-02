# 狼－羊－草代理人模型

手機與桌面瀏覽器皆可使用的 Streamlit Agent-Based Model。

## 部署到 Streamlit Community Cloud
1. 登入 https://share.streamlit.io/
2. 選擇 **Create app**。
3. Repository：`a0909123488-sketch/wolf-sheep-grass-abm`
4. Branch：`main`
5. Main file path：`app.py`
6. 按 **Deploy**。

## 本機執行
```bash
pip install -r requirements.txt
streamlit run app.py
```

包含生態空間分布圖、狼羊草族群動態折線圖、參數控制及 CSV 匯出。
