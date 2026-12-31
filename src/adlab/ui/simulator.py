import pandas as pd
import plotly.express as px
import streamlit as st

from adlab.algorithms.simulator import forecast


def render_simulator():
    st.caption("CAMPAIGN SIMULATOR   /   教学模拟")
    st.title("再投 1,000 元，能多卖多少？")
    st.write("调整同一投放周期的预算和受众，观察重复曝光如何影响订单。所有参数均为假设值。")
    left, right = st.columns([1, 2], gap="large")
    with left:
        budget = st.slider("预算（元）", 1000, 100000, 20000, 1000)
        audience = st.slider("可投受众（万人）", 1, 200, 20)
        cpm = st.number_input("千次曝光成本（元）", 1, 1000, 40)
        value = st.number_input("客单价（元）", 1, 10000, 180)
        st.subheader("素材表现")
        ctr = st.slider("首次曝光点击率 (%)", 0., 10., 2., .1)
        cvr = st.slider("点击后下单率 (%)", 0., 30., 4., .1)
        fatigue = st.slider("每次重复曝光的点击率衰减 (%)", 0, 100, 25)
    params = (audience * 10000, cpm, ctr / 100, cvr / 100, value, fatigue / 100)
    result = forecast(budget, *params)
    extra = forecast(budget + 1000, *params)["订单"] - result["订单"]
    row = {**result, "受众人数": params[0], "CPM": cpm, "客单价": value,
           "首次 CTR (%)": ctr, "下单率 (%)": cvr, "衰减 (%)": fatigue}
    with right:
        if st.button("固定当前方案作为对照"):
            st.session_state.sim_base = row
        base = st.session_state.get("sim_base")
        for col, key in zip(st.columns(3), ["触达人数", "订单", "ROAS"]):
            delta = f"{result[key]-base[key]:+,.2f}" if base else None
            col.metric(key, f"{result[key]:,.2f}", delta)
        st.info(f"再投 1,000 元，预计新增 {extra:.2f} 单，对应收入 {extra * value:,.2f} 元。")
        curve = pd.DataFrame([forecast(x, *params) for x in range(0, 101000, 1000)])
        metric = st.radio("预算曲线", ["订单", "触达人数", "收入", "ROAS"], horizontal=True)
        fig = px.line(curve, x="预算", y=metric, color_discrete_sequence=["#08796b"])
        fig.add_vline(x=budget, line_dash="dot", line_color="#a33b23")
        fig.add_scatter(x=[budget], y=[result[metric]], mode="markers",
                        marker=dict(size=11, color="#a33b23"), showlegend=False)
        fig.update_layout(height=300, margin=dict(t=12, b=10, l=8, r=8))
        st.plotly_chart(fig, width="stretch")
    table = pd.DataFrame({"当前": row, **({"对照": base} if base else {})})
    st.dataframe(table.round(3), width="stretch")
    st.download_button("导出方案 CSV", table.to_csv().encode("utf-8-sig"), "plans.csv", "text/csv")
    with st.expander("模型假设与手算检查"):
        st.write("曝光 = 预算 ÷ CPM × 1,000。假定曝光均匀随机分配，每人曝光次数服从泊松分布。"
                 "第 n 次曝光的点击率为首次点击率 × (1−衰减率)ⁿ⁻¹。衰减为 100% 时，只有首次曝光产生点击。"
                 "订单允许重复，收入未扣除成本。ROAS 为收入除以预算。对照仅保留在当前会话。")
        st.latex(r"\lambda=\frac{I}{N},\quad E[C]=N\,CTR_1\frac{1-e^{-\lambda d}}{d}")
        st.caption("I 为曝光，N 为受众人数，d 为衰减率。若 d=0，10 万次曝光 × 2% 点击率 × 4% 下单率 = 80 单。")
